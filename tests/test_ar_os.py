# SPDX-License-Identifier: GPL-3.0-or-later
import ast
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
import uuid
import xml.dom.minidom
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
PK = ROOT / "packages"
BASE, CENTER, INST = PK / "ar-os-base/root", PK / "ar-os-center/root", PK / "ar-os-installer/root"
GEN = PK / "ar-os-theme/gen"
sys.path.insert(0, str(GEN))


def script(path, name):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    loader.exec_module(mod)
    return mod


FEATURES = {f.stem: json.loads(f.read_text()) for f in sorted((BASE / "usr/share/ar-os/features").glob("*.json"))}


class Features(unittest.TestCase):
    def setUp(self):
        self.m = script(BASE / "usr/bin/ar-feature", "ar_feature")

    def test_definitions_are_complete(self):
        for name, d in FEATURES.items():
            with self.subTest(name):
                self.assertRegex(d["id"], self.m.ID_RE)
                self.assertTrue(name.endswith(d["id"]))
                self.assertLessEqual({"name", "summary", "icon", "free", "default", "download_mb", "packages"}, set(d))
                self.assertLessEqual(set(d.get("actions", [])), set(self.m.ACTIONS))
                self.assertLessEqual(set(d.get("components", [])), {"contrib", "non-free"})
                self.assertIn(d.get("condition"), [None, *self.m.CONDITIONS])

    def test_nothing_proprietary_is_preselected(self):
        for d in FEATURES.values():
            if d["default"]:
                self.assertTrue(d["free"], d["id"])
            if "non-free" in d.get("components", []):
                self.assertFalse(d["free"], d["id"])

    def test_nvidia_detection(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertFalse(self.m.has_nvidia(t))
            for name, vendor, cls in (("audio", "0x10de", "0x040300"), ("intel", "0x8086", "0x030000")):
                d = Path(t, name)
                d.mkdir()
                (d / "vendor").write_text(vendor)
                (d / "class").write_text(cls)
            self.assertFalse(self.m.has_nvidia(t), "an NVIDIA sound chip is not a graphics card")
            Path(t, "audio/class").write_text("0x030200")
            self.assertTrue(self.m.has_nvidia(t))

    def test_keyring_follows_the_system(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(self.m, "SOURCES", Path(t)):
            self.assertTrue(self.m.keyring().endswith(".pgp"))
            Path(t, "debian.sources").write_text("Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg\n")
            self.assertTrue(self.m.keyring().endswith(".gpg"))

    def test_one_failure_does_not_stop_the_rest(self):
        calls, events = [], []

        def apt(args, *_):
            calls.append(args)
            if "thunderbird" in args:
                raise RuntimeError("no network")
        rep = mock.Mock()
        rep.emit = lambda kind, **kw: events.append((kind, kw))
        with tempfile.TemporaryDirectory() as t, mock.patch.multiple(self.m, load=lambda: {d["id"]: d for d in FEATURES.values()},
                                                                     apt=apt, prepare_sources=lambda d: None, INSTALLED=Path(t)):
            failed = self.m.install(["mail", "creative"], rep)
            self.assertEqual(failed, ["mail"])
            self.assertEqual(os.listdir(t), ["creative"])
        self.assertEqual(events[-1][1]["failed"], ["mail"])

    def test_failed_add_on_is_tried_again(self):
        offline = mock.Mock(side_effect=OSError("offline"))
        with tempfile.TemporaryDirectory() as t, \
             mock.patch.multiple(self.m, load=lambda: {d["id"]: d for d in FEATURES.values()}, apt=mock.Mock(),
                                 prepare_sources=lambda d: None, INSTALLED=Path(t), ACTIONS={"proton-ge": offline}):
            self.assertEqual(self.m.install(["windows-apps"], mock.Mock()), ["windows-apps"])
            self.assertEqual(os.listdir(t), ["windows-apps"])

    def test_queue_has_no_duplicates(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.multiple(self.m, STATE=Path(t), PENDING=Path(t, "p")):
            self.m.queue(["mail"])
            self.m.queue(["mail", "gaming"])
            self.assertEqual(Path(t, "p").read_text().split(), ["mail", "gaming"])


class Tune(unittest.TestCase):
    def tier(self, mb, cores, virt="", option="", gpu3d=False):
        with tempfile.TemporaryDirectory() as t:
            Path(t, "cmdline").write_text(f"quiet {option}\n")
            Path(t, "virtio/v0").mkdir(parents=True)
            Path(t, "virtio/v0/device").write_text("0x0010\n")
            Path(t, "virtio/v0/features").write_text(f"{int(gpu3d)}100\n")
            Path(t, "mem").write_text(f"MemTotal: {mb * 1024} kB\n")
            env = {**os.environ, "AR_DRY_RUN": "1", "AR_MEMINFO": f"{t}/mem", "AR_CORES": str(cores), "AR_VIRT": virt, "AR_VIRTIO": f"{t}/virtio", "AR_CMDLINE": f"{t}/cmdline", "AR_RUNDIR": t}
            return subprocess.run([BASE / "usr/lib/ar-os/ar-tune"], env=env, capture_output=True, text=True, check=True).stdout.strip() + (" light" if "LIGHT=1" in Path(t, "tier").read_text() else "")

    def test_tiers(self):
        for mb, cores, want in ((2000, 2, "eco"), (3900, 4, "eco"), (15900, 2, "eco"), (7900, 4, "balanced"), (15900, 4, "balanced"), (15900, 8, "max"), (64000, 32, "max")):
            self.assertEqual(self.tier(mb, cores), want, (mb, cores))
        self.assertEqual(self.tier(64000, 32, "kvm"), "max")
        self.assertEqual(self.tier(64000, 32, "qemu"), "eco light", "a processor imitated in software is slow")
        self.assertEqual(self.tier(64000, 32, "qemu", gpu3d=True), "eco")
        self.assertEqual(self.tier(64000, 32, "qemu", "ar.light=0"), "eco")
        self.assertEqual(self.tier(64000, 32, option="ar.light=1"), "eco light")


class Proton(unittest.TestCase):
    def setUp(self):
        self.m = script(BASE / "usr/bin/ar-proton", "ar_proton")

    def test_newest_version_wins(self):
        with tempfile.TemporaryDirectory() as t:
            for n in ("GE-Proton9-27", "GE-Proton10-4", "GE-Proton10-25", "Other-99"):
                Path(t, n).mkdir()
                Path(t, n, "proton").touch()
            Path(t, "GE-Proton11-1").mkdir()    # incomplete
            self.assertEqual(self.m.find([Path(t)]).name, "GE-Proton10-25")

    def install(self, digest_ok):
        import contextlib
        import hashlib
        import io
        import tarfile
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as t:
            info = tarfile.TarInfo("GE-Proton10-1/proton")
            info.size = 2
            t.addfile(info, io.BytesIO(b"ok"))
        data = buf.getvalue()
        digest = hashlib.sha512(data).hexdigest() if digest_ok else "0" * 128
        rel = {"tag_name": "GE-Proton10-1", "assets": [{"name": f"GE-Proton10-1.{e}", "browser_download_url": f"https://x/{e}"} for e in ("sha512sum", "tar.gz")]}
        web = {self.m.API: json.dumps(rel).encode(), "https://x/sha512sum": f"{digest}  GE-Proton10-1.tar.gz\n".encode(), "https://x/tar.gz": data}

        def get(url):
            r = io.BytesIO(web[url])
            r.headers = {"Content-Length": str(len(web[url]))}
            return contextlib.closing(r)
        with tempfile.TemporaryDirectory() as t:
            usage = mock.Mock(free=10 * 1024**3)
            with mock.patch.object(self.m, "get", get), mock.patch.object(self.m.shutil, "disk_usage", return_value=usage), \
                    mock.patch("sys.stdout"), mock.patch("sys.stderr"):
                try:
                    self.m.install(Path(t))
                except SystemExit as e:
                    return str(e), os.listdir(t)
            return "", os.listdir(t)

    def test_verified_download_installs(self):
        self.assertEqual(self.install(True), ("", ["GE-Proton10-1"]))

    def test_damaged_download_is_refused(self):
        msg, left = self.install(False)
        self.assertIn("damaged", msg)
        self.assertEqual(left, [])

    def test_plain_http_is_refused(self):
        with self.assertRaises(SystemExit):
            self.m.get("http://example.com/x")


class XylarBlox(unittest.TestCase):
    def setUp(self):
        self.m = script(BASE / "usr/bin/ar-xylarblox", "ar_xylarblox")

    def install(self, good):
        import contextlib
        import hashlib
        import io
        name, data = "XylarBlox-v0.54.7-x86_64.AppImage", b"app"
        digest = hashlib.sha256(data).hexdigest() if good else "0" * 64
        rel = {"tag_name": "v0.54.7", "assets": [{"name": name, "browser_download_url": "https://x/app"}, {"name": "SHA256SUMS", "browser_download_url": "https://x/sums"}]}
        web = {self.m.API: json.dumps(rel).encode(), "https://x/app": data, "https://x/sums": f"{'1' * 64}  other.deb\n{digest}  {name}\n".encode()}
        with tempfile.TemporaryDirectory() as t, mock.patch.object(self.m, "get", lambda url: contextlib.closing(io.BytesIO(web[url]))), mock.patch("sys.stdout"):
            home, menu = Path(t, "app"), Path(t, "menu/x.desktop")
            try:
                self.m.install(home, menu)
            except SystemExit as e:
                return str(e), sorted(os.listdir(home)), menu.exists()
            have = sorted(os.listdir(home)), menu.exists()
            self.m.remove(home, menu)
            self.assertFalse(home.exists() or menu.exists())
            return "", *have

    def test_verified_download_installs_and_goes_away_again(self):
        self.assertEqual(self.install(True), ("", ["XylarBlox.AppImage", "version"], True))

    def test_damaged_download_is_refused(self):
        msg, left, menu = self.install(False)
        self.assertIn("damaged", msg)
        self.assertEqual((left, menu), ([], False))


class Newer(unittest.TestCase):
    def setUp(self):
        self.m = script(ROOT / "packages/ar-os-installer/root/usr/lib/ar-os/ar-newer", "ar_newer")

    def ask(self, have, tags):
        import contextlib
        import io
        with mock.patch.object(self.m, "own", lambda: have), mock.patch.object(self.m, "look", lambda: self.m.newest([{"tag_name": t} for t in tags])), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.m.main("")
        return out.getvalue().strip()

    def test_only_a_newer_version_is_told(self):
        self.assertEqual(self.ask("1.2", ["v1.3", "v1.10", "nightly"]), "1.10")
        self.assertEqual(self.ask("1.2", ["v1.2", "v1.1"]), "")
        self.assertEqual(self.ask("1.3", []), "")

    def test_every_language_is_complete(self):
        self.assertEqual({len(t) for t in self.m.TEXT.values()}, {5})


class Monitor(unittest.TestCase):
    def test_processes_are_put_with_their_app(self):
        sys.path.insert(0, str(CENTER / "usr/share/ar-os/monitor"))
        import load
        for line, app in (("0::/a/app.slice/app-org.kde.konsole-1234.scope", "org.kde.konsole"), ("0::/a/app-firefox\\x2desr@0f3ab.service", "firefox-esr"),
                          ("0::/a/app-flatpak-org.videolan.VLC-99.scope", "org.videolan.VLC"), ("0::/a/session.slice/plasma.service", "")):
            self.assertEqual(load.app_of(line), app)
        self.assertEqual(load.stat("12 (a (b) c) S 7 " + "0 " * 9 + "30 12 0 0 20 0 1 0 555 1")[:3], ("a (b) c", 7, 42))
        rows = [{"app": "x", "pid": 1, "start": 1, "cpu": 2, "mem": 10}, {"app": "x", "pid": 2, "start": 1, "cpu": 3, "mem": 5}, {"app": "", "pid": 3, "start": 1, "cpu": 9, "mem": 9}]
        self.assertEqual([(a["cpu"], a["mem"], len(a["ids"])) for a in load.gather(rows)], [(5, 15, 2)])


class WindowsApps(unittest.TestCase):
    def setUp(self):
        self.m = script(CENTER / "usr/bin/ar-run-windows-app", "ar_run")

    def test_file_check(self):
        with tempfile.TemporaryDirectory() as t:
            for data, want in ((b"MZ\x90\0", True), (b"\xd0\xcf\x11\xe0", True), (b"#!/bin/sh", False), (b"", False)):
                p = Path(t, "f.exe")
                p.write_bytes(data)
                self.assertEqual(self.m.is_windows(p), want)

    def test_games_are_separated_and_apps_share(self):
        def prefix(path, mode):
            return self.m.command(Path(path), mode, "/p")[2]
        self.assertNotEqual(prefix("/a/game.exe", "proton"), prefix("/b/game.exe", "proton"))
        self.assertEqual(prefix("/a/x.exe", "wine"), prefix("/b/y.exe", "wine"))

    def test_msi_uses_msiexec(self):
        self.assertEqual(self.m.command(Path("/a/x.msi"), "wine", None)[0], ["wine", "msiexec", "/i", "/a/x.msi"])


class DownloadedApps(unittest.TestCase):
    """Double-clicking a .deb file must end in an app or in a sentence that helps."""

    def setUp(self):
        self.root = script(BASE / "usr/bin/ar-install-deb", "ar_install_deb")
        self.app = script(CENTER / "usr/bin/ar-install-app", "ar_install_app")

    def test_wrong_processor_is_explained(self):
        deb = {"Package": "x", "Architecture": "amd64"}
        self.assertIsNone(self.app.verdict(deb))
        self.assertIsNone(self.app.verdict({**deb, "Architecture": "i386"}))
        self.assertIsNone(self.app.verdict({**deb, "Architecture": "all"}))
        text = self.app.verdict({**deb, "Architecture": "arm64"})
        self.assertIn("Intel or AMD", text)
        self.assertIn("ARM", text)
        self.assertIn("damaged", self.app.verdict({}))

    def test_plan_reads_apt(self):
        self.assertEqual(self.root.parse_plan("Inst hello (2.10 Debian [amd64])\nInst app (1.0 local)\nConf hello\n"), (["hello", "app"], [], []))
        text = "The following packages have unmet dependencies:\n toonew : Depends: libfuture9 (>= 9) but it is not installable\nE: Unable to correct problems"
        self.assertEqual(self.root.parse_plan(text, 100)[2], ["libfuture9"])
        self.assertEqual(self.root.parse_plan("E: something else", 100)[2], ["?"])

    def test_desktop_itself_is_protected(self):
        for name in ("plasma-workspace", "ar-os-base", "kwin-wayland", "sddm", "libc6"):
            self.assertTrue(self.root.KEEP.match(name), name)
        self.assertFalse(self.root.KEEP.match("vlc"))

    def test_every_failure_has_a_sentence(self):
        text = (BASE / "usr/bin/ar-install-deb").read_text()
        reasons = set(re.findall(r'stop\("(\w+)"', text)) | {"missing", "offline"}
        fallback = self.app.explain({})
        for reason in reasons:
            self.assertNotEqual(self.app.explain({"reason": reason}), fallback, reason)


class Desktop(unittest.TestCase):
    PLASMOIDS = ROOT / "packages/ar-os-desktop/root/usr/share/plasma/plasmoids"

    def test_layouts_use_widgets_that_exist(self):
        for layout in (ROOT / "packages/ar-os-theme/src").glob("layout-*.js"):
            for name in re.findall(r'addWidget\("(org\.aros\.\w+)"', layout.read_text()):
                meta = json.loads((self.PLASMOIDS / name / "metadata.json").read_text())
                self.assertEqual(meta["KPlugin"]["Id"], name)
                self.assertTrue((self.PLASMOIDS / name / "contents/ui/main.qml").is_file())

    def test_signs_are_not_replaced_by_tiles(self):
        """KDE falls back from "x-symbolic" to "x". If that is a coloured tile, Control Center shows a black square."""
        import settings
        tiles = {n for names in settings.pages() for n in names.split()}
        for f in self.PLASMOIDS.rglob("*.qml"):
            signs = {n.removesuffix("-symbolic") for n in re.findall(r'"([\w-]+-symbolic)"', f.read_text())}
            self.assertEqual(signs & tiles, set(), f.name)

    def test_shortcuts_are_not_used_twice(self):
        text = (ROOT / "packages/ar-os-desktop/root/usr/share/ar-os/kglobalshortcutsrc").read_text()
        keys = [k for line in text.splitlines() if "=" in line and not line.startswith("#") for k in line.split("=", 1)[1].split(",")[0].split("\\t") if k != "none"]
        keys += re.findall(r'"global", "([^"]+)"', (ROOT / "packages/ar-os-theme/src/layout-ar.js").read_text())
        self.assertEqual(sorted(keys), sorted(set(keys)))


class LookSettings(unittest.TestCase):
    def test_settings_are_written_without_losing_others(self):
        m = script(PK / "ar-os-desktop/root/usr/bin/ar-look", "ar_look_rc")
        with tempfile.TemporaryDirectory() as t, mock.patch.object(m, "CONFIG", Path(t)), mock.patch.dict(os.environ, {"XDG_CONFIG_DIRS": f"{t}/sys"}):
            f = Path(t, "kwinrc")
            f.write_text("[A]\nx=1\n\n[A][Sub]\nx=2\n[B]\nname[$e]=old\n")
            m.put("A", "y", "3", "kwinrc")
            m.put("B", "name", "new", "kwinrc")
            m.put("C", "z", "", "kwinrc")
            m.put("A", "x", None, "kwinrc")
            self.assertEqual(f.read_text(), "[A]\ny=3\n\n[A][Sub]\nx=2\n[B]\nname=new\n\n[C]\nz=\n")
            Path(t, "sys").mkdir()
            Path(t, "sys/kwinrc").write_text("[A]\ny=4\nq=5\n")
            self.assertEqual([m.get("A", k, "none", "kwinrc") for k in "yqx"], ["3", "5", "none"])
            self.assertEqual(os.listdir(t).count("kwinrc"), 1)

    def test_glass_turns_on_what_it_needs(self):
        m = script(PK / "ar-os-desktop/root/usr/bin/ar-look", "ar_look_glass")
        with tempfile.TemporaryDirectory() as t, mock.patch.object(m, "CONFIG", Path(t)), mock.patch.dict(os.environ, {"XDG_CONFIG_DIRS": f"{t}/sys"}), mock.patch.object(m, "run"):
            def effects():
                return [m.get("Plugins", f"{k}Enabled", file="kwinrc") for k in ("contrast", "blur")]
            m.put("Plugins", "blurEnabled", "true", "kwinrc")
            m.see_through("glass")
            self.assertEqual(effects(), ["true", "true"])
            m.see_through("classic")
            self.assertEqual(effects(), ["false", "true"])
            with mock.patch.object(m, "lines", lambda p, old=m.lines: ["TIER=eco"] if p == Path("/run/ar-os/tier") else old(p)):
                m.see_through("glass")
                self.assertEqual(effects(), ["true", "true"])
                m.see_through("classic")
                self.assertEqual(effects(), ["false", "false"])
            m.see_through("cool")
            self.assertEqual([*effects(), m.get("Plugins", "aros_glassEnabled", file="kwinrc")], ["true", "true", "true"])


class Look(unittest.TestCase):
    @staticmethod
    def contrast(a, b):
        def lum(h):
            v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            v = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in v]
            return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
        x, y = sorted((lum(a), lum(b)), reverse=True)
        return (x + .05) / (y + .05)

    def test_text_contrast_meets_wcag_aa(self):
        from tokens import DARK, LIGHT
        for t in (LIGHT, DARK):
            for fg, bg in (("text", "window"), ("text", "view"), ("text_dim", "window"), ("text_dim", "view"),
                           ("link", "view"), ("good", "view"), ("warn", "view"), ("bad", "view")):
                self.assertGreaterEqual(self.contrast(t[fg], t[bg]), 4.5, (t["name"], fg, bg))
            # Text on buttons and selections is medium-weight UI text: 3:1 is the floor for controls.
            self.assertGreaterEqual(self.contrast(t["accent_text"], t["accent"]), 3.9, t["name"])

    def test_generated_svgs_are_valid_and_qt_safe(self):
        with tempfile.TemporaryDirectory() as t:
            env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
            subprocess.run([sys.executable, GEN / "shell.py", t], check=True, env=env)
            subprocess.run([sys.executable, GEN / "icons.py", f"{t}/icons"], check=True, env=env)
            disc = "media-optical-data"                       # the menu bar colours by this name, whatever colour is written in the file
            self.assertIn('class="ColorScheme-Text"', Path(t, f"icons/AR/symbols/status/{disc}-symbolic.svg").read_text())
            self.assertIn('class="ColorScheme-Accent"', Path(t, f"icons/AR/devices/22/{disc}.svg").read_text())
            files = [p for p in Path(t).rglob("*.svg") if not p.is_symlink()]
            self.assertGreater(len(files), 60)
            self.icon_names_exist(Path(t, "icons/AR"))
            for p in files:
                text = p.read_text()
                xml.dom.minidom.parseString(text)
                self.assertNotRegex(text, r"clip-path|<filter|<mask", f"{p.name}: Qt's SVG renderer ignores this")
            for p in Path(t).rglob("*.svg"):
                self.assertTrue(p.exists(), f"broken link {p}")


    def icon_names_exist(self, theme):
        """Every icon that AR OS itself refers to must be in the theme, or in Breeze, which comes with the desktop."""
        have = {p.stem for p in theme.rglob("*.svg")}
        want = {d["icon"] for d in FEATURES.values()}
        for f in PK.glob("*/root/**/*.desktop"):
            if f.is_dir():
                continue
            want |= set(re.findall(r"^Icon=(.+)$", f.read_text(), re.M))
        for f in PK.glob("*/root/**/*.qml"):
            want |= {n for n in re.findall(r'icon(?:Name)?: "([a-z][\w.-]+)"', f.read_text()) if not n.endswith(".png")}
        self.assertEqual(want - have - {"steam", "search", "brightness-high-symbolic", "org.xylarblox.XylarBlox"}, set())
        self.assertFalse([n for n in have if n.endswith("-x-generic")], "KDE would use these for status icons")


class AppNames(unittest.TestCase):
    def test_plain_names_and_old_names_are_both_found(self):
        m = script(PK / "ar-os-desktop/root/usr/lib/ar-os/ar-app-names", "ar_app_names")
        entry = "# a comment first\n\n[Desktop Entry]\nName=Haruna\nName[nl]=Haruna\n{}Exec=haruna\n\n[Desktop Action new]\nName=New Window\n"
        for keys, want in (("", "Keywords=Haruna;"), ("Keywords=video;\nKeywords[nl]=film;\n", "Keywords=Haruna;video;\nKeywords[nl]=Haruna;film;")):
            got = m.rename(entry.format(keys), {"en": "Player", "nl": "Speler"})
            self.assertTrue(got.startswith("[Desktop Entry]\nName=Player\nName[nl]=Speler\n"), got)
            self.assertNotIn("Name=Haruna", got)
            self.assertIn(want, got)
            self.assertIn("[Desktop Action new]\nName=New Window", got)


class IconTiles(unittest.TestCase):
    def setUp(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("needs python3-pil")
        self.Image = Image
        self.m = script(PK / "ar-os-theme/root/usr/bin/ar-icon-tiles", "ar_icon_tiles")

    def test_free_shape_sits_on_white(self):
        logo = self.Image.new("RGBA", (200, 90), "#cc0000")
        im = self.m.compose(logo)
        self.assertFalse(self.m.is_card(logo))
        self.assertEqual(im.getpixel((2, 2))[3], 0)
        self.assertGreater(min(im.getpixel((256, 70))[:3]), 230)
        self.assertEqual(im.getpixel((256, 256))[:3], (204, 0, 0))

    def test_card_fills_the_tile(self):
        logo = self.Image.new("RGBA", (256, 256), "#0055aa")
        self.assertTrue(self.m.is_card(logo))
        self.assertEqual(self.m.compose(logo).getpixel((256, 60))[:3], (0, 85, 170))

    def test_apps_are_added_and_removed(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "data/applications").mkdir(parents=True)
            (t / "data/icons/hicolor/128x128/apps").mkdir(parents=True)
            entry = t / "data/applications/x.desktop"
            entry.write_text("[Desktop Entry]\nName=X\nIcon=org.example.X\n")
            self.Image.new("RGBA", (128, 128), "green").save(t / "data/icons/hicolor/128x128/apps/org.example.X.png")
            (t / "AR/apps").mkdir(parents=True)
            tile = t / "AR/tiles/64/org.example.X.png"
            with mock.patch.object(self.m, "DATA", (t / "data",)), mock.patch.object(sys, "argv", ["x", "--theme", str(t / "AR")]), mock.patch("builtins.print"):
                self.m.main()
                self.assertTrue(tile.exists())
                entry.unlink()
                self.m.main()
                self.assertFalse(tile.exists())


class Installer(unittest.TestCase):
    def test_every_custom_module_exists(self):
        text = (INST / "etc/calamares/settings.conf").read_text()
        for name in set(re.findall(r"- (ar-\w+)$", text, re.M)) - {"ar-os"}:
            d = INST / "usr/lib/calamares/modules" / name
            self.assertTrue((d / "module.desc").is_file(), name)
            ast.parse((d / "main.py").read_text())

    def test_tools_used_while_installing_are_on_the_stick(self):
        # live-build removes squashfs-tools again after building, unless a package needs it.
        control = (PK / "ar-os-installer/debian/control").read_text()
        for tool in ("squashfs-tools", "util-linux-extra"):
            self.assertIn(tool, control)

    def test_automatic_login_is_kept_only_when_chosen(self):
        for user, kept in ((None, False), ("sam", True)):
            with self.subTest(user), tempfile.TemporaryDirectory() as root:
                conf = Path(root, "etc/sddm.conf")
                conf.parent.mkdir()
                conf.write_text("[Autologin]\nUser=sam\n")
                fake = mock.MagicMock()
                fake.globalstorage.value.side_effect = {"rootMountPoint": root, "autoLoginUser": user}.get
                with mock.patch.dict(sys.modules, libcalamares=fake):
                    m = script(INST / "usr/lib/calamares/modules/ar-finish/main.py", "ar_finish")
                    with mock.patch.object(m.subprocess, "run") as run, mock.patch.object(m.os, "sync"):
                        run.return_value.stdout = ""
                        self.assertIsNone(m.run())
                self.assertEqual(conf.exists(), kept)

    def test_extras_page(self):
        m = script(INST / "usr/lib/ar-os/ar-installer-root", "installer")
        rows = [{**d, "available": d.get("condition") is None} for d in FEATURES.values()]
        groups = json.loads(m.extras_yaml(rows))
        names = [g["packages"][0]["name"] for g in groups]
        self.assertIn("windows-apps", names)
        self.assertNotIn("nvidia", names)
        for g in groups:
            d = next(d for d in FEATURES.values() if d["id"] == g["packages"][0]["name"])
            self.assertEqual("Proprietary" in g["description"], not d["free"])

    def test_encrypted_disks_keep_boot_readable(self):
        text = (INST / "etc/calamares/modules/partition.conf").read_text()
        self.assertIn("luksGeneration: luks2", text)
        self.assertRegex(text, r'noEncrypt: true\n\s+mountPoint: "/boot"')
        # A key file inside a readable /boot would give the disk away.
        self.assertNotIn("luksbootkeyfile", (INST / "etc/calamares/settings.conf").read_text())


class Updates(unittest.TestCase):
    def test_every_update_package_is_on_the_website(self):
        apt = ROOT / "website/public/apt"
        names = re.findall(r"^Filename: (.+)$", (apt / "dists/argon/main/binary-amd64/Packages").read_text(), re.M)
        self.assertTrue(names)
        for n in names:
            self.assertTrue((apt / n).is_file(), n)
            ignored = subprocess.run(["git", "-C", str(ROOT), "check-ignore", "-q", f"website/public/apt/{n}"]).returncode == 0
            self.assertFalse(ignored, f"git would leave out {n}")

    def test_server_is_signed_and_limited(self):
        source = (BASE / "usr/share/ar-os/ar-os.sources").read_text()
        self.assertIn("URIs: https://", source)
        ring = re.search(r"^Signed-By: (.*)", source, re.M)[1]
        self.assertGreater((BASE / ring[1:]).stat().st_size, 100)
        # Only packages of AR OS may come from it, never a replacement for one from Debian.
        pins = (BASE / "etc/apt/preferences.d/ar-os").read_text().split("\n\n")
        self.assertIn("Package: *\nPin: release o=AR OS\nPin-Priority: -1", pins[0])
        self.assertTrue(pins[1].startswith("Package: ar-os-*\n"))
        self.assertIn("origin=AR OS,codename=argon", (BASE / "etc/apt/apt.conf.d/52ar-os-updates").read_text())

    def test_no_private_key_in_the_repository(self):
        # Put together here, so that this file does not find itself.
        mark = ("BEGIN PGP " + "PRIVATE KEY").encode()
        files = subprocess.run(["git", "-c", "safe.directory=*", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT, capture_output=True).stdout.split(b"\0")
        for f in filter(None, files):
            path = ROOT / os.fsdecode(f)
            if path.is_file():
                self.assertNotIn(mark, path.read_bytes(), path)


class Settings(unittest.TestCase):
    def test_json_and_xml(self):
        json.loads((BASE / "etc/firefox/policies/policies.json").read_text())
        for p in PK.rglob("*.policy"):
            xml.dom.minidom.parse(str(p))

    def test_commands_run_as_root_are_whole_paths(self):
        for p in PK.rglob("*.policy"):
            for path in re.findall(r'exec\.path">([^<]+)<', p.read_text()):
                self.assertTrue(any((r / path.lstrip("/")).is_file() for r in (BASE, INST)), path)

    def test_boot_menu_name_and_efi_directory(self):
        cfg = BASE / "etc/default/grub.d/ar-os.cfg"
        for env, want in (("", "Debian"), ("/etc/grub.d", "AR OS")):
            out = subprocess.run(["sh", "-c", f'grub_mkconfig_dir="{env}"; . {cfg}; echo "$GRUB_DISTRIBUTOR"'], capture_output=True, text=True).stdout.strip()
            self.assertEqual(out, want)


    def test_owner_can_administer(self):
        users = (INST / "etc/calamares/modules/users.conf").read_text()
        group = re.search(r"^sudoersGroup: (\S+)", users, re.M)[1]
        self.assertRegex(users.split("\nsudoersGroup")[0], rf"name: {group}\b")



class BootName(unittest.TestCase):
    def test_only_our_own_entry_gets_the_name(self):
        m = script(BASE / "usr/lib/ar-os/ar-boot-name", "ar_boot_name")
        mine, other = uuid.uuid4(), uuid.uuid4()

        def entry(name, disk, file):
            file = (file + "\0").encode("utf-16-le")
            path = struct.pack("<BBHIQQ", 4, 1, 42, 1, 2048, 1000) + disk.bytes_le + b"\2\2" + struct.pack("<BBH", 4, 4, 4 + len(file)) + file + b"\x7f\xff\4\0"
            return b"\7\0\0\0" + struct.pack("<IH", 1, len(path)) + (name + "\0").encode("utf-16-le") + path
        shim = r"\EFI\debian\shimx64.efi"
        rename, old = m.plan({"0000": entry("Windows Boot Manager", mine, r"\EFI\Microsoft\Boot\bootmgfw.efi"), "0001": entry("debian", mine, shim),
                              "0002": entry("AR OS", mine, shim.upper().replace("DEBIAN", "debian")), "0003": entry("debian", other, shim), "0004": b"\7\0\0\0junk"}, mine)
        self.assertEqual(rename, {"0001": entry("AR OS", mine, shim)})
        self.assertEqual(old, ["0002"])


class SettingsApp(unittest.TestCase):
    HERE = CENTER / "usr/share/ar-os/center"

    @classmethod
    def setUpClass(cls):
        """The pages' own logic, without Qt."""
        import types
        sys.modules["lang"] = types.SimpleNamespace(tr=lambda t, *a: t, chosen=lambda: "en")
        sys.path.insert(0, str(cls.HERE))
        import check
        import desk
        import updates
        cls.check, cls.desk, cls.updates = check, desk, updates

    @classmethod
    def tearDownClass(cls):
        sys.path.remove(str(cls.HERE))
        for name in ("lang", "check", "desk", "updates"):
            sys.modules.pop(name, None)

    def test_report_says_nothing_about_the_person(self):
        text = """eth0: link up, MAC aa:bb:cc:dd:ee:0f
            inet 192.168.1.23 gw fe80::1a2b:3c4d:5e6f:7081 and 2001:db8::1
            opened /home/jansen/secret plan.pdf by jansen on laptop-van-piet
            wlan0: associated with ssid "Familie Jansen" bssid='x y'
            usb 1-1: SerialNumber: 4C530001 Serial Number: A77
            root=UUID=123e4567-e89b-12d3-a456-426614174000 mail piet.jansen@example.org Piet Jansen"""
        clean = self.check.scrub(text, "jansen", "laptop-van-piet", "Piet Jansen")
        for secret in ("aa:bb", "192.168", "fe80", "2001:db8", "jansen", "Jansen", "piet", "Piet", "Familie", "4C530001", "A77", "123e4567", "example.org", "x y"):
            self.assertNotIn(secret, clean)
        for useful in ("eth0: link up", "associated with", "usb 1-1"):
            self.assertIn(useful, clean)
        keep = "AR OS 1.1, Linux 6.12.48+deb13, [8086:9a49] i915, 00:1f.3, at 12:30:55"
        self.assertEqual(self.check.scrub(keep, "aros", "aros", ""), keep)

    def test_missing_firmware_is_found(self):
        log = "iwlwifi 0000:00:14.3: Direct firmware load for iwlwifi-so-a0-89.ucode failed with error -2\nr8169: firmware: failed to load rtl_nic/rtl8168h-2.fw (-2)"
        self.assertEqual(self.check.missing_firmware(log), ["iwlwifi-so-a0-89.ucode", "rtl_nic/rtl8168h-2.fw"])

    def test_update_history(self):
        rows = self.updates.history("Start-Date: 2027-01-02  10:11:12\nUpgrade: firefox-esr:amd64 (1, 2), libc6:amd64 (1, 2)\nEnd-Date: x\n\n"
                                    "Start-Date: 2027-01-03  09:00:00\nInstall: foo:amd64 (1)\n\nStart-Date: 2027-01-04  09:00:00\nUpgrade: linux-image-amd64:amd64 (1, 2)\n")
        self.assertEqual(rows, [("2027-01-04T09:00:00", ["linux-image-amd64"]), ("2027-01-02T10:11:12", ["firefox-esr", "libc6"])])
        self.assertEqual(self.updates.friendly(rows[1][1]), ["Firefox"])

    def test_screen_commands(self):
        mode = lambda i, w, h, r: {"id": i, "size": {"width": w, "height": h}, "refreshRate": r}        # noqa: E731
        o = {"name": "eDP-1", "currentModeId": "1", "modes": [mode("1", 2560, 1600, 60), mode("2", 2560, 1600, 165), mode("3", 1920, 1200, 60)]}
        self.assertEqual(self.desk.screen_args(o, "size", "1920 × 1200"), ["output.eDP-1.mode.3"])
        self.assertEqual(self.desk.screen_args(o, "rate", 165), ["output.eDP-1.mode.2"])
        self.assertEqual(self.desk.screen_args(o, "scale", 150), ["output.eDP-1.scale.1.5"])
        self.assertEqual(self.desk.screen_args(o, "turn", 8), ["output.eDP-1.rotation.right"])

    def test_every_sentence_is_translated(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import strings
        wanted = set(strings.sentences())
        for code in ("nl", "de", "es", "fr"):
            have = json.loads((self.HERE / f"lang/{code}.json").read_text())
            self.assertEqual(wanted - set(have), set(), code)
            for text in wanted:
                self.assertEqual(sorted(re.findall(r"%\d", text)), sorted(re.findall(r"%\d", have[text])), (code, text))
        table = (PK / "ar-os-theme/root/usr/share/ar-os/words.js").read_text()
        for f in [*(PK / "ar-os-desktop/root/usr/share/plasma/plasmoids").rglob("*.qml"), PK / "ar-os-theme/src/sddm/Main.qml", *(INST / "etc/calamares/branding").rglob("*.qml")]:
            for text in re.findall(r'Words\.t\("([^"]+)"', f.read_text()):
                row = re.search(r'^    "' + re.escape(text) + r'": (\[.*?\]),?$', table, re.M)
                self.assertTrue(row, (f.name, text))
                self.assertEqual(len(json.loads(row[1])), 4, text)

    def test_calculator(self):
        calc = script(CENTER / "usr/share/ar-os/calculator/calc.py", "calc")
        for text, answer in {"0.1+0.2": "0.3", "50+10%": "55", "200×10%": "20", "100−25%+5": "80", "2(3+4": "14", "−3²": "−9", "2^−1": "0.5", "10!": "3,628,800", "1÷3×3": "1",
                             "√(16)+1": "5", "sin(30)": "0.5", "1000000.5": "1,000,000.5", "2^200": "1.606938044E60", "5÷0": "", "1+": "", "tan(90)": "", "√(−1)": "", "9^9^9^9": "", "3001!": "", "(−8)^0.5": "", "ln(0": "", "rm": ""}.items():
            self.assertEqual(calc.work_out(text, group=","), answer, text)
        self.assertEqual(calc.work_out("1234.5", point=",", group="."), "1.234,5")

    def test_every_page_in_the_sidebar_exists(self):
        main = (self.HERE / "Main.qml").read_text()
        pages = [p for p in re.findall(r'{ id: "(\w*)"', main) if p] + ["welcome"]
        self.assertEqual(sorted(pages), sorted(p.stem for p in (self.HERE / "pages").glob("*.qml")))
        text = main + "".join(p.read_text() for p in (self.HERE / "pages").glob("*.qml"))
        for name in re.findall(r'center\.act\("([\w.]+)"', text):
            self.assertIn(name, self.desk.ACTIONS)
        backend = (self.HERE / "backend.py").read_text()
        for name in re.findall(r'center\.open\("([\w-]+)"', text):
            self.assertIn(f'"{name}": [', backend)
        for name in re.findall(r'page\.app\.page = "(\w+)"', text):
            self.assertIn(name, pages)


class Image(unittest.TestCase):
    LISTS = ROOT / "iso/config/package-lists"

    def test_wifi_firmware_is_always_requested(self):
        text = (self.LISTS / "26-firmware-nonfree.list.chroot").read_text()
        for p in ("iwlwifi", "realtek", "atheros", "mediatek", "brcm80211", "amd-graphics"):
            self.assertIn(f"\nfirmware-{p}\n", text)

    def test_no_silent_conditions_in_lists(self):
        for f in self.LISTS.glob("*.chroot"):
            self.assertNotRegex(f.read_text(), r"(?m)^#n?if ", f.name)

    def test_system_calls_itself_ar_os(self):
        self.assertIn('NAME="AR OS"', (BASE / "usr/lib/os-release").read_text().splitlines())
        self.assertIn("/etc/os-release", (ROOT / "iso/config/hooks/normal/0100-ar-os.hook.chroot").read_text())
        conf = json.loads((BASE / "etc/xdg/fastfetch/config.jsonc").read_text())
        self.assertTrue((BASE / conf["logo"]["source"].lstrip("/")).is_file())


class WindowButtons(unittest.TestCase):
    def test_every_toolkit_gets_the_same_buttons(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, "-B", str(ROOT / "packages/ar-os-theme/gen/shell.py"), d], check=True)
            share = Path(d)
            gtk3 = (share / "themes/Breeze/window_decorations.css").read_text()
            for path in re.findall(r"file:///usr/share/([^\")]+)", gtk3):
                self.assertTrue((share / path).is_file(), path)
            for css in (gtk3, (share / "ar-os/gtk-4.0/gtk.css").read_text(), (share / "ar-os/firefox.css").read_text()):
                self.assertEqual(css.count("{"), css.count("}"))
                self.assertGreaterEqual(css.count("background-image"), 16)


if __name__ == "__main__":
    unittest.main()
