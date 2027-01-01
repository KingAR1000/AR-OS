# SPDX-License-Identifier: GPL-3.0-or-later
"""Check my computer: does every part work, and what to do when it does not.

Each check returns a row: id, icon, title, state (good, warn, bad or none), text and perhaps a fix.
report() turns everything into text for a GitHub issue, without anything that says who or where you are.
"""
import json
import os
import re
import shutil
import socket
from pathlib import Path

from desk import out, read, state
from lang import tr

PCI = Path("/sys/bus/pci/devices")
KINDS = {"0200": "network", "0280": "wifi", "0300": "graphics", "0302": "graphics", "0380": "graphics", "0401": "sound", "0403": "sound", "0805": "cards", "0d11": "bluetooth"}


def row(ident, icon, title, how, text, fix=None):
    return {"id": ident, "icon": icon, "title": title, "state": how, "text": text, "fix": fix[0] if fix else "", "fixName": fix[1] if fix else ""}


def devices(root=PCI):
    """The parts on the main board that should have a driver: [{kind, id, driver, name}]"""
    names, rows = {}, []
    if root == PCI:
        for ln in out("lspci", "-D").splitlines():
            slot, _, rest = ln.partition(" ")
            names[slot] = rest.partition(": ")[2]
    for d in sorted(root.glob("*")):
        cls = read(d / "class").strip()[2:6]
        if cls in KINDS:
            drv = d / "driver"
            rows.append({"kind": KINDS[cls], "id": read(d / "vendor").strip()[2:] + ":" + read(d / "device").strip()[2:],
                         "driver": os.path.basename(os.path.realpath(drv)) if drv.exists() else "", "name": names.get(d.name, "")})
    return rows


def missing_firmware(text):
    """Files that drivers asked for and did not find, from the kernel's messages."""
    found = re.findall(r"(?:firmware: failed to load |Direct firmware load for |failed to load firmware )\"?([\w./+-]+\.\w+)", text)
    return sorted(set(found))


def graphics(parts, tier):
    cards = [p for p in parts if p["kind"] == "graphics"]
    name = ", ".join(c["name"] for c in cards) or tr("Graphics")
    if "LIGHT=1" in tier:
        if any(c["id"].startswith("10de") and c["driver"] in ("", "nouveau") for c in cards):
            return row("graphics", "preferences-desktop-display", tr("Graphics"), "bad", tr("Your NVIDIA card needs its own driver. Without it, effects are off and games are slow."), ("extras", tr("Get the driver")))
        return row("graphics", "preferences-desktop-display", tr("Graphics"), "warn", tr("The graphics part is not in use, so the processor draws the desktop. Everything works, without effects."))
    if any(c["id"].startswith("10de") and c["driver"] == "nouveau" for c in cards):
        return row("graphics", "preferences-desktop-display", tr("Graphics"), "warn", tr("Works with the free driver. NVIDIA's own driver is much faster in games."), ("extras", tr("Get the driver")))
    return row("graphics", "preferences-desktop-display", tr("Graphics"), "good", name)


def wifi(parts, log, nets=Path("/sys/class/net")):
    here = [n.name for n in nets.glob("*") if (n / "wireless").exists() or (n / "phy80211").exists()]
    lost = [p for p in parts if p["kind"] == "wifi" and not p["driver"]]
    files = [f for f in missing_firmware(log) if re.match(r"(iwlwifi|ath|rtw|rtl|brcm|mediatek|mrvl|b43|cypress|ti-)", f)]
    if here:
        if re.search(r"wlan.*blocked|yes", out("rfkill", "-rno", "TYPE,HARD", "list", "wlan").replace("unblocked", "")):
            return row("wifi", "preferences-system-network", "Wi-Fi", "warn", tr("Switched off by a key or switch on the computer itself."))
        on = [ln for ln in out("nmcli", "-t", "-f", "TYPE,STATE", "device").splitlines() if ln == "wifi:connected"]
        return row("wifi", "preferences-system-network", "Wi-Fi", "good", tr("Works, and is connected") if on else tr("Works, not connected to a network"), None if on else ("wifi", tr("Connect…")))
    if lost or files:
        return row("wifi", "preferences-system-network", "Wi-Fi", "bad", tr("This computer has Wi-Fi, but its driver is missing: %1", (lost[0]["name"] or lost[0]["id"]) if lost else files[0]), ("extras", tr("Look for a driver")))
    return row("wifi", "preferences-system-network", "Wi-Fi", "none", tr("This computer has no Wi-Fi that AR OS can see"))


