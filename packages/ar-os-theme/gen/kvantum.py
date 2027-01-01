#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate the control style: buttons, fields, menus, lists, tabs and scroll bars of every Qt program.

Kvantum draws the result. One theme per look: AROS, AROSDark, AROSGlass and AROSGlassDark.
"""
import math
import sys
from pathlib import Path

from tokens import DARK, LIGHT

PARTS = {"topleft": (0, 0), "top": (1, 0), "topright": (2, 0), "left": (0, 1), "": (1, 1),
         "right": (2, 1), "bottomleft": (0, 2), "bottom": (1, 2), "bottomright": (2, 2)}
MENU = ((8, 6), (11, 8))                        # corner radius and padding of menus: solid, glass


class Sheet:
    """Lays elements out on one SVG. Every element is found by its id, so the position is free."""

    def __init__(self):
        self.out, self.x, self.y, self.row = [], 0, 0, 0

    def place(self, w, h):
        if self.x + w > 900:
            self.x, self.y, self.row = 0, self.y + self.row + 6, 0
        x, y = self.x, self.y
        self.x += w + 6
        self.row = max(self.row, h)
        return x, y

    def box(self, name, r, fill=None, line=None, width=1, f=None, edge=None, ring=None):
        """A rounded box in nine parts: fill, hairline, a darker lower edge and a focus ring around it."""
        f, mid = max(f or r, 1), 12
        n = 2 * f + mid
        ox, oy = self.place(n, n)
        pos, size = (0, f, f + mid), (f, mid, f)
        for part, (cx, cy) in PARTS.items():
            x, y, w, h = ox + pos[cx], oy + pos[cy], size[cx], size[cy]
            # An invisible tile keeps the bounds of each part exact.
            g = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>'
            inset = 0
            if ring:
                g += self.band(cx, cy, x, y, w, h, r, 0, 2, ring)
                inset = 1.5
            if fill:
                g += f'<path d="{self.part(cx, cy, x, y, w, h, r, inset)}" {fill}/>'
            if line and not ring:
                g += self.band(cx, cy, x, y, w, h, r, 0, width, line)
            if edge and cy == 2:
                g += self.band(cx, cy, x, y, w, h, r, 0, 1, edge, lower=True)
            self.out.append(f'<g id="{name}{"-" + part if part else ""}">{g}</g>')

    @staticmethod
    def part(cx, cy, x, y, w, h, r, i):
        """One part of a rounded box that is i smaller on every outer side."""
        l, t = x + (i if cx == 0 else 0), y + (i if cy == 0 else 0)
        rt, b = x + w - (i if cx == 2 else 0), y + h - (i if cy == 2 else 0)
        q = max(r - i, 0)
        if cx == 1 or cy == 1 or not q:
            return f"M{l} {t}H{rt}V{b}H{l}Z"
        a = f"A{q} {q} 0 0 1"
        return {(0, 0): f"M{l} {t+q}{a} {l+q} {t}H{rt}V{b}H{l}Z", (2, 0): f"M{l} {t}H{rt-q}{a} {rt} {t+q}V{b}H{l}Z",
                (2, 2): f"M{l} {t}H{rt}V{b-q}{a} {rt-q} {b}H{l}Z", (0, 2): f"M{l} {t}H{rt}V{b}H{l+q}{a} {l} {b-q}Z"}[(cx, cy)]

    @staticmethod
    def band(cx, cy, x, y, w, h, r, a, b, paint, lower=False):
        """The outline of one part, from a to b below the edge."""
        x2, y2 = x + w, y + h
        if cx == 1 and cy == 1:
            return ""
        if cx == 1:
            d = f"M{x} {y+a}H{x2}V{y+b}H{x}Z" if cy == 0 else f"M{x} {y2-b}H{x2}V{y2-a}H{x}Z"
        elif cy == 1:
            d = f"M{x+a} {y}H{x+b}V{y2}H{x+a}Z" if cx == 0 else f"M{x2-b} {y}H{x2-a}V{y2}H{x2-b}Z"
        else:
            p, q = max(r - a, .01), max(r - b, .01)
            d = {(0, 0): f"M{x+a} {y2}V{y+r}A{p} {p} 0 0 1 {x+r} {y+a}H{x2}V{y+b}H{x+r}A{q} {q} 0 0 0 {x+b} {y+r}V{y2}Z",
                 (2, 0): f"M{x} {y+a}H{x2-r}A{p} {p} 0 0 1 {x2-a} {y+r}V{y2}H{x2-b}V{y+r}A{q} {q} 0 0 0 {x2-r} {y+b}H{x}Z",
                 (0, 2): f"M{x+a} {y}V{y2-r}A{p} {p} 0 0 0 {x+r} {y2-a}H{x2}V{y2-b}H{x+r}A{q} {q} 0 0 1 {x+b} {y2-r}V{y}Z",
                 (2, 2): f"M{x2-a} {y}V{y2-r}A{p} {p} 0 0 1 {x2-r} {y2-a}H{x}V{y2-b}H{x2-r}A{q} {q} 0 0 0 {x2-b} {y2-r}V{y}Z"}[(cx, cy)]
            if lower:  # only the part that faces down
                c = .45 * r
                d = {0: f"M{x+r*.3} {y2-c}A{p} {p} 0 0 0 {x+r} {y2}H{x2}V{y2-1}H{x+r}A{q} {q} 0 0 1 {x+r*.3} {y2-c}Z",
                     2: f"M{x2-r*.3} {y2-c}A{p} {p} 0 0 1 {x2-r} {y2}H{x}V{y2-1}H{x2-r}A{q} {q} 0 0 0 {x2-r*.3} {y2-c}Z"}[cx]
        return f'<path d="{d}" {paint}/>'

    def art(self, name, w, h, body):
        x, y = self.place(w, h)
        self.out.append(f'<g id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>'
                        f'<g transform="translate({x} {y})">{body}</g></g>')

    def svg(self):
        h = self.y + self.row
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {h}" width="960" height="{h}">{"".join(self.out)}</svg>'


def fill(c, o=1):
    return f'fill="{c}"' + (f' fill-opacity="{o}"' if o != 1 else "")


def stroke(c, w=1.5, o=1):
    return f'fill="none" stroke="{c}" stroke-width="{w}" stroke-opacity="{o}" stroke-linecap="round" stroke-linejoin="round"'


CHEVRON = {"up": "M2.500 6.250L5 3.750L7.500 6.250", "down": "M2.500 3.750L5 6.250L7.500 3.750",
           "left": "M6.250 2.500L3.750 5L6.250 7.500", "right": "M3.750 2.500L6.250 5L3.750 7.500",
           "plus": "M5 2V8M2 5H8", "minus": "M2 5H8"}


def sheet(t, glass):
    s, dark = Sheet(), t["dark"]
    ink, acc = t["text"], t["accent"]
    shade = "#FFFFFF" if dark else "#000000"        # a tint that is visible on this background
    hair = fill(shade, .12 if dark else .13)
    white = "#FFFFFF"
    btn = "#5A5B60" if dark else white
    bo = (.55 if dark else .72) if glass else (.80 if dark else 1)
    low = fill("#000", .30 if dark else .10)

    def states(name, r, paints, **kw):
        for st, p in paints.items():
            s.box(f"{name}-{st}", r, **{**kw, **p})

    # Push buttons, and the one that Enter presses
    R = 8 if glass else 5
    states("button", R, {"normal": dict(fill=fill(btn, bo), line=hair, edge=low), "focused": dict(fill=fill("#66676C" if dark else "#F7F7F8", bo), line=hair, edge=low),
                         "pressed": dict(fill=fill("#77787E" if dark else "#E3E3E6"), line=hair), "toggled": dict(fill=fill(acc), line=fill("#000", .10)),
                         # The text has the same colour as on other buttons, so in the light it stands on a tint instead of full colour.
                         "default": dict(fill=fill(acc), line=fill("#000", .12), edge=low) if dark else dict(fill=fill(acc, .20), line=fill(acc, .60), edge=low)})
    for n in ("button", "flat-button"):         # or Kvantum draws a little triangle in the corner
        s.art(f"{n}-default-indicator", 8, 8, "")
    # Toolbar buttons are only symbols until the pointer is on them
    states("tbutton", 7, {"normal": {}, "focused": dict(fill=fill(shade, .08)), "pressed": dict(fill=fill(shade, .16)), "toggled": dict(fill=fill(shade, .12))})
    # Fields
    fo = (.30 if dark else .65) if glass else 1
    field = "#1A1B1D" if dark else white
    for n in ("lineedit", "tlineedit"):
        states(n, R, {"normal": dict(fill=fill(field, fo), line=fill(shade, .15)), "focused": dict(fill=fill(field, max(fo, .8)), ring=fill(acc, .65))})
    states("common", 8, {"normal": dict(line=fill(shade, .10)), "focused": dict(line=fill(shade, .10))})
    states("group", 10, {"normal": dict(fill=fill(shade, .045 if dark else .030), line=fill(shade, .05))})
    states("dock", 6, {"normal": {}, "focused": {}})
    # Lists: the accent colour where the keyboard works, grey everywhere else
    states("itemview", 6, {"normal": {}, "focused": dict(fill=fill(shade, .06)), "pressed": dict(fill=fill(acc)), "toggled": dict(fill=fill(shade, .13 if dark else .11)),
                           "toggled-inactive": dict(fill=fill(shade, .13)), "pressed-inactive": dict(fill=fill(shade, .13))})
    states("header", 2, {"normal": {}, "focused": dict(fill=fill(shade, .05)), "pressed": dict(fill=fill(shade, .10)), "toggled": {}})
    s.art("header-separator", 1, 14, f'<rect y="2" width="1" height="10" {fill(shade, .14)}/>')
    # Tabs: one raised tab in a quiet row
    states("tab", 7, {"normal": {}, "focused": dict(fill=fill(shade, .06)), "toggled": dict(fill=fill("#626369" if dark else white, .9), line=fill(shade, .10), edge=low)})
    states("floating-tab", 7, {"normal": {}, "focused": dict(fill=fill(shade, .06)), "toggled": dict(fill=fill("#626369" if dark else white, .9), line=fill(shade, .10), edge=low)})
    states("tabframe", 8, {"normal": dict(line=fill(shade, .08))})
    states("tabBarFrame", 8, {"normal": dict(fill=fill(shade, .06))})
    # Menus
    mo = (.62 if dark else .70) if glass else 1
    menu = "#2B2C2F" if dark else "#F9F9FA"
    s.box("menu-normal", MENU[glass][1], fill=fill(menu, mo), line=fill(shade, .14))
    s.box("tooltip-normal", 5, fill=fill("#37383C" if dark else "#F4F4F5"), line=fill(shade, .14))
    states("menuitem", 5, {"normal": {}, "focused": dict(fill=fill(acc)), "pressed": dict(fill=fill(acc)), "toggled": dict(fill=fill(acc))})
    states("menubaritem", 5, {"normal": {}, "focused": dict(fill=fill(shade, .10)), "pressed": dict(fill=fill(shade, .14)), "toggled": dict(fill=fill(shade, .14))})
    s.art("menuitem-separator", 20, 9, f'<rect y="4" width="20" height="1" {fill(shade, .12)}/>')
    s.art("menuitem-tearoff-normal", 20, 4, "")
    # Check boxes and round buttons
    for pre, col in (("", acc), ("menu-", None), ("item-", acc)):
        for st in ("normal", "focused", "pressed"):
            press = .12 if st == "pressed" else 0
            hover = .22 if st == "focused" else .17
            tick = stroke(white, 1.9)
            off = (f'<rect x="1" y="1" width="14" height="14" rx="4" {fill("#4A4B50" if dark else white)}/>'
                   f'<rect x="1.500" y="1.500" width="13" height="13" rx="3.500" {stroke(shade, 1, hover + .04)}/>')
            offr = (f'<circle cx="8" cy="8" r="7" {fill("#4A4B50" if dark else white)}/><circle cx="8" cy="8" r="6.500" {stroke(shade, 1, hover + .04)}/>')
            on = f'<rect x="1" y="1" width="14" height="14" rx="4" {fill(acc)}/>'
            onr = f'<circle cx="8" cy="8" r="7" {fill(acc)}/><circle cx="8" cy="8" r="2.700" {fill(white)}/>'
            check = f'<path d="M4.600 8.300L7 10.700L11.400 5.500" {tick}/>'
            if pre == "menu-":  # a plain tick
                c = white if st != "normal" else ink
                off = offr = ""
                on, onr, tick = "", f'<circle cx="8" cy="8" r="2.800" {fill(c)}/>', stroke(c, 1.7)
                check = f'<path d="M4 8.300L7 11.200L12 5" {tick}/>'
            dim = f'<rect x="1" y="1" width="14" height="14" rx="4" {fill("#000", press)}/>' if press and pre != "menu-" else ""
            for kind, a, b, c3 in (("checkbox", off, on + check, on + f'<path d="M4.700 8H11.300" {tick}/>'), ("radio", offr, onr, onr)):
                s.art(f"{pre}{kind}-{st}", 16, 16, a + dim)
                s.art(f"{pre}{kind}-checked-{st}", 16, 16, b + dim)
                if kind == "checkbox":
                    s.art(f"{pre}{kind}-tristate-{st}", 16, 16, c3 + dim)
    # Sliders, progress and scroll bars
    track = fill(shade, .16 if dark else .12)
    s.box("slider-normal", 2, fill=track)
    s.box("slider-toggled", 2, fill=fill(acc))
    s.box("progress-normal", 3, fill=track)
    s.box("progress-pattern-normal", 3, fill=fill(acc))
    s.box("progress-pattern-disabled", 3, fill=fill(shade, .25))
    for st in ("normal", "focused", "pressed", "disabled"):
        knob = {"disabled": "#8A8B90" if dark else "#F4F4F5", "normal": "#D6D7DA" if dark else white, "focused": "#E4E5E8" if dark else "#FAFAFB", "pressed": "#F0F0F2" if dark else "#EDEDEF"}[st]
        k = f'<circle cx="10" cy="11" r="8" {fill("#000", .10)}/><circle cx="10" cy="10.400" r="8.300" {fill("#000", .10)}/><circle cx="10" cy="10" r="8" {fill(knob)}/><circle cx="10" cy="10" r="7.700" {stroke("#000", .6, .16)}/>'
        for n in ("slidercursor", "slidercursor-tickless"):
            s.art(f"{n}-{st}", 20, 20, k)
    s.art("slider-tick-normal", 1, 5, f'<rect width="1" height="5" {fill(shade, .25)}/>')
    for n, o in (("normal", .30), ("focused", .48), ("pressed", .58)):
        s.box(f"scrollbarslider-{n}", 4, fill=fill(shade, o), f=4)
        s.box(f"ss-{n}", 3, fill=fill(shade, o), f=3)
    s.box("scrollbargroove-normal", 4)
    s.art("dial", 40, 40, f'<circle cx="20" cy="20" r="17" {fill(btn)}/><circle cx="20" cy="20" r="16.500" {stroke(shade, 1, .18)}/>')
    s.art("dial-handle", 40, 40, f'<circle cx="20" cy="8" r="2.500" {fill(acc)}/>')
    s.art("dial-notches", 40, 40, "")
    s.art("dial-focus", 40, 40, "")
    # Arrows, as thin chevrons. The b- and flat- ones sit on buttons, the s- ones in number fields.
    for pre in ("", "b-", "flat-", "flat-b-", "s-", "flat-s-", "flat-flat-s-", "menu-", "item-"):
        for d, path in CHEVRON.items():
            for st in ("normal", "focused", "pressed", "toggled", "disabled"):
                o = .30 if st == "disabled" else .62 if st == "normal" else .9
                c = white if (pre in ("menu-", "item-") and st in ("focused", "pressed", "toggled")) or (pre == "b-" and st == "toggled") else ink
                s.art(f"{pre}arrow-{d}-{st}", 10, 10, f'<path d="{path}" {stroke(c, 1.5, o)}/>')
    # Pop-up buttons show that there is more above and below
    for st in ("normal", "focused", "pressed", "toggled", "disabled"):
        s.art(f"popup-arrow-down-{st}", 12, 12, f'<path d="M3.500 4.600L6 2.100L8.500 4.600M3.500 7.400L6 9.900L8.500 7.400" {stroke(ink, 1.4, .3 if st == "disabled" else .7)}/>')
    # Small parts
    for st in ("normal", "focused", "pressed", "toggled", "disabled"):
        bg = {"focused": .12, "pressed": .22}.get(st, 0)
        s.art(f"tab-close-{st}", 16, 16, f'<rect x="1" y="1" width="14" height="14" rx="4" {fill(shade, bg)}/><path d="M5.500 5.500l5 5M10.500 5.500l-5 5" {stroke(ink, 1.3, .3 if st == "disabled" else .65)}/>')
        for n, p in (("close", "M5.500 5.500l5 5M10.500 5.500l-5 5"), ("maximize", "M5 5h6v6H5z"), ("restore", "M5 7h4v4H5zM7 5h4v4"), ("minimize", "M5 8h6"), ("shade", "M5 9l3-3 3 3"), ("menu", "M5 6h6M5 10h6")):
            s.art(f"mdi-{n}-{st}", 16, 16, f'<rect x="1" y="1" width="14" height="14" rx="4" {fill(shade, bg)}/><path d="{p}" {stroke(ink, 1.3, .65)}/>')
        s.art(f"splitter-grip-{st}", 2, 16, "")
        s.art(f"grip-{st}", 2, 2, "")
    s.art("resize-grip-normal", 12, 12, "")
    s.art("toolbar-handle", 4, 12, "")
    s.art("toolbar-separator", 9, 16, f'<rect x="4" y="1" width="1" height="14" {fill(shade, .12)}/>')
    for st in ("normal", "focused", "pressed"):
        s.art(f"splitter-{st}", 1, 20, f'<rect width="1" height="20" {fill(shade, .10)}/>')
    s.art("titlebar-normal", 20, 20, "")
    s.art("tab-tear", 2, 10, "")
    for n in ("focus", "tfocus"):
        s.box(n, 6)
    for n in ("btn-close", "btn-restore"):
        s.art(n, 16, 16, f'<path d="M5 5l6 6M11 5l-6 6" {stroke(ink, 1.4, .7)}/>')
    if glass:
        s.box("window-normal", 1, fill=fill(t["window"], .78 if dark else .80))
        s.box("dialog-normal", 1, fill=fill(t["window"], .84 if dark else .86))
    popup(s, "menu", MENU[glass][0], MENU[glass][1], 16, fill(menu, mo), fill(shade, .14), .34 if dark else .20)
    popup(s, "tooltip", 6, 5, 8, fill("#37383C" if dark else "#F4F4F5"), fill(shade, .14), .30 if dark else .16)
    return s.svg()


def popup(s, name, r, frame, depth, paint, line, alpha):
    """A floating panel with its shadow in one set of tiles, for menus and tooltips."""
    n, mid = frame + depth, 12
    size, far = 2 * n + mid, n + mid
    ox, oy = s.place(size, size)
    cut = r - math.sqrt(max(r * r - (r - frame) ** 2, 0)) if r > frame else 0     # where the curve leaves the corner tile
    fade = [(i / 10, alpha * (math.exp(-3.4 * (i / 10) ** 2) - math.exp(-3.4)) / (1 - math.exp(-3.4))) for i in range(11)]
    linear = "".join(f'<stop offset="{i:.2f}" stop-color="#000" stop-opacity="{a:.4f}"/>' for i, a in fade)
    R = depth + r
    radial = f'<stop offset="{(r - 1) / R:.3f}" stop-color="#000" stop-opacity="{alpha}"/>' + "".join(f'<stop offset="{(r + depth * i) / R:.3f}" stop-color="#000" stop-opacity="{a:.4f}"/>' for i, a in fade)
    for part, fx, fy in (("topleft", 1, 1), ("topright", -1, 1), ("bottomleft", 1, -1), ("bottomright", -1, -1)):
        # Drawn for the top left and mirrored; the shadow is cut out below the panel
        x0, y0 = ox + (0 if fx > 0 else size), oy + (0 if fy > 0 else size)
        p = lambda x, y: f"{x0 + fx * x:.3f} {y0 + fy * y:.3f}"
        turn = 1 if fx * fy > 0 else 0
        arc = lambda q, a, sw: f"A{q} {q} 0 0 {sw} {a}"
        top, edge = n if r > frame else depth + r, depth + cut
        body = f"M{p(edge, top)}{arc(r, p(top, edge), turn)}" + (f"L{p(n, edge)}" if r <= frame else "") + f"L{p(n, n)}" + (f"L{p(edge, n)}" if r <= frame else "") + "Z"
        rest = f"M{p(0, 0)}L{p(n, 0)}L{p(n, edge)}L{p(top, edge)}{arc(r, p(edge, top), 1 - turn)}L{p(edge, n)}L{p(0, n)}Z"
        hair = f"M{p(edge, top)}{arc(r, p(top, edge), turn)}L{p(top, edge + 1)}{arc(r - 1, p(edge + 1, top), 1 - turn)}Z"
        g = f"sh-{name}-{part}"
        s.out.append(f'<defs><radialGradient id="{g}" gradientUnits="userSpaceOnUse" cx="{x0 + fx * R}" cy="{y0 + fy * R}" r="{R}">{radial}</radialGradient></defs>'
                     f'<g id="{name}-shadow-{part}"><rect x="{min(x0, x0 + fx * n)}" y="{min(y0, y0 + fy * n)}" width="{n}" height="{n}" fill="#000" fill-opacity="0"/>'
                     f'<path d="{rest}" fill="url(#{g})"/><path d="{body}" {paint}/><path d="{hair}" {line}/></g>')
    for part, x, y, w, h, a, b, inner, hair in (
            ("top", n, 0, mid, n, (0, depth), (0, 0), (n, depth, mid, frame), (n, depth, mid, 1)), ("bottom", n, far, mid, n, (0, size - depth), (0, size), (n, far, mid, frame), (n, size - depth - 1, mid, 1)),
            ("left", 0, n, n, mid, (depth, 0), (0, 0), (depth, n, frame, mid), (depth, n, 1, mid)), ("right", far, n, n, mid, (size - depth, 0), (size, 0), (far, n, frame, mid), (size - depth - 1, n, 1, mid))):
        g = f"sh-{name}-{part}"
        box = lambda q, f: f'<rect x="{ox + q[0]}" y="{oy + q[1]}" width="{q[2]}" height="{q[3]}" {f}/>'
        out = {"top": (n, 0, mid, depth), "bottom": (n, size - depth, mid, depth), "left": (0, n, depth, mid), "right": (size - depth, n, depth, mid)}[part]
        s.out.append(f'<defs><linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{ox + a[0]}" y1="{oy + a[1]}" x2="{ox + b[0]}" y2="{oy + b[1]}">{linear}</linearGradient></defs>'
                     f'<g id="{name}-shadow-{part}">{box(out, f"""fill="url(#{g})" """)}{box(inner, paint)}{box(hair, line)}</g>')
        s.art(f"{name}-shadow-hint-{part}", depth, depth, f'<rect width="{depth}" height="{depth}" {fill("#F00")}/>')


def config(t, glass):
    dark, ink = t["dark"], t["text"]
    yes = "true" if glass else "false"
    sel = t["accent_text"]
    r = 8 if glass else 5

    def frame(n):
        return "".join(f"frame.{s}={n}\n" for s in ("top", "bottom", "left", "right"))

    def margin(v, h):
        return f"text.margin.top={v}\ntext.margin.bottom={v}\ntext.margin.left={h}\ntext.margin.right={h}\n"
    return f"""[%General]
