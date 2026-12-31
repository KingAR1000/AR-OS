# SPDX-License-Identifier: GPL-3.0-or-later
"""Install the extras chosen during setup, or queue them for the first online start.

An extra that fails to download must never spoil the installation itself.
"""
import json
import os
import shutil
import subprocess

import libcalamares

status = "Installing your extras"


def pretty_name():
    return "Installing your extras"


def pretty_status_message():
    return status


def chosen():
    ids = []
    for op in libcalamares.globalstorage.value("packageOperations") or []:
        for key in ("install", "try_install"):
            for p in op.get(key, []):
                ids.append(p["package"] if isinstance(p, dict) else p)
    return list(dict.fromkeys(ids))


def run():
    global status
    ids = chosen()
    if not ids:
        return None
    root = libcalamares.globalstorage.value("rootMountPoint")
    failed = ids
    if libcalamares.globalstorage.value("hasInternet"):
        resolv, backup = f"{root}/etc/resolv.conf", f"{root}/etc/resolv.conf.ar"
        if os.path.lexists(resolv):
            os.rename(resolv, backup)
        shutil.copy("/etc/resolv.conf", resolv)
        try:
            p = subprocess.Popen(["chroot", root, "/usr/bin/ar-feature", "--json", "install", *ids],
                                 stdout=subprocess.PIPE, text=True)
            for line in p.stdout:
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                if ev["type"] == "progress":
                    libcalamares.job.setprogress(ev["percent"] / 100)
                elif ev["type"] in ("feature", "status", "error", "warning"):
                    status = ev["text"]
                    libcalamares.utils.debug(status)
                elif ev["type"] == "finished":
                    failed = ev["failed"]
            p.wait()
        finally:
            os.unlink(resolv)
            if os.path.lexists(backup):
                os.rename(backup, resolv)
    if failed:
        libcalamares.utils.warning(f"Queued for the first start: {failed}")
        subprocess.run(["chroot", root, "/usr/bin/ar-feature", "queue", *failed])
    return None
