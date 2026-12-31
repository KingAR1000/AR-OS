#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Raster assets: boot splash, boot menu, login backdrop and installer artwork."""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from art import SYSTEM, logo

FONTS = Path("/usr/share/fonts")


def png(svg, path, size):
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", str(path)], input=svg.encode(), check=True)


def pill(w, h, fill, r=None, outline=None):
    s = 4
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * s - 1, h * s - 1), (r or h / 2) * s, fill, outline, s if outline else 0)
    return im.resize((w, h), Image.LANCZOS)


def grub_font(name, size, pattern, out):
    src = sorted(FONTS.rglob(pattern))
    if not src:
        raise SystemExit(f"Font {pattern} not found below {FONTS}")
    subprocess.run(["grub-mkfont", "-n", name, "-s", str(size), "-o", str(out), str(src[0])], check=True)


def main(share):
    dark = Image.open(share / "wallpapers/Shoreline/contents/images_dark/1920x1080.jpg")
    ply, sddm, grub, inst = (share / p for p in ("plymouth/themes/ar-os", "sddm/themes/ar-os", "grub/themes/ar-os", "ar-os/installer-art"))
    for d in (ply, sddm, grub, inst, share / "pixmaps"):
        d.mkdir(parents=True, exist_ok=True)

    png(logo(), ply / "logo.png", 400)
    pill(320, 4, (255, 255, 255, 40)).save(ply / "track.png")
    pill(320, 4, (241, 241, 246, 255)).save(ply / "bar.png")
    pill(300, 42, (255, 255, 255, 34), outline=(255, 255, 255, 70)).save(ply / "field.png")

    shade = Image.new("RGB", dark.size, "#08080A")
    Image.blend(dark, shade, .30).save(sddm / "background.jpg", quality=92)  # white text must stay readable
    Image.blend(dark, shade, .55).save(grub / "background.png")
    png(logo(), grub / "logo.png", 96)
    big = pill(200, 46, (255, 255, 255, 46), 12)
    xs, ys = (0, 12, 188, 200), (0, 12, 34, 46)
    for name, i, j in (("nw", 0, 0), ("n", 1, 0), ("ne", 2, 0), ("w", 0, 1), ("c", 1, 1), ("e", 2, 1), ("sw", 0, 2), ("s", 1, 2), ("se", 2, 2)):
        part = big.crop((xs[i], ys[j], xs[i + 1], ys[j + 1]))
        part.save(grub / f"select_{name}.png")
        Image.new("RGBA", part.size).save(grub / f"item_{name}.png")  # same size, so rows do not move
    grub_font("Inter", 14, "Inter-Regular.*", grub / "inter-14.pf2")
    grub_font("Inter Medium", 18, "Inter-Medium.*", grub / "inter-18.pf2")
    grub_font("JetBrains Mono", 16, "JetBrainsMono-Regular.*", grub / "mono-16.pf2")

    icons = {n: draw for names, draw in SYSTEM.items() for n in names.split()}
    png(logo(), share / "pixmaps/ar-os-logo.png", 256)
    png(logo(), inst / "logo.png", 256)
    dark.resize((1280, 720), Image.LANCZOS).save(inst / "backdrop.jpg", quality=92)
    for key in ("ar-windows-apps", "ar-os-logo", "timeshift", "plasmadiscover"):
        png(icons[key](), inst / f"{key}.png", 256)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
