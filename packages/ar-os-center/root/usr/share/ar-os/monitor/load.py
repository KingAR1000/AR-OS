# SPDX-License-Identifier: GPL-3.0-or-later
"""What runs on this computer and what it uses, read from /proc."""
import os
import re
from pathlib import Path

PROC = Path("/proc")
TICK = os.sysconf("SC_CLK_TCK")
PAGE = os.sysconf("SC_PAGE_SIZE")


def app_of(cgroup):
    """The menu entry a process was started from: the desktop puts every app in a group of its own."""
    m = re.search(r"/app-(.+?)\.(?:scope|service|slice)", cgroup)
    if not m:
        return ""
    name = re.sub(r"\\x([0-9a-f]{2})", lambda h: chr(int(h[1], 16)), m[1])
    name = re.sub(r"(@[0-9a-f]+|@autostart|-\d+)$", "", name)
    return re.sub(r"^(flatpak|gnome|kde|xdg)-(?=.)", "", name)


def stat(text):
    """(name, parent, ticks used, start) out of /proc/PID/stat; a name may hold spaces and brackets."""
    a, b = text.index("("), text.rindex(")")
    f = text[b + 2:].split()
    return text[a + 1:b], int(f[1]), int(f[11]) + int(f[12]), int(f[19])


def memory(text):
    """Used and total memory in bytes."""
    m = {k: int(v) * 1024 for k, v in re.findall(r"^(\w+):\s+(\d+) kB", text, re.M)}
    return m["MemTotal"] - m.get("MemAvailable", m.get("MemFree", 0)), m["MemTotal"]


def own_memory(folder):
    """What a process has for itself. Parts shared with others would count double."""
    size, whole, shared = (int(x) for x in (folder / "statm").read_text().split()[:3])
    return max(whole - shared, 0) * PAGE


class Load:
    def __init__(self, proc=PROC):
        self.proc, self.before, self.total, self.idle = proc, {}, 0, 0
        self.cores = os.cpu_count() or 1
        self.commands = {}

    def look(self):
        """(percent of the processor, [process, ...]) since the last look."""
        t = [int(x) for x in (self.proc / "stat").read_text().split("\n", 1)[0].split()[1:9]]
        total, idle = sum(t), t[3] + t[4]
        passed = max(total - self.total, 1)
        busy = 100 * (1 - (idle - self.idle) / passed) if self.total else 0
        rows, now = [], {}
        for p in self.proc.iterdir():
            if not p.name.isdigit():
                continue
            try:
                name, parent, ticks, start = stat((p / "stat").read_text())
                if parent == 2 or p.name == "2":        # threads of Linux itself
                    continue
                key = (int(p.name), start)
                if key not in self.commands:            # these do not change, so they are read once
                    cmd = (p / "cmdline").read_bytes().split(b"\0")[0].decode(errors="replace")
                    self.commands[key] = (os.path.basename(cmd) if cmd.startswith("/") and " " not in cmd else name,
                                          app_of((p / "cgroup").read_text()), p.stat().st_uid)
                title, app, uid = self.commands[key]
                now[key] = ticks
                rows.append({"pid": key[0], "start": start, "name": title, "app": app, "uid": uid, "mem": own_memory(p),
                             "cpu": 100 * (ticks - self.before[key]) / passed if key in self.before and self.total else 0})
            except (OSError, ValueError, IndexError):
                continue                                # it stopped while we looked
        self.commands = {k: v for k, v in self.commands.items() if k in now}
        self.before, self.total, self.idle = now, total, idle
        return max(0, min(100, busy)), rows


def gather(rows):
    """One line per app instead of one per process."""
    apps = {}
    for r in rows:
        if not r["app"]:
            continue
        a = apps.setdefault(r["app"], {"app": r["app"], "name": r["app"], "cpu": 0, "mem": 0, "ids": []})
        a["cpu"] += r["cpu"]
        a["mem"] += r["mem"]
        a["ids"].append([r["pid"], r["start"]])
    return list(apps.values())
