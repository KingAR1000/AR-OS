# SPDX-License-Identifier: GPL-3.0-or-later
"""Backend of Settings: reads system state, and runs the ar-* tools for changes.

The app itself never runs as root. Privileged work goes through pkexec to the small
tools in ar-os-base, which validate their own arguments.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import Property, QObject, QProcess, QProcessEnvironment, QRunnable, QThreadPool, QTimer, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlPropertyMap

import check
import desk
import updates  # noqa: F401  (fills desk.STATES)
from lang import tr

STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "ar-os"
# Everything the interface may open, by name. Nothing else can be launched.
OPEN = {
    "software": ["plasma-discover"], "updates": ["plasma-discover", "--mode", "update"], "advanced": ["systemsettings"],
    "phone": ["kdeconnect-app"], "monitor": ["ar-monitor"], "pair": ["bluedevil-wizard"],
    "portal": ["xdg-open", "http://networkcheck.kde.org"], "cleanup": ["xdg-open", str(Path.home())], "disks": ["partitionmanager"],
    "testsound": ["pw-play", "/usr/share/sounds/ocean/stereo/completion-success.oga"],
    "source": ["xdg-open", "https://github.com/KingAR1000/AR-OS"],
    "help": ["xdg-open", "https://github.com/KingAR1000/AR-OS/issues"],
    "issue": ["xdg-open", "https://github.com/KingAR1000/AR-OS/issues/new"],
    "maker": ["xdg-open", "https://kingar1000.xyz"], "website": ["xdg-open", "https://os.kingar1000.xyz"],
    "credits": ["xdg-open", "/usr/share/doc/ar-os-center/CREDITS.md"],
}


def read(path, default=""):
    try:
        return Path(path).read_text(errors="replace")
    except OSError:
        return default


def keyvals(text):
    return dict(re.findall(r"^(\w+)=(.*)$", text.replace('"', ""), re.M))


def secure_boot():
    for var in Path("/sys/firmware/efi/efivars").glob("SecureBoot-*"):
        try:
            return "on" if var.read_bytes()[-1] == 1 else "off"
        except (OSError, IndexError):
            pass
    return "unavailable"


def root_encrypted():
    try:
        out = subprocess.run(["lsblk", "-sno", "TYPE", subprocess.run(
            ["findmnt", "-no", "SOURCE", "/"], capture_output=True, text=True, timeout=5).stdout.strip()],
            capture_output=True, text=True, timeout=5).stdout
        return "crypt" in out
    except (OSError, subprocess.SubprocessError):
        return False


class Job(QRunnable):
    def __init__(self, work, then):
        super().__init__()
        self.work, self.then = work, then

    def run(self):
        try:
            value = self.work()
        except Exception as e:                       # one broken page must not take the others with it
            print(f"{type(e).__name__}: {e}", file=sys.stderr)
            value = None
        self.then(value)


def told(text):
    """What ar-feature and ar-update report, in the language of the person."""
    for start, whole in (("Installing ", tr("Installing %1")), ("Removing ", tr("Removing %1"))):
        if text.startswith(start):
            return whole.replace("%1", tr(text[len(start):]))
    if text.endswith(" is ready"):
        return tr("%1 is ready", tr(text[:-9]))
    return tr(text)


class Center(QObject):
    _loaded = Signal(str, object)
    _acted = Signal(str, str, object)
    reportReady = Signal(str)
    changed = Signal()
    featuresChanged = Signal()
    busyChanged = Signal()
    progress = Signal(float, str)
    finished = Signal(bool, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._features, self._busy, self._job, self._buf, self._last = [], "", None, b"", ""
        self._sys, self._sec = {}, {}
        self._data = QQmlPropertyMap(self)
        for name in desk.STATES:
            self._data.insert(name, {})
        self._pool, self._loading, self._again = QThreadPool(self), set(), set()
        self._pool.setMaxThreadCount(3)
        self._changes = QThreadPool(self)             # one change after the other, in the order they were made
        self._changes.setMaxThreadCount(1)
        self._loaded.connect(self._store)
        self._acted.connect(self._after)
        # Control Center, the clock of automatic mode and ar-look change the look too, while this window is open.
        self._recoloured = QTimer(self, singleShot=True, interval=1500)
        self._recoloured.timeout.connect(lambda: self.load("look"))
        if QGuiApplication.instance():
            QGuiApplication.instance().paletteChanged.connect(lambda _: self._recoloured.start())
        self.refresh()

    # --- state ---------------------------------------------------------------
    @Slot()
    def refresh(self):
        tier, osr = keyvals(read("/run/ar-os/tier")), keyvals(read("/etc/os-release"))
        cpu = re.search(r"model name\s*:\s*(.+)", read("/proc/cpuinfo"))
        disk = shutil.disk_usage("/")
        self._sys = {
            "os": osr.get("PRETTY_NAME", "AR OS"), "kernel": os.uname().release,
            "cpu": re.sub(r"\((R|TM)\)|CPU|@.*", "", cpu[1]).strip() if cpu else "Unknown",
            "ram": f"{round(int(tier.get('RAM_MB', 0) or 0) / 1024) or round(os.sysconf('SC_PHYS_PAGES') * os.sysconf('SC_PAGE_SIZE') / 2**30)} GB",
            "disk": tr("%1 GB free of %2 GB", f"{disk.free / 1e9:.0f}", f"{disk.total / 1e9:.0f}"),
            "tier": tier.get("TIER", "balanced"), "chosen": keyvals(read("/etc/ar-os/tune.conf")).get("TIER", "auto"),
            "live": os.path.isdir("/run/live/medium")}
        self._sec = {
            "firewall": "ENABLED=yes" in read("/etc/ufw/ufw.conf"),
            "apparmor": read("/sys/module/apparmor/parameters/enabled").strip() == "Y",
            "updates": os.path.exists("/etc/apt/apt.conf.d/52ar-os-updates") and os.path.exists("/usr/bin/unattended-upgrade"),
            "secureboot": secure_boot(), "encrypted": root_encrypted(),
            "phone": os.path.exists("/var/lib/ar-os/phone")}
        self.changed.emit()
        self._load_features()

    def _load_features(self):
        p = QProcess(self)

        def done(*_):
            try:
                rows = json.loads(bytes(p.readAllStandardOutput()).decode())
            except ValueError:
                rows = []
            self._features = [r for r in rows if r["available"]]
            self.featuresChanged.emit()
            p.deleteLater()
        p.finished.connect(done)
        p.start("ar-feature", ["--json", "list"])

    system = Property("QVariantMap", lambda s: s._sys, notify=changed)
    security = Property("QVariantMap", lambda s: s._sec, notify=changed)
    data = Property(QObject, lambda s: s._data, constant=True)
    features = Property("QVariantList", lambda s: s._features, notify=featuresChanged)
    busy = Property(str, lambda s: s._busy, notify=busyChanged)

    # --- changes ---------------------------------------------------------------
    def _run(self, tag, argv, on_line=None):
        if self._busy:
            return
        self._busy, self._buf, self._last = tag, b"", ""
        self.busyChanged.emit()
        p = self._job = QProcess(self)
        env = QProcessEnvironment.systemEnvironment()
        p.setProcessEnvironment(env)

        def out():
            self._buf += bytes(p.readAllStandardOutput())
            *lines, self._buf = self._buf.split(b"\n")
            for ln in lines:
                if on_line:
                    on_line(ln.decode(errors="replace"))

        def done(code, _status):
            out()
            msg = self._last
            if code in (126, 127) and argv[0] == "pkexec":
                msg = tr("Cancelled. Nothing was changed.")
            self._busy, self._job = "", None
            self.busyChanged.emit()
            self.finished.emit(code == 0, msg or (tr("Done") if code == 0 else tr("Something went wrong. Nothing else was changed.")))
            self.refresh()
            p.deleteLater()

        def failed(err):
            if err == QProcess.ProcessError.FailedToStart:
                self._last = tr("%1 is not installed", argv[0])
                done(1, None)
        p.readyReadStandardOutput.connect(out)
        p.finished.connect(done)
        p.errorOccurred.connect(failed)
        p.start(argv[0], argv[1:])

    def _feature_line(self, line):
        try:
            ev = json.loads(line)
        except ValueError:
            return
        if ev["type"] == "progress":
            self.progress.emit(ev["percent"], told(ev["text"]))
        elif ev["type"] in ("feature", "status"):
            self.progress.emit(-1, told(ev["text"]))
        elif ev["type"] in ("error", "warning"):
            self._last = told(ev["text"])
        elif ev["type"] == "finished" and not self._last:
            self._last = told(ev["text"])

    @Slot(str, bool)
    def setFeature(self, fid, on):
        if fid in {f["id"] for f in self._features}:
            self._run(fid, ["pkexec", "/usr/bin/ar-feature", "--json", "install" if on else "remove", fid], self._feature_line)

    @Slot(str)
    def setTier(self, tier):
        if tier in ("auto", "eco", "balanced", "max"):
            self._run("tier", ["pkexec", "/usr/bin/ar-tier", tier])

    @Slot(bool)
    def setPhone(self, on):
        self._run("phone", ["pkexec", "/usr/bin/ar-firewall-phone", "on" if on else "off"])

    # --- pages: read and change in the background ---------------------------------
    @Slot(str)
    def load(self, name):
        if name not in desk.STATES:
            return
        if name in self._loading:
            self._again.add(name)                     # it may have read the old value already
            return
        self._loading.add(name)
        self._pool.start(Job(desk.STATES[name], lambda v, n=name: self._loaded.emit(n, v)))

    def _store(self, name, value):
        self._loading.discard(name)
        if name in self._again:
            self._again.discard(name)
            self.load(name)
            return
        if value is not None and value != self._data.value(name):
            self._data.insert(name, value)

    @Slot(str, "QVariantList")
    def act(self, name, args):
        if name not in desk.ACTIONS:
            return
        work, after = desk.ACTIONS[name]
        self._changes.start(Job(lambda: work(*args), lambda v, n=name, a=after: self._acted.emit(n, a, v)))

    def _after(self, _name, after, value):
        if value is False:
            self.finished.emit(False, tr("That did not work. Nothing was changed."))
        if after:
            self.load(after)

    @Slot()
    def updateNow(self):
        self._run("update", ["pkexec", "/usr/bin/ar-update", "--json"], self._feature_line)

    @Slot()
    def restart(self):
        QProcess.startDetached("busctl", ["--user", "call", "org.kde.LogoutPrompt", "/LogoutPrompt", "org.kde.LogoutPrompt", "promptReboot"])

    @Slot()
    def makeReport(self):
        rows = (self._data.value("check") or {}).get("rows", [])
        self._pool.start(Job(lambda: check.report(rows), lambda v: self.reportReady.emit(v or "")))

    @Slot(str)
    def copy(self, text):
        QGuiApplication.clipboard().setText(text)

    @Slot(str)
    def kcm(self, name):
        """A page of KDE's own settings, in a window of its own."""
        if re.fullmatch(r"kcm_[a-z]+", name):
            QProcess.startDetached("kcmshell6", [name])

    @Slot(str)
    def open(self, name):
        if name in OPEN:
            QProcess.startDetached(OPEN[name][0], OPEN[name][1:])

    @Slot()
    def markWelcomed(self):
        STATE.mkdir(parents=True, exist_ok=True)
        (STATE / "welcomed").touch()