author=AR
comment=The controls of AR OS
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
left_tabs=false
attach_active_tab=false
embedded_tabs=true
mirror_doc_tabs=false
center_normal_tabs=true
center_doc_tabs=false
group_toolbar_buttons=false
spread_progressbar=true
progressbar_thickness=6
composite=true
menu_shadow_depth=16
menu_blur_radius={MENU[glass][0]}
tooltip_shadow_depth=8
tooltip_blur_radius=6
shadowless_popup=false
translucent_windows={yes}
blurring={yes}
popup_blurring={yes}
blur_only_active_window=false
opaque=haruna,mpv,vlc,kdenlive,obs,krita,virtualbox,calamares,konsole
menubar_mouse_tracking=true
spread_menuitems=false
splitter_width=1
scroll_width=10
scroll_min_extent=36
scroll_arrows=false
transient_scrollbar=true
transient_groove=false
scrollbar_in_view=true
scrollable_menu=false
combo_as_lineedit=true
combo_menu=true
combo_focus_rect=false
hide_combo_checkboxes=false
square_combo_button=false
inline_spin_indicators=true
vertical_spin_indicators=true
spin_button_width=18
slider_width=4
slider_handle_width=20
slider_handle_length=20
tickless_slider_handle_size=20
check_size=16
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=16
toolbar_interior_spacing=3
toolbar_item_spacing=2
toolbar_separator_thickness=9
toolbutton_style=0
slim_toolbars=false
merge_menubar_with_toolbar=true
groupbox_top_label=true
remove_extra_frames=true
layout_spacing=8
layout_margin=12
submenu_overlap=2
submenu_delay=150
tooltip_delay=600
animate_states=true
no_window_pattern=true
respect_DE=true
click_behavior=0
tree_branch_line=false
no_inactiveness=false
fill_rubberband=true
bold_active_tab=false
menu_separator_height=9
dialog_button_layout=3
drag_from_buttons=false
reduce_menu_opacity=0
reduce_window_opacity=0
dark_titlebar={"true" if dark else "false"}

