#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Assemble the light and dark global themes, wallpaper metadata and session splash."""
import json
import shutil
import sys
from pathlib import Path

from art import logo

AUTH = [{"Name": "AR", "Website": "https://kingar1000.xyz"}]
DEFAULTS = """[kdeglobals][KDE]
widgetStyle={style}

[kdeglobals][General]
ColorScheme={scheme}

[kdeglobals][Icons]
Theme={icons}

[plasmarc][Theme]
name={shell}

[Wallpaper]
Image=Shoreline

[kcminputrc][Mouse]
cursorTheme=Bibata-Modern-{cursor}

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=kwin4_decoration_qml_{frame}
ButtonsOnLeft=XIA
ButtonsOnRight=
BorderSize=Tiny
BorderSizeAuto=false

[KSplash]
Theme={id}
"""


def main(share, src):
    for id_, title, scheme, icons, cursor, style, shell in (
            ("org.aros.light", "AR Light", "ARLight", "AR", "Classic", "kvantum", "aros"),
            ("org.aros.dark", "AR Dark", "ARDark", "AR-Dark", "Classic", "kvantum-dark", "aros-dark")):
        d = share / "plasma/look-and-feel" / id_
        (d / "contents/splash/images").mkdir(parents=True, exist_ok=True)
        (d / "contents/layouts").mkdir(exist_ok=True)
        (d / "contents/logout").mkdir(exist_ok=True)
        (d / "contents/previews").mkdir(exist_ok=True)
        (d / "contents/defaults").write_text(DEFAULTS.format(scheme=scheme, icons=icons, cursor=cursor, style=style, shell=shell, frame=shell.replace("-", "_"), id=id_))
        shutil.copy(src / "Splash.qml", d / "contents/splash/Splash.qml")
        shutil.copy(src / "Logout.qml", d / "contents/logout/Logout.qml")
        (d / "contents/splash/images/logo.svg").write_text(logo())
        shutil.copy(src / "layout-ar.js", d / "contents/layouts/org.kde.plasma.desktop-layout.js")
        for name in ("preview.png", "fullscreenpreview.jpg"):
            p = src / "previews" / f"{id_}-{name}"
            if p.exists():
                shutil.copy(p, d / "contents/previews" / name)
        (d / "metadata.json").write_text(json.dumps({
            "KPackageStructure": "Plasma/LookAndFeel",
            "KPlugin": {"Id": id_, "Name": title, "Description": "The AR OS desktop", "Authors": AUTH, "Category": "",
                        "License": "GPL-3.0-or-later", "Version": "1.0", "Website": "https://os.kingar1000.xyz"},
            "X-Plasma-APIVersion": "2"}, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
