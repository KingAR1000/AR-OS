# SPDX-License-Identifier: GPL-3.0-or-later
"""Backend of AR Center: reads system state, and runs the ar-* tools for changes.

The app itself never runs as root. Privileged work goes through pkexec to the small
tools in ar-os-base, which validate their own arguments.
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from PySide6.QtCore import Property, QObject, QProcess, QProcessEnvironment, Signal, Slot

STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "ar-os"
# Everything the interface may open, by name. Nothing else can be launched.
OPEN = {
    "software": ["plasma-discover"], "updates": ["plasma-discover", "--mode", "update"],
    "settings": ["systemsettings"], "firewall": ["systemsettings", "kcm_firewall"],
    "effects": ["systemsettings", "kcm_kwin_effects"], "wallpaper": ["systemsettings", "kcm_wallpaper"],
    "accessibility": ["systemsettings", "kcm_access"], "phone": ["kdeconnect-app"],
    "backup": ["timeshift-launcher"], "monitor": ["plasma-systemmonitor"], "info": ["kinfocenter"],
    "source": ["xdg-open", "https://github.com/KingAR1000/AR-OS"],
    "help": ["xdg-open", "https://github.com/KingAR1000/AR-OS/issues"],
    "maker": ["xdg-open", "https://kingar1000.xyz"], "website": ["xdg-open", "https://os.kingar1000.xyz"],
    "credits": ["xdg-open", "/usr/share/doc/ar-os-center/CREDITS.md"],
    "windows-folder": ["xdg-open", str(Path.home() / "Downloads")],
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


class Center(QObject):
    changed = Signal()
    featuresChanged = Signal()
    busyChanged = Signal()
    progress = Signal(float, str)
    finished = Signal(bool, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._features, self._busy, self._job, self._buf, self._last = [], "", None, b"", ""
        self._sys, self._sec, self._look = {}, {}, {}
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
            "disk": f"{disk.free / 1e9:.0f} GB free of {disk.total / 1e9:.0f} GB",
            "tier": tier.get("TIER", "balanced"), "chosen": keyvals(read("/etc/ar-os/tune.conf")).get("TIER", "auto"),
            "live": os.path.isdir("/run/live/medium")}
        self._sec = {
            "firewall": "ENABLED=yes" in read("/etc/ufw/ufw.conf"),
            "apparmor": read("/sys/module/apparmor/parameters/enabled").strip() == "Y",
            "updates": os.path.exists("/etc/apt/apt.conf.d/52ar-os-updates") and os.path.exists("/usr/bin/unattended-upgrade"),
            "secureboot": secure_boot(), "encrypted": root_encrypted(),
            "phone": os.path.exists("/var/lib/ar-os/phone")}
        try:
            look = subprocess.run(["ar-look", "current"], capture_output=True, text=True, timeout=5).stdout.split()
        except (OSError, subprocess.SubprocessError):
            look = []
        self._look = {"mode": look[0] if look else "light", "layout": look[1] if len(look) > 1 else "ar"}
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
    look = Property("QVariantMap", lambda s: s._look, notify=changed)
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
                msg = "Cancelled. Nothing was changed."
            self._busy, self._job = "", None
            self.busyChanged.emit()
            self.finished.emit(code == 0, msg or ("Done" if code == 0 else "Something went wrong. Nothing else was changed."))
            self.refresh()
            p.deleteLater()

        def failed(err):
            if err == QProcess.ProcessError.FailedToStart:
                self._last = f"{argv[0]} is not installed"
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
            self.progress.emit(ev["percent"], ev["text"])
        elif ev["type"] in ("feature", "status"):
            self.progress.emit(-1, ev["text"])
        elif ev["type"] in ("error", "warning"):
            self._last = ev["text"]
        elif ev["type"] == "finished" and not self._last:
            self._last = ev["text"]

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

    @Slot(str)
    def setMode(self, mode):
        if mode in ("light", "dark"):
            self._run("look", ["ar-look", mode])

    @Slot(str)
    def setLayout(self, layout):
        if layout in ("ar", "classic"):
            self._run("look", ["ar-look", "layout", layout])

    @Slot(str)
    def open(self, name):
        if name in OPEN:
            QProcess.startDetached(OPEN[name][0], OPEN[name][1:])

    @Slot()
    def markWelcomed(self):
        STATE.mkdir(parents=True, exist_ok=True)
        (STATE / "welcomed").touch()