[GeneralColors]
window.color={t["window"]}
inactive.window.color={t["window"]}
base.color={t["view"]}
inactive.base.color={t["view"]}
alt.base.color={t["view_alt"]}
inactive.alt.base.color={t["view_alt"]}
button.color={t["button"]}
light.color={"#4A4B50" if dark else "#FFFFFF"}
mid.light.color={"#3A3B3F" if dark else "#F0F0F1"}
dark.color={"#101112" if dark else "#B9BABD"}
mid.color={"#2C2D30" if dark else "#D5D6D8"}
highlight.color={t["accent"]}
inactive.highlight.color={"#46474C" if dark else "#DCDCDF"}
tooltip.base.color={"#37383C" if dark else "#F4F4F5"}
text.color={ink}
inactive.text.color={ink}
window.text.color={ink}
inactive.window.text.color={t["text_dim"]}
button.text.color={ink}
disabled.text.color={"#7C7E84" if dark else "#9A9CA1"}
tooltip.text.color={ink}
highlight.text.color={sel}
inactive.highlight.text.color={ink}
link.color={t["link"]}
link.visited.color={t["visited"]}
progress.indicator.text.color={ink}

[Hacks]
transparent_ktitle_label=true
transparent_dolphin_view={yes}
blur_translucent={yes}
transparent_menutitle=true
respect_darkness=true
force_size_grip=false
iconless_pushbutton=true
iconless_menu=false
disabled_icon_opacity=45
normal_default_pushbutton=false
single_top_toolbar=true
tint_on_mouseover=0
middle_click_scroll=false
no_selection_tint=true
centered_forms=false
kinetic_scrolling=false

