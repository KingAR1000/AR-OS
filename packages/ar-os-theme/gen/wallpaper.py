#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Package the AR OS wallpapers for Plasma. The picture is drawn by shoreline.py; the coloured ones are tinted here."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops

# Two colours that meet across the picture, for each coloured version.
COLOURS = {"Ocean": ("#1b6bff", "#22c3e6"), "Dusk": ("#7a3cf0", "#ff5f9e"), "Ember": ("#f0443a", "#ffa62b"), "Lagoon": ("#0aa39a", "#5fd35a"), "Dune": ("#c77b3f", "#e9b872")}
AUTHORS = [{"Name": "AR", "Website": "https://kingar1000.xyz"}]

def ramp(im, stops):
    """A grey picture in colour: stops are (brightness, (r, g, b))."""
    table = []
    for c in range(3):
        for v in range(256):
            x = v / 255
            lo = max((s for s in stops if s[0] <= x), key=lambda s: s[0])
            hi = min((s for s in stops if s[0] >= x), key=lambda s: s[0])
            t = 0 if hi[0] == lo[0] else (x - lo[0]) / (hi[0] - lo[0])
            table.append(round(lo[1][c] + (hi[1][c] - lo[1][c]) * t))
    grey = im.convert("L")
    return Image.merge("RGB", (grey, grey, grey)).point(table)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def tint(im, colours, dark):
    """Shadows and shine in the first colour at the top left, slowly turning into the second one."""
    made = []
    for colour in colours:
        c = tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))
        if dark:
            made.append(ramp(im, [(0, mix((4, 5, 9), c, .05)), (.16, mix((4, 5, 9), c, .34)), (.5, mix((4, 5, 9), c, .9)), (1, mix(c, (255, 255, 255), .72))]))
        else:
            made.append(ramp(im, [(0, mix(c, (0, 0, 0), .5)), (.62, mix(c, (0, 0, 0), .06)), (.84, mix(c, (255, 255, 255), .34)), (.95, mix(c, (255, 255, 255), .66)), (1, mix(c, (255, 255, 255), .9))]))
    line = Image.linear_gradient("L")
    across = ImageChops.add(line.rotate(90), line, scale=2).resize(im.size, Image.BICUBIC)
    return Image.composite(made[1], made[0], across)


def save(im, to, sizes, quality):
    to.mkdir(parents=True, exist_ok=True)
    wide = im.crop((0, (im.height - im.width * 9 // 16) // 2, im.width, (im.height + im.width * 9 // 16) // 2))
    for w, h in sizes:
        (wide if w * 9 == h * 16 else im).resize((w, h), Image.LANCZOS).save(to / f"{w}x{h}.jpg", quality=quality, optimize=True)


if __name__ == "__main__":
    out, scale = Path(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 1
    src = Path(__file__).resolve().parent.parent / "src/wallpapers"
    for mode, sub in (("light", "images"), ("dark", "images_dark")):
        im = Image.open(src / f"shoreline-{mode}.jpg")
        full = (round(im.width * scale), round(im.height * scale))
        save(im, out / "Shoreline/contents" / sub, [(1920, 1080), full], 92)
        im = im.resize((2880, 1800), Image.LANCZOS)
        for name, colours in COLOURS.items():
            save(tint(im, colours, mode == "dark"), out / f"Shoreline{name}/contents" / sub, [(1920, 1080), (2880, 1800)], 90)
    for name in ("", *COLOURS):
        about = {"Id": f"Shoreline{name}", "Name": f"Shoreline {name}".strip(), "Authors": AUTHORS, "License": "GPL-3.0-or-later"}
        (out / f"Shoreline{name}/metadata.json").write_text(json.dumps({"KPlugin": about}, indent=2))