def internet():
    how = out("nmcli", "-t", "-f", "CONNECTIVITY", "general").strip()
    if how not in ("full", "portal", "none", "limited"):
        try:
            socket.create_connection(("deb.debian.org", 80), 5).close()
            how = "full"
        except OSError:
            how = "none"
    if how == "full":
        return row("internet", "preferences-web-browser-shortcuts", tr("Internet"), "good", tr("Works"))
    if how == "portal":
        return row("internet", "preferences-web-browser-shortcuts", tr("Internet"), "warn", tr("This network wants you to sign in on a web page first."), ("portal", tr("Sign in…")))
    return row("internet", "preferences-web-browser-shortcuts", tr("Internet"), "bad", tr("No connection"), ("wifi", tr("Connect…")))


def sound(parts):
    sinks = re.findall(r"^\W*(\d+)\.\s+(.+?)\s+\[vol", out("wpctl", "status").partition("Sinks:")[2].partition("Sources:")[0], re.M)
    real = [n for _, n in sinks if "Dummy" not in n]
    if real:
        return row("sound", "preferences-desktop-sound", tr("Sound"), "good", ", ".join(real[:3]), ("testsound", tr("Play a sound")))
    if any(p["kind"] == "sound" for p in parts):
        return row("sound", "preferences-desktop-sound", tr("Sound"), "bad", tr("This computer has a sound chip, but no speaker or headphones were found. Restarting helps sometimes."))
    return row("sound", "preferences-desktop-sound", tr("Sound"), "warn", tr("No speakers or headphones found"))


def bluetooth():
    if any(Path("/sys/class/bluetooth").glob("hci*")):
        return row("bluetooth", "preferences-system-bluetooth", "Bluetooth", "good", tr("Works"), ("bluetooth", tr("Open…")))
    return row("bluetooth", "preferences-system-bluetooth", "Bluetooth", "none", tr("This computer has no Bluetooth that AR OS can see"))


def battery(root=Path("/sys/class/power_supply")):
    for b in sorted(root.glob("BAT*")):
        num = lambda k: float(read(b / k).strip() or 0)                                   # noqa: E731
        full, design = num("energy_full") or num("charge_full"), num("energy_full_design") or num("charge_full_design")
        if not full or not design:
            return row("battery", "preferences-system-power-management", tr("Battery"), "good", tr("%1 % charged", int(num("capacity"))))
        health = min(100, round(100 * full / design))
        text = tr("%1 % charged. It still holds %2 % of what it held when new.", int(num("capacity")), health)
        return row("battery", "preferences-system-power-management", tr("Battery"), "good" if health >= 60 else "warn", text if health >= 60 else text + " " + tr("A new battery would last much longer."))
    return None


def storage():
    d = shutil.disk_usage("/")
    free, part = d.free / 1e9, d.free / d.total
    failing = []
    try:
        objects = json.loads(out("busctl", "--json=short", "call", "org.freedesktop.UDisks2", "/org/freedesktop/UDisks2", "org.freedesktop.DBus.ObjectManager", "GetManagedObjects"))["data"][0]
    except (ValueError, KeyError, IndexError):
        objects = {}
    for ifs in objects.values():
        ata, nvme = ifs.get("org.freedesktop.UDisks2.Drive.Ata", {}), ifs.get("org.freedesktop.UDisks2.NVMe.Controller", {})
        if ata.get("SmartFailing", {}).get("data") or nvme.get("SmartCriticalWarning", {}).get("data"):
            failing.append(ifs.get("org.freedesktop.UDisks2.Drive", {}).get("Model", {}).get("data", "?"))
    if failing:
        return row("storage", "preferences-system-disks", tr("Storage"), "bad", tr("%1 reports that it is failing. Copy your files to another disk now.", failing[0]), ("backup", tr("Backups…")))
    if part < .08 or free < 4:
        return row("storage", "preferences-system-disks", tr("Storage"), "warn", tr("Almost full: %1 GB left", f"{free:.0f}"), ("cleanup", tr("Free up space…")))
    return row("storage", "preferences-system-disks", tr("Storage"), "good", tr("%1 GB free of %2 GB", f"{free:.0f}", f"{d.total / 1e9:.0f}"))


def camera():
    names = sorted({read(p / "name").strip().split(":")[0] for p in Path("/sys/class/video4linux").glob("video*")} - {""})
    return row("camera", "ar-page-camera", tr("Camera"), "good", ", ".join(names)) if names else None


def drivers(parts, log):
    lost = [p for p in parts if not p["driver"] and p["kind"] not in ("graphics", "wifi")]
    files = missing_firmware(log)
    if lost or files:
        return row("drivers", "preferences-desktop-thunderbolt", tr("Other parts"), "warn", tr("No driver for: %1", ", ".join([p["name"] or p["id"] for p in lost] + files)[:160]))
    return row("drivers", "preferences-desktop-thunderbolt", tr("Other parts"), "good", tr("Every part has a driver"))


