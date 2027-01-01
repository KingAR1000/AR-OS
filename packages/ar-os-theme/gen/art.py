# SPDX-License-Identifier: GPL-3.0-or-later
"""Artwork of the AR OS system apps, on a 128 px grid.

Rules: one rounded tile, light from above, objects with soft shadows and gentle gradients,
one idea per icon. Only features that Qt's SVG renderer supports: no filters, masks or clips.
"""
import math
import re

from tokens import ACCENT

NS = 'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'
R = 54
_defs = []                              # every gradient made so far; a picture takes those it uses


def _hull(c=64, r=R, n=5.0, steps=160):
    out = []
    for i in range(steps):
        ca, sa = math.cos(2 * math.pi * i / steps), math.sin(2 * math.pi * i / steps)
        out.append((c + r * math.copysign(abs(ca) ** (2 / n), ca), c + r * math.copysign(abs(sa) ** (2 / n), sa)))
    return out


def used(body):
    """The gradients that a drawing refers to."""
    return "".join(_defs[i] for i in sorted({int(n) for n in re.findall(r"url\(#g(\d+)\)", body)}))


def poly(pts):
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"


def tile_path(r=R):
    return poly(_hull(r=r))


TILE = tile_path()


def clip(pts, r=R):
    """Cut a polygon to the tile."""
    hull = _hull(r=r)
    for i, a in enumerate(hull):
        b, out = hull[(i + 1) % len(hull)], []

        def side(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j, p in enumerate(pts):
            q = pts[j - 1]
            sp, sq = side(p), side(q)
            if (sp >= 0) != (sq >= 0):
                t = sq / (sq - sp)
                out.append((q[0] + t * (p[0] - q[0]), q[1] + t * (p[1] - q[1])))
            if sp >= 0:
                out.append(p)
        pts = out
    return poly(pts)


def _stops(cols):
    out = []
    for i, c in enumerate(cols):
        c, o = c if isinstance(c, tuple) else (c, 1)
        out.append(f'<stop offset="{i / (len(cols) - 1):.3f}" stop-color="{c}" stop-opacity="{o}"/>')
    return "".join(out)


def lin(*cols, a=(0, 0), b=(0, 1), box=None):
    i = f"g{len(_defs)}"
    if box:
        (x1, y1), (x2, y2), u = box[0], box[1], ' gradientUnits="userSpaceOnUse"'
    else:
        (x1, y1), (x2, y2), u = a, b, ""
    _defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{_stops(cols)}</linearGradient>')
    return f"url(#{i})"


def rad(*cols, c=(.5, .5), r=.5):
    i = f"g{len(_defs)}"
    _defs.append(f'<radialGradient id="{i}" cx="{c[0]}" cy="{c[1]}" r="{r}">{_stops(cols)}</radialGradient>')
    return f"url(#{i})"


def rr(x, y, w, h, r):
    return (f"M{x+r:g} {y:g}H{x+w-r:g}A{r:g} {r:g} 0 0 1 {x+w:g} {y+r:g}V{y+h-r:g}A{r:g} {r:g} 0 0 1 {x+w-r:g} {y+h:g}"
            f"H{x+r:g}A{r:g} {r:g} 0 0 1 {x:g} {y+h-r:g}V{y+r:g}A{r:g} {r:g} 0 0 1 {x+r:g} {y:g}Z")


def ci(x, y, r):
    return f"M{x-r:g} {y:g}A{r:g} {r:g} 0 1 1 {x+r:g} {y:g}A{r:g} {r:g} 0 1 1 {x-r:g} {y:g}Z"


def f(d, col="#fff", o=1):
    return f'<path d="{d}" fill="{col}" fill-rule="evenodd"' + (f' opacity="{o}"' if o != 1 else "") + "/>"


def s(d, w, col="#fff", o=1, cap="round"):
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"'
            + (f' opacity="{o}"' if o != 1 else "") + "/>")


def lift(d, col, dy=2.2, spread=6, a=.045):
    """A filled shape with a soft shadow below it."""
    sh = "".join(f'<path d="{d}" transform="translate(0 {dy})" stroke="#000" stroke-width="{w:.1f}" stroke-linejoin="round" fill-rule="evenodd" opacity="{a}"/>'
                 for w in (spread, spread * .72, spread * .46, spread * .2))
    return sh + f(d, col)


def slift(d, w, col, dy=2.2, a=.05):
    sh = "".join(f'<g transform="translate(0 {dy})">{s(d, w + k, "#000", a)}</g>' for k in (5, 3, 1.2))
    return sh + s(d, w, col)