[PanelButtonCommand]
frame=true
frame.element=button
{frame(r)}interior=true
interior.element=button
indicator.size=10
indicator.element=arrow
text.normal.color={ink}
text.focus.color={ink}
text.press.color={ink}
text.toggle.color={sel}
text.shadow=0
text.margin=1
text.iconspacing=6
{margin(1, 9 if not glass else 7)}min_width=+0.2font
min_height=+0.2font

[PanelButtonTool]
inherits=PanelButtonCommand
frame.element=tbutton
interior.element=tbutton
{frame(5)}text.toggle.color={ink}
{margin(0, 1)}min_width=0
min_height=0

[ToolbarButton]
inherits=PanelButtonTool
{margin(1, 2)}
[Dock]
inherits=PanelButtonCommand
frame=false
interior=false

[DockTitle]
inherits=PanelButtonCommand
frame=false
interior=false
text.normal.color={t["text_dim"]}
text.bold=true

[IndicatorSpinBox]
inherits=PanelButtonCommand
frame=true
frame.element=lineedit
interior.element=lineedit
indicator.element=arrow
indicator.size=9
{frame(r - 1)}{margin(1, 3)}min_width=0
min_height=0

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior.element=radio
{margin(1, 2)}text.toggle.color={ink}
min_width=0
min_height=0

