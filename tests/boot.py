#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Start an ISO in a virtual machine and check that the desktop really appears.

  tests/boot.py out/ar-os-1.1-amd64.iso [MINUTES]

The ISO itself stays as it is: systemd takes an extra service from the (virtual) hardware. That service
waits for the desktop, then reports what runs, what failed and what crashed over the serial port.
Leaves vm-test/desktop.png, and ends with an error if anything is wrong.
"""
import base64
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "vm-test"
REPORT = r"""out() { echo "AROS $*" >/dev/ttyS0; }
until pgrep -x plasmashell >/dev/null && pgrep -x kwin_wayland >/dev/null; do sleep 2; done
out desktop
sleep SETTLE
. /etc/os-release
out name "$PRETTY_NAME"
systemctl --failed --plain --no-legend | while read -r unit _; do out failed "$unit"; done
for p in plasmashell kwin_wayland pipewire NetworkManager; do pgrep -x "$p" >/dev/null || out missing "$p"; done
# The round corners are a KWin plugin. It has to fit this KWin, also when it is switched off on a slow machine.
id=$(stat -c %u "/proc/$(pgrep -xo plasmashell)")
kwin() { setpriv --reuid "$id" --regid "$id" --init-groups env "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$id/bus" qdbus6 org.kde.KWin /Effects "$1" aros_corners; }
kwin loadEffect
loads=$(kwin isEffectLoaded)
[ "$loads" = true ] || out missing "round corners ($loads)"
journalctl -b --no-pager -q | grep -E "dumped core|segfault" | tail -5 | while read -r line; do out crash "$line"; done
out end
"""
SERVICE = """[Unit]
Description=Tell the test what is running
[Service]
Type=oneshot
TimeoutStartSec=infinity
ExecStart=/bin/bash -c "echo %s | base64 -d | bash"
"""
DROPIN = "[Unit]\nWants=ar-test.service\n"


def credential(name, text):
    return f"-smbios type=11,value=io.systemd.credential.binary:{name}={base64.b64encode(text.encode()).decode()}"


def qmp(*commands):
    s = socket.socket(socket.AF_UNIX)
    s.connect(str(RUN / "qmp.sock"))
    f = s.makefile("rw")
    f.readline()
    for c in ({"execute": "qmp_capabilities"}, *commands):
        f.write(json.dumps(c) + "\n")
        f.flush()
        while "event" in json.loads(f.readline()):
            pass


def colours():
    """How many colours are on the screen. A black screen has one, a console a few, the desktop hundreds."""
    path = RUN / "screen.ppm"
    qmp({"execute": "screendump", "arguments": {"filename": str(path)}})
    data = path.read_bytes()
    path.unlink()
    pixels = data[len(data) % 3:]
    return len({pixels[i:i + 3] for i in range(0, len(pixels) - 2, 3 * 41)})


def main():
    iso, minutes = Path(sys.argv[1]).resolve(), float(sys.argv[2]) if len(sys.argv) > 2 else 12
    subprocess.run(["rm", "-rf", str(RUN)], check=True)
    RUN.mkdir()
    settle = "20" if os.access("/dev/kvm", os.W_OK) else "60"
    unit = SERVICE % base64.b64encode(REPORT.replace("SETTLE", settle).encode()).decode()
    extra = credential("systemd.extra-unit.ar-test.service", unit) + " " + credential("systemd.unit-dropin.graphical.target", DROPIN)
    vm = subprocess.Popen([str(ROOT / "tests/vm.sh"), str(iso)], env={**os.environ, "HEADLESS": "1", "DISK": str(RUN / "disk.qcow2"), "EXTRA": extra})
    began, log, seen, shades = time.time(), "", False, 0
    try:
        while "AROS end" not in log or shades < 60:
            if vm.poll() is not None:
                sys.exit("The virtual machine stopped.")
            if time.time() - began > minutes * 60:
                break
            time.sleep(3)
            path = RUN / "serial.log"
            log = path.read_text(errors="replace") if path.exists() else ""
            if "AROS desktop" in log and not seen:
                seen = True
                print(f"The desktop started after {time.time() - began:.0f} seconds", flush=True)
            if seen:
                shades = colours()
        qmp({"execute": "screendump", "arguments": {"filename": str(RUN / "desktop.png"), "format": "png"}}, {"execute": "quit"})
        vm.wait(30)
    finally:
        if vm.poll() is None:
            vm.kill()
    said = [line.split("AROS ", 1)[1].strip() for line in log.splitlines() if "AROS " in line]
    print("\n".join(said))
    if "end" not in said:
        sys.exit("The desktop did not appear in time. See vm-test/desktop.png.")
    if bad := [line for line in said if line.split()[0] in ("failed", "missing", "crash")]:
        sys.exit("Something is wrong:\n  " + "\n  ".join(bad))
    if not any(line.startswith("name AR OS") for line in said):
        sys.exit("The system does not call itself AR OS.")
    if shades < 60:
        sys.exit(f"The screen stays empty ({shades} colours). See vm-test/desktop.png.")
    print("The ISO starts and the desktop works.")


if __name__ == "__main__":
    main()