def rot(g, deg, x=64, y=64):
    return f'<g transform="rotate({deg} {x} {y})">{g}</g>'


def tile(cols, art, edge=.12):
    body = lin(*cols)
    rim = lin(("#fff", .50), ("#fff", .06), ("#fff", .0), ("#fff", .10))
    shade = "".join(f'<path d="{TILE}" transform="translate({64 - 64*k:.2f} {64 - 64*k + dy:.2f}) scale({k})" opacity="{o}"/>'
                    for k, dy, o in ((1.050, 3.0, .025), (1.036, 2.7, .035), (1.022, 2.3, .045), (1.010, 1.8, .06), (1, 1.2, .10)))
    body = (f'{shade}{f(TILE, body)}{art}<path d="{tile_path(53.4)}" fill="none" stroke="{rim}" stroke-width="1.1"/>'
            f'<path d="{TILE}" fill="none" stroke="#000" stroke-opacity="{edge}" stroke-width=".7"/>')
    return f'<svg {NS} viewBox="0 0 128 128" width="128" height="128"><defs>{used(body)}</defs>{body}</svg>'


WHITE = ("#FFFFFF", "#ECEDEF")
SILVER = ("#F2F3F5", "#C3C6CC")
DARK = ("#4A4C51", "#1B1C1F")
SNOW = ("#FFFFFF", "#E4E8EE")

# The logo is a coast seen from above: sea, shallow water, surf and sand. One curve, the
# shoreline, is moved sideways for each band and cut to the tile.
SHORE = ((95, 0), (57, 41), (111, 55), (69, 74), (27, 93), (34, 101), (40, 128))


def _shore(y):
    """Where the shoreline is at this height."""
    p = SHORE[:4] if y < 74 else SHORE[3:]
    lo, hi = 0, 1
    for _ in range(30):
        t = (lo + hi) / 2
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        if a * p[0][1] + b * p[1][1] + c * p[2][1] + d * p[3][1] < y:
            lo = t
        else:
            hi = t
    return a * p[0][0] + b * p[1][0] + c * p[2][0] + d * p[3][0]


def coast(left=None, right=None, r=R):
    """The part of the tile between two shorelines, moved by left and right (None: the tile's own edge)."""
    a, b = [], []
    for i in range(121):
        u = math.sin(math.pi / 2 * (i / 60 - 1))
        y, w = 64 + r * u, r * (1 - abs(u) ** 5) ** .2
        k = math.hypot(1, (_shore(y + .5) - _shore(y - .5)))  # keeps the bands equally wide where the shore runs sideways
        x0, x1 = (64 - w if left is None else _shore(y) + left * k), (64 + w if right is None else _shore(y) + right * k)
        a.append((max(64 - w, min(64 + w, x0)), y))
        b.append((max(64 - w, min(64 + w, x1)), y))
    return poly(a + b[::-1])


def mark():
    """The logo in one colour, for the menu bar."""
    return f(coast(right=-3), "currentColor") + f(coast(left=9), "currentColor")


def logo():
    return tile(("#4CC2FF", "#0A47B8"), f(coast(left=-7), "#8FE0FF", .55) + f(coast(left=0), "#fff")
                + f(coast(left=9), lin("#FFE0AE", "#F6A655", "#E27D34")))


def files():
    back = "M29 43q0-7 7-7h16q3.500 0 6 2.400l3 2.900q2.200 2.200 5.500 2.200H92q7 0 7 7V84H29Z"
    return tile(("#5CC4FF", "#1E7BF2"), lift(back, lin("#D6EEFF", "#A9D6FB")) + f(rr(35, 46, 58, 20, 3), "#fff", .9)
                + lift(rr(27, 54, 74, 41, 7), lin("#FFFFFF", "#DCEEFD"), dy=-.6, spread=4, a=.035)
                + s("M54 82H74", 4.6, "#2F86E8", .75))


def gear_path(cx, cy, ro, ri, teeth, w=.24):
    pts = []
    for i in range(teeth):
        for off, r in ((-w - .09, ri), (-w + .03, ro), (w - .03, ro), (w + .09, ri)):
            a = 2 * math.pi * (i + off) / teeth
            pts.append((cx + r * math.sin(a), cy - r * math.cos(a)))
    return poly(pts)


