#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Package the AR OS wallpaper for Plasma. The picture is drawn by shoreline.py."""
import json
import sys
from pathlib import Path

from PIL import Image

AUTHORS = [{"Name": "AR", "Website": "https://kingar1000.xyz"}]

if __name__ == "__main__":
    out, scale = Path(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 1
    src = Path(__file__).resolve().parent.parent / "src/wallpapers"
    for name in ("Shoreline",):
        for mode, sub in (("light", "images"), ("dark", "images_dark")):
            im = Image.open(src / f"{name.lower()}-{mode}.jpg")
            to = out / name / "contents" / sub
            to.mkdir(parents=True, exist_ok=True)
            wide = im.crop((0, (im.height - im.width * 9 // 16) // 2, im.width, (im.height + im.width * 9 // 16) // 2))
            wide.resize((1920, 1080), Image.LANCZOS).save(to / "1920x1080.jpg", quality=92, optimize=True)
            w, h = round(im.width * scale), round(im.height * scale)
            im.resize((w, h), Image.LANCZOS).save(to / f"{w}x{h}.jpg", quality=92, optimize=True)
        (out / name / "metadata.json").write_text(json.dumps({"KPlugin": {"Id": name, "Name": name, "Authors": AUTHORS, "License": "GPL-3.0-or-later"}}, indent=2))
