#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the Shoreline wallpaper: raised bands that follow the coast in the logo, lit from above.

Run by hand after a change (needs numpy); the pictures are kept in src/wallpapers.
  python3 gen/shoreline.py [WIDTH HEIGHT]
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LIGHT = np.array((-.30, -1.)) / math.hypot(.30, 1)
SPACING, HALF_WIDTH = .42, .105  # in picture heights


def rounded(points):
    """Lines and arcs along (x, y, radius) points."""
    pts = [np.array(p[:2], float) for p in points]
    parts, start = [], pts[0]
    for i in range(1, len(pts) - 1):
        a, b, c, r = pts[i - 1], pts[i], pts[i + 1], points[i][2]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        turn = math.acos(np.clip(u @ v, -1, 1))
        middle = (u + v) / np.linalg.norm(u + v)
        t = r / math.tan(turn / 2)
        parts += [("line", start, b + u * t), ("arc", b + middle * r / math.sin(turn / 2), r, -middle, (math.pi - turn) / 2)]
        start = b + v * t
    return parts + [("line", start, pts[-1])]


def distance(parts, x, y):
    nearest = np.full(x.shape, 9.)
    for part in parts:
        if part[0] == "line":
            a, b = part[1:]
            ab = b - a
            t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1)
            d = np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1])
        else:
            o, r, middle, half = part[1:]
            dx, dy = x - o[0], y - o[1]
            length = np.hypot(dx, dy) + 1e-9
            d = np.where((dx * middle[0] + dy * middle[1]) / length > math.cos(half), abs(length - r), 9.)
        nearest = np.minimum(nearest, d)
    return nearest


def coast(offset, x=.98, top=.13, drop=.72, angle=math.radians(47), radius=1.15):
    """One of a family of parallel S curves."""
    q = np.array([offset, offset * math.tan(angle / 2)])
    a, c = np.array([x, top]) + q, np.array([x - drop * math.tan(angle), top + drop]) + q
    return rounded([(a[0], -.6), (*a, max(.17, radius - offset)), (*c, max(.17, radius + offset)), (c[0], 1.6)])


def draw(w, h, dark):
    y, x = (np.mgrid[0:h, 0:w].astype("f4") + .5) / h
    v = np.full(x.shape, .004 if dark else .93, "f4")
    for band in range(-3, 3):  # back to front, each lighting or shading what lies behind it
        d = distance(coast(band * SPACING), x, y) - HALF_WIDTH
        gy, gx = np.gradient(d, 1 / h)
        lit = .5 + .5 * np.clip(gx * LIGHT[0] + gy * LIGHT[1], -1, 1)
        out, inside, cover = np.maximum(d, 0), np.maximum(-d, 0), np.clip(.5 - d * h, 0, 1)
        sweep = .82 + .18 * np.sin(x * 2 + y * 1.1 + .5)
        edge = np.exp(-(d * h / (h / 1600)) ** 2)
        if dark:
            glow = (.10 + .56 * lit ** 1.45) * np.exp(-(out / .078) ** 1.3) * sweep
            body = .004 + (.055 * (1 - lit) ** 2 + .012) * np.exp(-(inside / .055) ** 1.2)
            v = v + (1 - v) * glow * (1 - cover)
            v = v * (1 - cover) + body * cover + edge * (.06 + .62 * lit ** 2.2) * sweep
        else:
            shadow = (.03 + .34 * (1 - lit) ** 1.6) * np.exp(-(out / .075) ** 1.15)
            body = .945 - .05 * (1 - lit) * np.exp(-inside / .05) + .025 * lit * np.exp(-inside / .04)
            v = v * (1 - shadow * (1 - cover)) * (1 - cover) + body * cover + edge * (.03 + .12 * lit)
    rgb = np.clip(np.stack([v * k for k in ((.94, .96, 1) if dark else (.985, .99, 1))], -1), 0, 1)
    noise = np.random.default_rng(1).random((h, w, 1)) - .5  # keeps the long gradients free of bands
    return Image.fromarray(np.clip(np.round(rgb * 255 + noise), 0, 255).astype("u1"))


if __name__ == "__main__":
    size = [int(v) for v in sys.argv[1:3]] or [3840, 2400]
    to = Path(__file__).resolve().parent.parent / "src/wallpapers"
    for mode in ("light", "dark"):
        draw(*size, mode == "dark").save(to / f"shoreline-{mode}.jpg", quality=95, subsampling=0, optimize=True)