def settings():
    metal = lin("#6A6D73", "#2E3034")
    spokes = ""
    for k in range(6):
        a = math.pi / 3 * k
        spokes += s(f"M{64 + 9*math.sin(a):.1f} {64 - 9*math.cos(a):.1f}L{64 + 30*math.sin(a):.1f} {64 - 30*math.cos(a):.1f}", 5.4, "#44474C")
    big = gear_path(64, 64, 43, 38.500, 40) + ci(64, 64, 31)
    return tile(("#E9EAED", "#AEB2B9"), f(ci(64, 64, 46.500), lin("#9A9EA6", "#D9DBDF")) + lift(big, metal, a=.05) + spokes
                + lift(gear_path(64, 64, 18.500, 15, 20) + ci(64, 64, 8), metal, dy=1, spread=3) + s(ci(64, 64, 36), 1.200, "#fff", .22))


def terminal():
    return tile(("#F4F5F6", "#B4B8BF"), f(tile_path(48.500), lin("#3B3D42", "#0E0F11")) + s(tile_path(48.300), 1, "#000", .55)
                + s("M33 41l12.500 10.500L33 62", 5.600) + s("M52 63H70", 5.600))


def store():
    bag = "M38 50h52l4.500 40q.7 7-6.500 7H40q-7.200 0-6.500-7Z"
    return tile(("#4CC0FF", "#1468F0"), s("M51 58V44a13 13 0 0 1 26 0V58", 5.400, "#E2F2FF") + lift(bag, lin("#FFFFFF", "#DDEEFF"))
                + s("M51 57.500V51M77 57.500V51", 5.400, "#8FC2F5") + s("M64 63V83M55 75l9 9 9-9", 6, lin("#3AA5FB", "#1468F0", box=((0, 62), (0, 86)))))


def calculator():
    o = ""
    sets = {"o": lin("#FFB340", "#F28A0C"), "g": lin("#C6C9CF", "#9DA1A9"), "d": lin("#75787F", "#54575D")}
    for r in range(4):
        for c in range(4):
            k = "o" if c == 3 else "g" if r == 0 else "d"
            x, y = 34.500 + 19.700 * c, 50.500 + 15.700 * r
            o += f(ci(x, y + .9, 6.900), "#000", .28) + f(ci(x, y, 6.900), sets[k])
    return tile(("#55585E", "#212327"), f(rr(27, 23, 74, 17, 4.500), lin("#0F1113", "#26292D")) + s("M88 27.500V35.500M85.500 29.500L88 27.500", 2.600) + s("M78 27.500H82.500L79.500 35.500", 2.600) + o)


def music():
    n = ("M52 42q0-4 4-4.900l28-6.300q5-1.100 5 4V78a11 9.500 0 1 1-7-8.700V48.500L59 53.700V85.500a11 9.500 0 1 1-7-8.700Z")
    return tile(("#FF6F85", "#F5183A"), lift(n, lin("#FFFFFF", "#FFE1E5")))


def hills(base, pts):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for k in range(14):
            u = k / 14
            out.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * (1 - math.cos(math.pi * u)) / 2))
    return out + [pts[-1], (pts[-1][0], base), (pts[0][0], base)]


def photos():
    peak = [(10, 92), (40, 50), (52, 65), (60, 58), (92, 96), (118, 118), (10, 118)]
    snow = "M40 50L47 60.500 43 63.500 39.500 60 35.500 64 31.500 62Z"
    return tile(("#4FB4F8", "#BFE6FC"), f(ci(86, 42, 11), rad("#FFF3B8", "#FFD84D")) + f(clip(peak), lin("#7D93AC", "#50667F")) + f(snow, "#fff", .92)
                + f(clip(hills(120, [(5, 88), (34, 80), (70, 95), (123, 72)])), lin("#5CC46B", "#2E9A50"))
                + f(clip(hills(120, [(5, 106), (48, 92), (84, 104), (123, 96)])), lin("#3FAF58", "#1D7F41")))


def reader():
    left = "M64 46Q52 36 31 37q-3 0-3 3V84q0 3 3 3 21-1 33 9Z"
    right = "M64 46Q76 36 97 37q3 0 3 3V84q0 3-3 3-21-1-33 9Z"
    ln = "".join(s(f"M36 {y}Q48 {y} 57 {y+4.500}M92 {y}Q80 {y} 71 {y+4.500}", 2.600, "#E8A15A", .75) for y in (50, 60, 70))
    return tile(("#FFB04A", "#F2711C"), lift(left + right, "#fff") + f(left, lin("#FFFFFF", "#F3E9DF", a=(0, 0), b=(1, 0))) + f(right, lin("#E9DACB", "#FFFFFF", a=(0, 0), b=(.5, 0))) + ln)