[CheckBox]
inherits=RadioButton
interior.element=checkbox

[GenericFrame]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=common
interior.element=common
{frame(3)}
[LineEdit]
inherits=PanelButtonCommand
frame.element=lineedit
interior.element=lineedit
{frame(r - 1)}{margin(1, 4)}min_width=0
min_height=0

[ToolbarLineEdit]
inherits=LineEdit
frame.element=tlineedit
interior.element=tlineedit

[DropDownButton]
inherits=PanelButtonCommand
indicator.element=arrow-down

[IndicatorArrow]
indicator.element=arrow
indicator.size=10

[ToolboxTab]
inherits=PanelButtonCommand

[Tab]
inherits=PanelButtonCommand
frame.element=tab
interior.element=tab
indicator.element=tab
{frame(6)}{margin(0, 8)}text.toggle.color={ink}
min_width=+0.3font
min_height=+0.1font

[TabFrame]
inherits=PanelButtonCommand
frame.element=tabframe
interior=false
{frame(6)}
[TabBarFrame]
inherits=GenericFrame
frame=false
interior=false

[TreeExpander]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=arrow
indicator.size=10

[HeaderSection]
inherits=PanelButtonCommand
frame.element=header
interior.element=header
{frame(1)}{margin(3, 6)}text.normal.color={t["text_dim"]}
text.toggle.color={ink}
min_height=0

