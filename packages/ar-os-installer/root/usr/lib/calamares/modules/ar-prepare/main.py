# SPDX-License-Identifier: GPL-3.0-or-later
"""Install the boot loader package for this computer from the USB stick (offline)."""
import glob
import os
import shutil
import subprocess

import libcalamares

DEBS = "/usr/share/ar-os/boot-debs"


def pretty_name():
    return "Preparing the new system"


def run():
    root = libcalamares.globalstorage.value("rootMountPoint")
    efi = os.path.isdir("/sys/firmware/efi/efivars")
    pkg = "grub-efi-amd64" if efi else "grub-pc"

    # Faster unpacking; removed again by ar-finish.
    with open(f"{root}/etc/dpkg/dpkg.cfg.d/ar-installer", "w") as f:
        f.write("force-unsafe-io\n")
    if pkg == "grub-pc":
        # Tell grub-pc which disk it lives on, so its future updates reach the boot sector.
        boot = libcalamares.globalstorage.value("bootLoader") or {}
        disk = boot.get("installPath")
        if disk:
            subprocess.run(["chroot", root, "debconf-set-selections"], text=True,
                           input=f"grub-pc grub-pc/install_devices multiselect {disk}\n")

    debs = glob.glob(f"{root}{DEBS}/{pkg}_*.deb")
    if not debs:
        return ("The boot loader could not be prepared", f"{pkg} is missing from the installation medium")
    r = subprocess.run(["chroot", root, "env", "DEBIAN_FRONTEND=noninteractive", "dpkg", "-i", debs[0].removeprefix(root)],
                       capture_output=True, text=True)
    if r.returncode:
        return ("The boot loader could not be prepared", f"{pkg}: {r.stdout[-1500:]}{r.stderr[-1500:]}")
    shutil.rmtree(f"{root}{DEBS}")
    if any("luksMapperName" in p for p in libcalamares.globalstorage.value("partitions") or []):
        with open(f"{root}/etc/initramfs-tools/conf.d/ar-permissions", "w") as f:
            f.write("UMASK=0077\n")
    return None