def video():
    t = "M53 45.500q0-5.500 4.800-2.800L88 60.500q4.500 3.500 0 7L57.800 85.300Q53 88 53 82.500Z"
    return tile(("#3A3D45", "#101114"), lift(ci(64, 64, 37), lin("#4DB9FF", "#1561EE")) + f(ci(64, 64, 37) + ci(64, 64, 35.600), "#fff", .35) + lift(t, lin("#FFFFFF", "#E3EFFF")))


def pencil():
    g = (lift("M59 24H69V84L64 97 59 84Z", "#F3B73A") + f("M59 24H62.500V84H59Z", "#FFD368") + f("M65.500 24H69V84H65.500Z", "#D9942A")
         + f("M59 84H69L64 97Z", "#F0D2A8") + f("M62.200 92.300H65.800L64 97Z", "#33353A") + f("M59 20q0-3 5-3t5 3V27H59Z", "#F0808A") + f(rr(58.700, 25, 10.600, 5, .8), lin("#E6E8EB", "#A9AEB6")))
    return rot(g, 40, 64, 64)


def editor():
    lines = "".join(s(f"M24 {y}H{x}", 2.400, "#C9CDD4", 1) for y, x in ((54, 104), (66, 104), (78, 104), (90, 104)))
    band = clip([(5, 5), (123, 5), (123, 36), (5, 36)])
    return tile(WHITE, f(band, lin("#FFD95A", "#F7B916")) + f(rr(10, 36, 108, 1.200, .5), "#000", .12) + lines + f'<g transform="translate(6 4)">{pencil()}</g>')


def archive():
    teeth = ""
    for i in range(10):
        x = 57.500 if i % 2 else 64.500
        teeth += f(rr(x, 13.500 + 5.400 * i, 6, 3.200, 1), lin("#7C828C", "#4F545C"))
    pull = rr(55, 66, 18, 12, 4)
    tab = rr(57.500, 76, 13, 27, 5.500) + rr(61.500, 90, 5, 8, 2.500)
    return tile(("#8EDB7B", "#2EA24B"), f("M55 10.500H73V68H55Z", "#1C7A38", .35) + teeth + lift(tab, lin("#FDFDFE", "#C4C8CF")) + lift(pull, lin("#FFFFFF", "#D3D6DB"), dy=1, spread=3))


def lens(x, y, r):
    return (lift(ci(x, y, r), lin("#F4F5F7", "#A8ADB5")) + f(ci(x, y, r * .86), lin("#2C2F34", "#0D0E10")) + f(ci(x, y, r * .66), rad("#3E7FD0", "#173A78", "#0A1530"))
            + f(ci(x, y, r * .30), rad("#0A1020", "#05070C")) + f(ci(x - r * .26, y - r * .30, r * .17), "#fff", .85) + f(ci(x + r * .24, y + r * .28, r * .09), "#9CC8FF", .7))


def screenshot():
    c = "M28 45V36q0-8 8-8H45M83 28H92q8 0 8 8V45M100 83V92q0 8-8 8H83M45 100H36q-8 0-8-8V83"
    return tile(("#6B7079", "#2A2C31"), slift(c, 5.600, "#fff") + lens(64, 64, 25))


def camera():
    body = rr(26, 44, 52, 40, 10)
    wing = "M83 58L98 47.500q4-2.500 4 2V78.500q0 4.500-4 2L83 70Z"
    return tile(("#6BE372", "#12B33C"), lift(body, lin("#FFFFFF", "#E3F8E7")) + lift(wing, lin("#FFFFFF", "#E3F8E7")))


def scanner():
    page = "M42 27H78L90 39V80H42Z"
    return tile(("#F5F7F9", "#C5CCD5"), lift(page, "#fff") + f("M78 27V39H90Z", "#D5DAE1") + "".join(s(f"M49 {y}H{x}", 2.800, "#B8C0CB") for y, x in ((40, 69), (49, 83), (58, 83)))
                + lift(rr(26, 68, 76, 27, 6), lin("#5A6069", "#2B2E33")) + f(rr(32, 68, 64, 3.400, 1.500), lin("#9BE9FF", "#2FB8F2")) + f(clip([(38, 56), (94, 56), (96, 68), (32, 68)]), lin(("#45C6FA", 0), ("#45C6FA", .45)))
                + f(ci(91, 84, 2.800), "#59DB6B") + s("M36 84H58", 3, "#fff", .35))