[SizeGrip]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=resize-grip
indicator.size=12

[Toolbar]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=toolbar
indicator.size=4
{margin(0, 0)}{frame(4)}min_height=0

[Slider]
inherits=PanelButtonCommand
frame.element=slider
interior.element=slider
{frame(2)}
[SliderCursor]
inherits=PanelButtonCommand
frame=false
interior.element=slidercursor

[Progressbar]
inherits=PanelButtonCommand
frame.element=progress
interior.element=progress
{frame(3)}{margin(0, 0)}text.normal.color={ink}
text.press.color={ink}
text.toggle.color={ink}
min_height=0

[ProgressbarContents]
inherits=PanelButtonCommand
frame=true
frame.element=progress-pattern
interior.element=progress-pattern
{frame(3)}
[ItemView]
inherits=PanelButtonCommand
frame.element=itemview
interior.element=itemview
{frame(6)}{margin(0, 0)}text.focus.color={ink}
text.press.color={sel}
text.toggle.color={ink}
text.toggle.inactive.color={ink}
text.press.inactive.color={ink}
min_width=0
min_height=0

[Splitter]
inherits=PanelButtonCommand
frame=false
interior.element=splitter
indicator.element=splitter-grip
indicator.size=0

[Scrollbar]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.size=8

[ScrollbarSlider]
inherits=PanelButtonCommand
frame.element=scrollbarslider
interior.element=scrollbarslider
{frame(4)}indicator.element=grip
indicator.size=0

