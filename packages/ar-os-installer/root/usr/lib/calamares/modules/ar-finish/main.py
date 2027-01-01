# SPDX-License-Identifier: GPL-3.0-or-later
"""Turn the copied live system into a normal installed one."""
import os
import shutil
import subprocess

import libcalamares

LIVE_ONLY = ["ar-os-installer", "calamares", "live-boot", "live-boot-initramfs-tools", "live-config",
             "live-config-systemd", "live-tools", "user-setup"]


def pretty_name():
    return "Finishing touches"


def run():
    root = libcalamares.globalstorage.value("rootMountPoint")
    have = subprocess.run(["chroot", root, "dpkg-query", "-W", "-f", "${Package} ${db:Status-Abbrev}\n", *LIVE_ONLY],
                          capture_output=True, text=True).stdout
    gone = [ln.split()[0] for ln in have.splitlines() if " ii" in ln]
    if gone:
        r = subprocess.run(["chroot", root, "env", "DEBIAN_FRONTEND=noninteractive", "apt-get", "-y", "purge", "--autoremove", *gone],
                           capture_output=True, text=True)
        if r.returncode:
            libcalamares.utils.warning(f"Live packages were not removed: {r.stdout[-1500:]}{r.stderr[-1500:]}")
    # sources.list is written by live-build after our hooks, and repeats sources.list.d/debian.sources.
    for path in ("/etc/dpkg/dpkg.cfg.d/ar-installer", "/etc/apt/sources.list"):
        if os.path.exists(root + path):
            os.unlink(root + path)
    # Updates of AR OS itself. Added last, so that installing never depends on that server.
    source = root + "/usr/share/ar-os/ar-os.sources"
    if os.path.exists(source):
        shutil.copy(source, root + "/etc/apt/sources.list.d/")
    # The live session logs in automatically. The installed system does so only if asked to.
    for path in ("/etc/sddm.conf", "/etc/sddm.conf.d/live.conf"):
        full = root + path
        if not libcalamares.globalstorage.value("autoLoginUser") and os.path.exists(full) and "[Autologin]" in open(full).read():
            os.unlink(full)
    subprocess.run(["chroot", root, "/usr/lib/ar-os/ar-boot-name"], check=False)
    os.sync()
    return None
