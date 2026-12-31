#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the logo for terminals (fastfetch) from a square PNG of it, two pixels per character.

    rsvg-convert -w 512 ar-os-logo.svg -o logo.png
    gen/terminal_logo.py logo.png 30 > ../ar-os-base/root/usr/share/ar-os/logo.ansi
"""
import sys

from PIL import Image

im = Image.open(sys.argv[1]).convert("RGBA")
im = im.crop(im.getchannel("A").point(lambda a: 255 * (a > 200)).getbbox())
w = int(sys.argv[2])
im = im.convert("RGBa").resize((w, w), Image.Resampling.BOX).convert("RGBA")
for y in range(0, w, 2):
    line = ""
    for x in range(w):
        top, low = im.getpixel((x, y)), im.getpixel((x, y + 1))
        a, b = top[3] > 127, low[3] > 127
        fg, bg = "38;2;{};{};{}", "48;2;{};{};{}"
        if a and b:
            line += f"\x1b[{fg.format(*top[:3])};{bg.format(*low[:3])}m▀\x1b[0m"
        elif a or b:
            line += f"\x1b[{fg.format(*(top if a else low)[:3])}m{'▀' if a else '▄'}\x1b[0m"
        else:
            line += " "
    print(line)