[ScrollbarTransientSlider]
frame=true
frame.element=ss
interior.element=ss
interior=true
{frame(3)}
[ScrollbarGroove]
inherits=PanelButtonCommand
frame=false
interior=false

[MenuItem]
inherits=PanelButtonCommand
frame=true
frame.element=menuitem
interior.element=menuitem
indicator.element=menuitem
{frame(4)}{margin(0, 6)}text.focus.color={sel}
text.press.color={sel}
text.toggle.color={sel}
min_height=0

[MenuBarItem]
inherits=PanelButtonCommand
frame.element=menubaritem
interior.element=menubaritem
{frame(4)}{margin(0, 5)}text.press.color={ink}
text.toggle.color={ink}
min_height=0

[MenuBar]
inherits=PanelButtonCommand
frame=false
interior=false

[TitleBar]
inherits=PanelButtonCommand
frame=false
interior.element=titlebar
indicator.element=mdi
indicator.size=16
text.bold=true

[ComboBox]
inherits=PanelButtonCommand
indicator.element=popup-arrow
indicator.size=12
text.toggle.color={ink}

[ToolbarComboBox]
inherits=ComboBox

[Menu]
inherits=PanelButtonCommand
frame.element=menu
interior.element=menu
{frame(MENU[glass][1])}{margin(0, 0)}
[GroupBox]
inherits=GenericFrame
frame=true
interior=true
frame.element=group
interior.element=group
{frame(10)}{margin(2, 2)}text.bold=true

[ToolTip]
inherits=GenericFrame
frame.element=tooltip
interior.element=tooltip
interior=true
{frame(5)}
[StatusBar]
inherits=GenericFrame
frame=false
interior=false

[Window]
interior={yes}
interior.element=window
frame=false

[Dialog]
inherits=Window
interior.element=dialog
"""


if __name__ == "__main__":
    share = Path(sys.argv[1]) / "Kvantum"
    for tone in (LIGHT, DARK):
        for is_glass in (False, True):
            name = "AROS" + ("Glass" if is_glass else "") + ("Dark" if tone["dark"] else "")
            d = share / name
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{name}.svg").write_text(sheet(tone, is_glass))
            (d / f"{name}.kvconfig").write_text(config(tone, is_glass))
