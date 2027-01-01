# SPDX-License-Identifier: GPL-3.0-or-later
"""The Updates page: what is new, when something was last updated, and what waits."""
import datetime
import json
import os
import re
from pathlib import Path

from desk import out, read, state
from lang import chosen

NEWS = Path("/usr/share/ar-os/news.json")
# Names people know, for packages with technical names. Everything else is counted.
KNOWN = {"linux-image": "Linux", "firefox-esr": "Firefox", "plasma-desktop": "Plasma", "plasma-workspace": "Plasma", "kwin-common": "Plasma", "libreoffice-core": "LibreOffice",
         "systemd": "systemd", "openssl": "OpenSSL", "libssl3t64": "OpenSSL", "mesa-vulkan-drivers": "Mesa", "libgl1-mesa-dri": "Mesa", "gimp": "GIMP", "wine": "Wine", "ar-os-desktop": "AR OS",
         "ar-os-base": "AR OS", "ar-os-theme": "AR OS", "ar-os-center": "AR OS", "dolphin": "Files", "sudo": "sudo", "openssh-client": "OpenSSH"}


def history(text):
    """apt's log as [(time, [names], count)], newest first."""
    rows = []
    for block in text.split("\n\n"):
        when, up = re.search(r"^Start-Date: (\S+)\s+(\S+)", block, re.M), re.search(r"^Upgrade: (.+)$", block, re.M)
        if when and up:
            names = re.findall(r"(?:^|, )([a-z0-9][a-z0-9.+-]*):\w+ \(", up[1])
            rows.append((f"{when[1]}T{when[2]}", names))
    return rows[::-1]


def friendly(names):
    nice = []
    for n in names:
        for key, word in KNOWN.items():
            if (n == key or n.startswith(key + "-")) and word not in nice:
                nice.append(word)
    return nice


def news(path=NEWS, lang=None):
    try:
        rows = json.loads(path.read_text())
    except (OSError, ValueError):
        return []
    lang = lang or chosen()
    return [{"version": r["version"], "date": r["date"], "points": [p.get(lang) or p["en"] for p in r["points"]]} for r in rows]


@state("news")
def latest():
    return {"all": news()}


@state("updates")
def updates():
    import gzip
    text = ""
    for p in sorted(Path("/var/log/apt").glob("history.log*"), key=lambda p: p.stat().st_mtime)[-3:]:
        try:
            text += (gzip.open(p, "rt").read() if p.suffix == ".gz" else p.read_text()) + "\n\n"
        except OSError:
            pass
    rows = history(text)
    waiting = re.findall(r"^Inst (\S+)", out("apt-get", "-s", "-q", "-o", "Debug::NoLocking=1", "dist-upgrade", timeout=60), re.M)
    try:
        checked = datetime.datetime.fromtimestamp(os.path.getmtime("/var/lib/apt/periodic/update-success-stamp")).isoformat(timespec="minutes")
    except OSError:
        times = [p.stat().st_mtime for p in Path("/var/lib/apt/lists").glob("*Packages*")]
        checked = datetime.datetime.fromtimestamp(max(times)).isoformat(timespec="minutes") if times else ""
    return {"waiting": len(waiting), "waitingNames": friendly(waiting), "checked": checked, "last": rows[0][0] if rows else "", "restart": os.path.exists("/run/reboot-required"),
            "history": [{"when": w, "names": friendly(n), "count": len(n)} for w, n in rows[:8]],
            "version": dict(re.findall(r'^(\w+)="?([^"\n]*)"?$', read("/etc/os-release"), re.M)).get("PRETTY_NAME", "AR OS")}