def disk():
    return tile(("#DDE0E5", "#9BA1AB"), lift(rr(28, 25, 72, 78, 9), lin("#F7F8FA", "#C6CAD1")) + lift(ci(64, 57, 27), lin("#FFFFFF", "#9BA1AB", a=(0, 0), b=(1, 1)))
                + f(ci(64, 57, 25.500), lin("#C9CED6", "#F4F6F8", "#AEB4BD", a=(0, 0), b=(1, 1))) + f(ci(64, 57, 8.500), lin("#8A9099", "#D8DBE0")) + f(ci(64, 57, 3.600), "#5C626B")
                + slift("M88 91L69 68", 5, "#5C626B") + f(ci(88, 91, 6), lin("#8A9099", "#4F555E")) + f(ci(40, 94, 2.600), "#38C35A"))


def omega():
    return tile(("#8FA0B8", "#4A5970"), slift("M36 92H54V87A28 28 0 1 1 74 87V92H92", 8.500, "#fff"))


def arc(cx, cy, ri, ro, a0, a1):
    n = 24
    p = [(cx + ro * math.sin(math.radians(a0 + (a1 - a0) * i / n)), cy - ro * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    q = [(cx + ri * math.sin(math.radians(a1 + (a0 - a1) * i / n)), cy - ri * math.cos(math.radians(a1 + (a0 - a1) * i / n))) for i in range(n + 1)]
    return poly(p + q)


def usage():
    o = lift(ci(64, 64, 41), "#fff")
    for ri, ro, a0, a1, c in ((13, 26, 0, 150, ("#53B7FF", "#2A83F0")), (13, 26, 150, 262, ("#FFC24A", "#F79A1C")), (13, 26, 262, 360, ("#6BD97B", "#2FAF4E")),
                              (27.500, 40, 0, 84, ("#7CCBFF", "#46A0F6")), (27.500, 40, 86, 148, ("#A4DBFF", "#74BBFA")), (27.500, 40, 152, 214, ("#FFD680", "#FBB548"))):
        o += f(arc(64, 64, ri, ro, a0 + 1.500, a1 - 1.500), lin(*c))
    return tile(WHITE, o)


def monitor():
    grid = "".join(s(f"M{x} 21V107", .8, "#3BD76A", .22) + s(f"M21 {x}H107", .8, "#3BD76A", .22) for x in (35.500, 50, 64, 78.500, 93))
    pulse = "M20 68H40L46 58 53 78 62 32 73 94 80 62 85 68H108"
    return tile(("#F4F5F6", "#B4B8BF"), f(tile_path(48.500), lin("#24282C", "#08090A")) + grid + s(pulse, 8, "#35E06B", .18) + s(pulse, 3.800, lin("#8CFFA8", "#2BD65E", box=((0, 30), (0, 95)))))


def computer():
    return tile(("#6CC5FF", "#2379EA"), lift(rr(31, 36, 66, 46, 5), lin("#3A3D42", "#1A1B1E")) + f(rr(34.500, 39.500, 59, 38, 2), lin("#FFFFFF", "#D4E9FC"))
                + lift("M22 83H106V85q0 7-8 7H30q-8 0-8-7Z", lin("#F8F9FA", "#B8BDC5"), dy=1.500, spread=4) + f("M54 83H74V84q0 2.500-3 2.500H57q-3 0-3-2.500Z", "#9298A1")
                + f(ci(64, 50, 3), "#2F86E8") + s("M61 57H64.500V69M60 69.500H69", 3.800, "#2F86E8"))


def key():
    k = ("M47 37A18 18 0 1 0 60.500 66.500L66 72H73V79H80V86L85 91H97V79L66.500 53.500A18 18 0 0 0 47 37Z" + ci(43, 50.500, 5.200))
    return tile(("#7F8794", "#3E4450"), lift(k, lin("#FFE08A", "#EFA722")) + s("M62 60L92 86", 2.200, "#B87A10", .55))


def phone():
    waves = s("M88 47a14 14 0 0 1 0 20", 5) + s("M96 38.500a26 26 0 0 1 0 37", 5, "#fff", .75)
    return tile(("#4ADBC8", "#0A93A6"), lift(rr(36, 26, 41, 76, 9), lin("#3A3D42", "#17181A")) + f(rr(39.500, 30, 34, 68, 6), lin("#FFFFFF", "#D3F3F1")) + f(rr(50, 33, 13, 3.600, 1.800), "#17181A")
                + s("M49 66l6 6 11-13", 5, "#12A3A8") + waves)


def printer():
    return tile(("#F5F7F9", "#C5CCD5"), lift(rr(43, 27, 42, 32, 3), "#fff") + lift(rr(27, 48, 74, 37, 8), lin("#6A7079", "#34373D")) + f(rr(27, 48, 74, 12, 6), "#fff", .10)
                + f(rr(38, 71, 52, 5, 2.500), "#16171A") + lift("M43 73H85V98q0 3-3 3H46q-3 0-3-3Z", lin("#E9ECEF", "#FFFFFF"), dy=1, spread=3) + s("M50 83H78M50 91H69", 2.800, "#5AA9F5") + f(ci(92, 57, 2.600), "#59DB6B"))


def emoji():
    return tile(("#FFE15C", "#F9AE17"), f("M46 45a5.500 8 0 1 0 .01 0ZM82 45a5.500 8 0 1 0 .01 0Z", "#5B3A08") + lift("M36 70H92Q90 97 64 97T36 70Z", "#5B3A08", dy=0, spread=2, a=.01) + f("M41 72.500H87L85.500 79H42.500Z", "#fff")
                + f("M49 91Q64 78 79 91 73 96.500 64 96.500T49 91Z", "#F0596B"))


def history():
    ar = "M31 64A33 33 0 1 0 41.500 40"
    return tile(("#46C98E", "#0E7F63"), slift(ar, 6.500, "#fff") + lift("M34 30L36.500 50 54.500 42Z", "#fff") + slift("M64 47V66L77 74", 6.500, "#fff"))


def install():
    return tile(SNOW, lift(rr(28, 68, 72, 30, 8), lin("#FAFBFC", "#BFC4CC")) + f(rr(28, 86, 72, 12, 6), "#8A9099", .30) + f(ci(90, 91, 2.800), "#38C35A") + s("M37 91H60", 3, "#7A808A", .7)
                + lift("M57 28q0-3 3-3h8q3 0 3 3V50H81.500q4 0 1.500 3L66.500 72.500q-2.500 2.800-5 0L45 53q-2.500-3 1.500-3H57Z", lin("#4DB9FF", "#1561EE")))


def windows_apps():
    t = "M57 58.500q0-3.500 3-1.800L78 67.200q2.800 2 0 4L60 81.800q-3 1.700-3-1.800Z"
    return tile(("#5CC4FF", "#1E6FE8"), lift(rr(26, 31, 76, 64, 8), "#fff") + f("M34 31H94a8 8 0 0 1 8 8V46H26V39a8 8 0 0 1 8-8Z", lin("#EFF1F4", "#D5D9DF"))
                + s("M88 36l5 5M93 36l-5 5M75 38.500H81", 2.200, "#5C626B") + f(rr(32, 36.500, 20, 4, 2), "#9EA4AE") + f(t, lin("#4DB9FF", "#1561EE")))


def launchpad():
    cs = (("#FF7C8D", "#F5183A"), ("#FFC24A", "#F68A12"), ("#7BE08A", "#25A74A"), ("#5CC4FF", "#1E7BF2"), ("#8B93A1", "#4A505B"), ("#4ADBC8", "#0A93A6"),
          ("#FFE15C", "#F9AE17"), ("#FF9A5C", "#EE5A1C"), ("#6AA8FF", "#2759D8"))
    return tile(("#E9EBEE", "#B9BEC6"), "".join(lift(rr(31 + 24 * (i % 3), 31 + 24 * (i // 3), 18, 18, 5), lin(*c), dy=1, spread=2.500) for i, c in enumerate(cs)))


SHIELD = "M64 27Q78 36 95 37V63Q95 89 64 102 33 89 33 63V37Q50 36 64 27Z"


def shield():
    half = "M64 27Q78 36 95 37V63Q95 89 64 102Z"
    return tile(SNOW, lift(SHIELD, lin("#6FE07F", "#1FA046")) + f(half, "#000", .09) + slift("M50 65l10 10 19-21", 7.200, "#fff", dy=1.400))


def confine():
    return tile(("#5B78A8", "#26395C"), slift(tile_path(33), 4, "#fff") + lift(rr(47, 47, 34, 34, 8), lin("#FFFFFF", "#D3E2FA")))


def lock():
    return tile(("#9AA1AD", "#525964"), s("M48 60V46a16 16 0 0 1 32 0V60", 8, lin("#F6F7F9", "#C3C8D0")) + lift(rr(37, 56, 54, 42, 9), lin("#FFE08A", "#EFA722")) + f(ci(64, 73, 5.400) + "M61 75H67L69 86H59Z", "#7A4E06"))


def look():
    sw = (("#FF7C8D", "#F5183A"), ("#FFC24A", "#F68A12"), ("#7BE08A", "#25A74A"), ("#5CC4FF", "#1E7BF2"))
    pal = "M64 28C42 28 26 43 26 64s15 36 34 36c7 0 10-5 7-11-3.500-7 1-12 9-12h10c10 0 16-6 16-16C102 41 85 28 64 28Z"
    return tile(WHITE, lift(pal, lin("#E8C08A", "#C28F50")) + "".join(lift(ci(x, y, 7), lin(*c), dy=1, spread=2) for (x, y), c in zip(((44, 74), (43, 53), (60, 42), (81, 48)), sw)))


def tips():
    return tile(("#FFDC55", "#F7A613"), lift("M64 26a27 27 0 0 0-16 48.700q5 4 5 9.300h22q0-5.300 5-9.300A27 27 0 0 0 64 26Z", lin("#FFFFFF", "#FFF3CF")) + s("M57 58l7 7 7-7M64 65V82", 3.400, "#F0A010")
                + lift(rr(53, 86, 22, 6.500, 3.200), lin("#FFFFFF", "#D9DBDF"), dy=1, spread=2) + lift(rr(56.500, 94.500, 15, 5.500, 2.700), lin("#F1F2F4", "#C4C7CD"), dy=1, spread=2))


def chip():
    pins = "".join(s(f"M{x} 30V98M30 {x}H98", 4.600, "#E9C46A") for x in (46, 58, 70, 82))
    return tile(("#3FAE7C", "#12654A"), pins + lift(rr(38, 38, 52, 52, 7), lin("#4A4D53", "#1B1C1F")) + f(rr(49, 49, 30, 30, 4), lin("#2A2C30", "#3F4247")) + f(ci(45, 45, 2.200), "#fff", .5))


def about():
    return tile(("#6CC5FF", "#1E6FE8"), lift(ci(64, 41, 7.500), "#fff") + slift("M55 58H66V89M53 90H78", 8, "#fff"))


def update():
    a, b = "M94 57A31 31 0 0 0 39 45", "M34 71A31 31 0 0 0 89 83"
    return tile(("#8D949F", "#4B515B"), slift(a, 7.500, "#fff") + slift(b, 7.500, "#fff") + lift("M32 34V55H53Z", "#fff") + lift("M96 94V73H75Z", "#fff"))


def access():
    man = s("M45 55l19 3.500L83 55M64 58.500V71L55.500 89M64 71l8.500 18", 6.200)
    return tile(("#4CB4FF", "#1262EA"), s(ci(64, 64, 38), 5.400) + f(ci(64, 44, 6.400), "#fff") + man)


def games():
    pad = "M44 42H84Q99 42 103 66 107 91 96 92 89 92.500 82 82 80 79.500 76 79.500H52Q48 79.500 46 82 39 92.500 32 92 21 91 25 66 29 42 44 42Z"
    return tile(("#7E8896", "#2F353F"), lift(pad, lin("#FFFFFF", "#D3D7DD")) + s("M45 54V68M38 61H52", 5.400, "#4A505B") + "".join(f(ci(x, y, 3.500), c) for x, y, c in
                ((83, 53, "#25A74A"), (91, 61, "#F5183A"), (75, 61, "#1E7BF2"), (83, 69, "#F9AE17"))))


def creative():
    g = (lift("M60 22q4-6 8 0V68H60Z", lin("#FF8B6B", "#E2432A", a=(0, 0), b=(1, 0))) + f(rr(57.500, 66, 13, 11, 2), lin("#8A9099", "#F4F6F8", "#8A9099", a=(0, 0), b=(1, 0)))
         + lift("M57.500 77H70.500Q74 90 64 104 54 90 57.500 77Z", lin("#4DB9FF", "#1561EE")))
    swipe = "M22 92Q38 74 52 88T86 86Q98 80 105 87 96 104 76 101T44 102 22 92Z"
    return tile(WHITE, f(swipe, lin("#7CD0FF", "#2A83F0", a=(0, 0), b=(1, 0))) + rot(g, 38, 64, 70))


def mail():
    return tile(("#59C2FF", "#1567F0"), lift(rr(25, 40, 78, 50, 7), lin("#FFFFFF", "#E1EFFD")) + s("M29 87L54 65M99 87L74 65", 2.600, "#A9CDF2") + lift("M27 44q2-4 6-4H95q4 0 6 4L69.500 71q-5.500 4.500-11 0Z", lin("#FFFFFF", "#F0F7FE"), dy=1.400, spread=3))


def dev():
    return tile(("#3F4C63", "#161C28"), slift("M46 43L26 64 46 85M82 43L102 64 82 85", 7, "#fff") + slift("M71 36L57 92", 7, "#5CC4FF"))


def bug():
    legs = s("M42 52L31 44M40 67H27M42 82L31 91M86 52L97 44M88 67H101M86 82L97 91M56 36L50 27M72 36L78 27", 5, "#33363B")
    return tile(SNOW, legs + lift("M64 34q12 0 14 12H50q2-12 14-12Z", lin("#5C626B", "#33363B")) + lift("M43 48H85Q90 98 64 98T43 48Z", lin("#FF7C6B", "#D92A2A")) + s("M64 50V96", 3, "#8E1414", .7)
                + "".join(f(ci(x, y, 4), "#6E1010", .75) for x, y in ((53, 62), (75, 62), (54, 79), (74, 79))))


def firewall():
    o = ""
    for r in range(4):
        w, off = 22, (0 if r % 2 else -11)
        for c in range(5):
            x0, x1, y = max(29, 29 + off + c * 24), min(99, 29 + off + c * 24 + w), 40 + r * 15
            if x1 - x0 > 5:
                o += f(rr(x0, y, x1 - x0, 13, 2), lin("#FF9A6B", "#D8502A"))
    return tile(SNOW, lift(rr(26, 37, 76, 64, 5), "#F1E3DA") + o)


def office():
    back = rot(lift(rr(34, 34, 44, 56, 5), lin("#FFC27A", "#F2872B")), -13, 56, 62) + rot(lift(rr(50, 34, 44, 56, 5), lin("#7FDB9B", "#2FA65A")), 13, 72, 62)
    page = lift(rr(40, 33, 48, 64, 5), lin("#FFFFFF", "#EEF4FC")) + s("M49 46H79M49 55H79M49 64H67", 4, "#8FA6C6") + "".join(f(rr(x, 90 - h, 7, h, 2), c) for x, h, c in ((49, 10, "#3B8CF0"), (60, 16, "#2FA65A"), (71, 21, "#F2872B")))
    return tile(("#6FB4FF", "#2268DC"), back + page)


SYSTEM = {
    "ar-office libreoffice-startcenter": office,
    "ar-os-logo ar-center distributor-logo": logo,
    "org.kde.dolphin system-file-manager dolphin file-manager": files,
    "preferences-system systemsettings preferences-desktop org.kde.systemsettings": settings,
    "utilities-terminal org.kde.konsole konsole terminal": terminal,
    "plasmadiscover org.kde.discover system-software-install software-store": store,
    "accessories-calculator org.kde.kcalc kcalc calc": calculator,
    "elisa org.kde.elisa multimedia-audio-player audio-player": music,
    "gwenview org.kde.gwenview multimedia-photo-viewer": photos,
    "okular org.kde.okular": reader,
    "haruna org.kde.haruna com.georgefb.haruna multimedia-video-player": video,
    "kate org.kde.kate kwrite org.kde.kwrite accessories-text-editor": editor,
    "ark org.kde.ark": archive,
    "spectacle org.kde.spectacle applets-screenshooter": screenshot,
    "kamoso org.kde.kamoso camera-web": camera,
    "skanpage org.kde.skanpage scanner": scanner,
    "partitionmanager org.kde.partitionmanager": disk,
    "accessories-character-map org.kde.kcharselect": omega,
    "filelight org.kde.filelight": usage,
    "utilities-system-monitor org.kde.plasma-systemmonitor ksysguardd": monitor,
    "hwinfo org.kde.kinfocenter": computer,
    "kwalletmanager org.kde.kwalletmanager kwalletmanager2": key,
    "kdeconnect org.kde.kdeconnect": phone,
    "printer system-config-printer preferences-devices-printer": printer,
    "preferences-desktop-emoticons org.kde.plasma.emojier": emoji,
    "timeshift": history,
    "calamares ar-install": install,
    "tools-report-bug": bug,
    "ar-windows-apps": windows_apps, "ar-launchpad": launchpad, "ar-shield security-high": shield, "ar-confine": confine, "ar-lock": lock,
    "ar-look preferences-desktop-theme preferences-desktop-theme-global": look, "ar-tips": tips, "ar-chip ar-gpu": chip, "ar-about help-about": about,
    "ar-update system-software-update": update, "ar-access preferences-desktop-accessibility": access, "ar-games applications-games": games,
    "ar-creative applications-graphics": creative, "ar-mail internet-mail": mail, "ar-dev applications-development": dev,
    "preferences-security-firewall network-firewall": firewall,
}