def services():
    bad = [ln.split()[0] for scope in ([], ["--user"]) for ln in out("systemctl", *scope, "--failed", "--no-legend", "--plain").splitlines() if ln.strip()]
    if bad:
        return row("services", "preferences-system-session-services", tr("System"), "warn", tr("Not running as it should: %1", ", ".join(bad[:4])))
    return row("services", "preferences-system-session-services", tr("System"), "good", tr("Everything that should run is running"))


@state("check")
def check():
    parts, log, tier = devices(), out("journalctl", "-k", "-b", "-q", "-o", "cat"), read("/run/ar-os/tier")
    rows = [graphics(parts, tier), internet(), wifi(parts, log), bluetooth(), sound(parts), camera(), battery(), storage(), drivers(parts, log), services()]
    rows = [r for r in rows if r]
    return {"rows": rows, "bad": sum(r["state"] == "bad" for r in rows), "warn": sum(r["state"] == "warn" for r in rows)}


# --- the report -------------------------------------------------------------------------------------------------
def scrub(text, login=None, host=None, name=None):
    """Take out everything that says who or where you are."""
    text = re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", "(email)", text)
    text = re.sub(r"\b[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}\b", "(id)", text)
    text = re.sub(r"\b(?:[0-9a-fA-F]{2}[:_-]){5,}[0-9a-fA-F]{2}\b", "(address)", text)
    text = re.sub(r"(?<![\w:.])(?:[0-9a-fA-F]{1,4}:){3,7}[0-9a-fA-F]{1,4}(?![\w:])|(?<![\w:.])(?:[0-9a-fA-F]{1,4}:){1,6}:(?:[0-9a-fA-F]{1,4}(?::[0-9a-fA-F]{1,4})*)?(?![\w:])", "(address)", text)
    text = re.sub(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])", "(address)", text)
    text = re.sub(r"(?i)\b(serial(?:\s*(?:number|no\.?))?|s/n|ssid|bssid|uuid)\b(\s*[:=]?\s*)('[^'\n]*'|\"[^\"\n]*\"|[^\s,]+)", r"\1\2(hidden)", text)
    text = re.sub(r"/home/[^/\s]+", "/home/(you)", text)
    for word, put in ((login, "(you)"), (host, "(computer)"), *((w, "(you)") for w in (name or "").split())):
        if word and len(word) > 2 and word.lower() not in ("ar-os", "aros", "debian", "localhost", "user", "live"):
            text = re.sub(rf"(?i)(?<!\w){re.escape(word)}(?!\w)", put, text)
    return text


def report(rows):
    from desk import me
    osr = dict(re.findall(r'^(\w+)="?([^"\n]*)"?$', read("/etc/os-release"), re.M))
    dmi = lambda k: read(f"/sys/class/dmi/id/{k}").strip()                                   # noqa: E731
    cpu = re.search(r"model name\s*:\s*(.+)", read("/proc/cpuinfo"))
    tier = dict(re.findall(r"^(\w+)=(.*)$", read("/run/ar-os/tier"), re.M))
    mark = {"good": "✅", "warn": "⚠️", "bad": "❌", "none": "➖"}
    lines = ["### What happens", "<!-- Describe the problem here: what did you do, what did you expect, what happened? -->", "", "### My computer",
             f"- AR OS {osr.get('VERSION_ID', '?')}, Linux {os.uname().release}, {os.environ.get('XDG_SESSION_TYPE', '?')}, profile {tier.get('TIER', '?')}{' (light drawing)' if tier.get('LIGHT') == '1' else ''}",
             f"- {dmi('sys_vendor')} {dmi('product_name')}", f"- {cpu[1].strip() if cpu else '?'}, {round(os.sysconf('SC_PHYS_PAGES') * os.sysconf('SC_PAGE_SIZE') / 2**30)} GB", ""]
    lines += ["### Check"] + [f"- {mark[r['state']]} {r['title']}: {r['text']}" for r in rows] + [""]
    lines += ["### Parts"] + [f"- {p['kind']}: {p['name'] or '?'} [{p['id']}] {p['driver'] or 'NO DRIVER'}" for p in devices()] + [""]
    log = out("journalctl", "-b", "-q", "-p", "err", "-o", "cat", "-n", "400").splitlines()
    log = [ln.strip()[:220] for ln in dict.fromkeys(log) if ln.strip()][-25:]
    if log:
        lines += ["<details><summary>Messages</summary>", "", "```", *(ln.replace("```", "'''") for ln in log), "```", "</details>", ""]
    who = me()
    return scrub("\n".join(lines), who["login"], who["host"], who["name"] if who["name"] != who["login"] else "")
