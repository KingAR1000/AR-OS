#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate the Plasma shell theme, window frames and colour schemes from the tokens."""
import base64
import json
import math
import shutil
import sys
from pathlib import Path

from tokens import DARK, LIGHT, RADIUS_DOCK, RADIUS_POPUP, RADIUS_WINDOW, css

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'
# Plasma replaces this stylesheet with the colours of the active scheme.
STYLE = ('<style id="current-color-scheme" type="text/css">.ColorScheme-Text{color:#1c1d20;}'
         '.ColorScheme-Background{color:#f3f3f4;}.ColorScheme-Highlight{color:#0b69e3;}</style>')
PARTS = {"topleft": (0, 0), "top": (1, 0), "topright": (2, 0), "left": (0, 1), "center": (1, 1),
         "right": (2, 1), "bottomleft": (0, 2), "bottom": (1, 2), "bottomright": (2, 2)}

GLASS = .80                                      # how solid the title bar is with the glass look


def slices(prefix, r, mid, paint, k=None, border=None, ox=0, oy=0, extra=None):
    """Nine tiles of a rounded rectangle. k is the tile size when larger than the radius."""
    k = k or r
    out = []
    pos = (0, k, k + mid)
    size = (k, mid, k)
    for name, (cx, cy) in PARTS.items():
        x, y, w, h = ox + pos[cx], oy + pos[cy], size[cx], size[cy]
        x2, y2 = x + w, y + h
        if cx != 1 and cy != 1:
            # Corner: walk the tile, replacing its outer vertex with an arc.
            path = {
                (0, 0): f"M{x} {y+r}A{r} {r} 0 0 1 {x+r} {y}H{x2}V{y2}H{x}Z",
                (2, 0): f"M{x} {y}H{x2-r}A{r} {r} 0 0 1 {x2} {y+r}V{y2}H{x}Z",
                (0, 2): f"M{x} {y}H{x2}V{y2}H{x+r}A{r} {r} 0 0 1 {x} {y2-r}Z",
                (2, 2): f"M{x} {y}H{x2}V{y2-r}A{r} {r} 0 0 1 {x2-r} {y2}H{x}Z"}[(cx, cy)]
            q = r - 1
            ring = {
                (0, 0): f"M{x} {y2}V{y+r}A{r} {r} 0 0 1 {x+r} {y}H{x2}V{y+1}H{x+r}A{q} {q} 0 0 0 {x+1} {y+r}V{y2}Z",
                (2, 0): f"M{x} {y}H{x2-r}A{r} {r} 0 0 1 {x2} {y+r}V{y2}H{x2-1}V{y+r}A{q} {q} 0 0 0 {x2-r} {y+1}H{x}Z",
                (0, 2): f"M{x} {y}V{y2-r}A{r} {r} 0 0 0 {x+r} {y2}H{x2}V{y2-1}H{x+r}A{q} {q} 0 0 1 {x+1} {y2-r}V{y}Z",
                (2, 2): f"M{x2} {y}V{y2-r}A{r} {r} 0 0 1 {x2-r} {y2}H{x}V{y2-1}H{x2-r}A{q} {q} 0 0 0 {x2-1} {y2-r}V{y}Z"}[(cx, cy)]
        else:
            path = f"M{x} {y}H{x2}V{y2}H{x}Z"
            ring = {(1, 0): f"M{x} {y}H{x2}V{y+1}H{x}Z", (1, 2): f"M{x} {y2-1}H{x2}V{y2}H{x}Z",
                    (0, 1): f"M{x} {y}H{x+1}V{y2}H{x}Z", (2, 1): f"M{x2-1} {y}H{x2}V{y2}H{x2-1}Z"}.get((cx, cy))
        g = f'<path d="{path}" {paint}/>'
        if border and ring:
            g += f'<path d="{ring}" {border}/>'
        if extra and name in extra:
            g += extra[name](x, y, w, h)
        out.append(f'<g id="{prefix}{name}">{g}</g>')
    return "".join(out)


def falloff(alpha, start=0.0, n=12, hollow=True):
    """Gradient stops shaped like the edge of a blurred box: steepest right at the edge, then a long soft tail."""
    stops = []
    if start and hollow:
        stops += [(0, 0), (max(0, start - .012), 0)]
    for i in range(n):
        t = i / (n - 1)
        stops.append((start + (1 - start) * t, alpha * (math.erfc(1.7 * t) - math.erfc(1.7) * t)))
    return "".join(f'<stop offset="{o:.4f}" stop-color="#000000" stop-opacity="{a:.4f}"/>' for o, a in stops)


def shadow(r, s, alpha, mid=20, ox=200, oy=0):
    """Shadow tiles for a popup, hollow inside so translucent popups stay clean."""
    k = r + s
    start = r / k
    d, out = [], []
    far = k + mid
    for name, gx, gy in (("topleft", k, k), ("topright", far, k), ("bottomleft", k, far), ("bottomright", far, far)):
        d.append(f'<radialGradient id="sh{name}" gradientUnits="userSpaceOnUse" cx="{ox+gx}" cy="{oy+gy}" r="{k}">{falloff(alpha, start)}</radialGradient>')
        x, y = (0 if "left" in name else far), (0 if "top" in name else far)
        out.append(f'<rect id="shadow-{name}" x="{ox+x}" y="{oy+y}" width="{k}" height="{k}" fill="url(#sh{name})"/>')
    for name, x, y, w, h, a, b in (("top", k, 0, mid, s, (0, s), (0, 0)), ("bottom", k, far + r, mid, s, (0, far + r), (0, far + k)),
                                   ("left", 0, k, s, mid, (s, 0), (0, 0)), ("right", far + r, k, s, mid, (far + r, 0), (far + k, 0))):
        d.append(f'<linearGradient id="sh{name}" gradientUnits="userSpaceOnUse" x1="{ox+a[0]}" y1="{oy+a[1]}" x2="{ox+b[0]}" y2="{oy+b[1]}">{falloff(alpha)}</linearGradient>')
        out.append(f'<rect id="shadow-{name}" x="{ox+x}" y="{oy+y}" width="{w}" height="{h}" fill="url(#sh{name})"/>')
    out.append(f'<rect id="shadow-center" x="{ox+k}" y="{oy+k}" width="{mid}" height="{mid}" fill="#000" opacity="0"/>')
    for i, side in enumerate(("top", "bottom", "left", "right")):
        w, h = (4, s) if side in ("top", "bottom") else (s, 4)
        out.append(f'<rect id="shadow-hint-{side}-margin" x="{ox+300+20*i}" y="{oy}" width="{w}" height="{h}" fill="#f0f"/>')
    return f"<defs>{''.join(d)}</defs>", "".join(out)


def hints(m, prefix="", y=300):
    out = []
    for i, side in enumerate(("top", "bottom", "left", "right")):
        v = m[i] if isinstance(m, tuple) else m
        w, h = (4, v) if side in ("top", "bottom") else (v, 4)
        out.append(f'<rect id="{prefix}hint-{side}-margin" x="{40*i}" y="{y}" width="{w}" height="{h}" fill="#f0f"/>')
    return "".join(out)


BG = 'class="ColorScheme-Background" fill="currentColor"'
FG = 'class="ColorScheme-Text" fill="currentColor"'
HL = 'class="ColorScheme-Highlight" fill="currentColor"'


def rim(tall):
    """The edge of a piece of glass: light catches the top, fades along the sides and comes back a little below."""
    stops = "".join(f'<stop offset="{at}" stop-color="#fff" stop-opacity="{see}"/>' for at, see in ((0, .62), (.34, .20), (.66, .16), (1, .36)))
    return f'<defs><linearGradient id="rim" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{tall}">{stops}</linearGradient></defs>'


def surface(r, opacity, margin, thick=None, sh=(26, .34), glass=False):
    d, sh_tiles = shadow(r, *sh)
    body = (d + (rim(2 * r + 20) if glass else "") + STYLE
            + slices("", r, 20, f'{BG} opacity="{opacity}"', border='fill="url(#rim)"' if glass else f'{FG} opacity=".13"')
            + slices("mask-", r, 20, 'fill="#000"', ox=0, oy=120) + sh_tiles + hints(margin))
    if thick:
        body += hints(thick, "thick-", 360) + '<rect id="thick-center" x="200" y="360" width="8" height="8" fill="#000" opacity="0"/>'
    return SVG.format(w=640, h=440, body=body)


def clock():
    """The face of the clock widget: white or dark, twelve numbers, and an orange second hand."""
    numbers, ticks = "", ""
    for i in range(60):
        a = math.radians(i * 6)
        x, y, hour = math.sin(a), -math.cos(a), i % 5 == 0
        ticks += f'<path d="M{100 + 91 * x:.2f} {100 + 91 * y:.2f}L{100 + 86 * x:.2f} {100 + 86 * y:.2f}" stroke="currentColor" stroke-width="{1.8 if hour else 1}" opacity="{.75 if hour else .3}" stroke-linecap="round"/>'
        if hour:
            numbers += f'<text x="{100 + 72 * x:.2f}" y="{100 + 72 * y + 6.3:.2f}" font-family="Inter" font-weight="600" font-size="17.500" text-anchor="middle" fill="currentColor">{i // 5 or 12}</text>'
    face = (f'<g id="ClockFace"><circle cx="100" cy="100" r="99" {BG}/><circle cx="100" cy="100" r="98.500" fill="none" stroke="#000" stroke-opacity=".10"/>'
            f'<g class="ColorScheme-Text">{ticks}{numbers}</g></g>')
    # A hand hangs down from the middle of its upper end, which is the point it turns around.
    hand = lambda n, x, w, h, paint: f'<rect id="{n}" x="{x}" y="0" width="{w}" height="{h}" rx="{w / 2}" {paint}/>'           # noqa: E731
    return SVG.format(w=300, h=200, body=STYLE + face + hand("HourHand", 210, 7, 50, FG) + hand("MinuteHand", 225, 5, 78, FG) + hand("SecondHand", 240, 2, 84, 'fill="#FF8A00"')
                      + f'<circle id="HandCenterScrew" cx="260" cy="10" r="4.500" fill="#FF8A00"/>')


def pills():
    """What lies behind an open item of the menu bar, and behind the chosen tab: a soft pill instead of a line."""
    gap, r, mid, body = 3, 6, 20, STYLE                           # room above and below the pill
    k = gap + r
    a, b, c, d = gap, k, k + mid, k + mid + r                     # the pill from a to d, its straight part from b to c
    at = {"topleft": f"M{a} {b}A{r} {r} 0 0 1 {b} {a}V{b}Z", "top": f"M{b} {a}H{c}V{b}H{b}Z", "topright": f"M{c} {a}A{r} {r} 0 0 1 {d} {b}H{c}Z",
          "left": f"M{a} {b}H{b}V{c}H{a}Z", "center": f"M{b} {b}H{c}V{c}H{b}Z", "right": f"M{c} {b}H{d}V{c}H{c}Z",
          "bottomleft": f"M{a} {c}H{b}V{d}A{r} {r} 0 0 1 {a} {c}Z", "bottom": f"M{b} {c}H{c}V{d}H{b}Z", "bottomright": f"M{c} {c}H{d}A{r} {r} 0 0 1 {c} {d}Z"}
    pos, size = (0, k, k + mid), (k, mid, k)
    for i, side in enumerate(("north-", "south-", "west-", "east-", "")):
        for name, (cx, cy) in PARTS.items():
            body += (f'<g id="{side}active-tab-{name}" transform="translate({60 * i} 0)"><rect x="{pos[cx]}" y="{pos[cy]}" width="{size[cx]}" height="{size[cy]}" fill="#000" fill-opacity="0"/>'
                     f'<path d="{at[name]}" {FG} fill-opacity="{.13 if side in ("north-", "") else 0}"/></g>')        # the dock needs none
    return SVG.format(w=300, h=40, body=body)


def items():
    """Chosen and pointed-at items in the menus of the shell: a soft grey, where KDE draws a blue box with a line around it."""
    body = STYLE
    for i, (state, see) in enumerate((("normal", 0), ("hover", .07), ("selected", .12), ("selected+hover", .16))):
        body += slices(f"{state}-", 8, 20, f'{FG} opacity="{see}"', ox=50 * i)
    return SVG.format(w=200, h=300, body=body + hints(4))


def tasks():
    """Dock indicators: a dot below open apps, stronger for the active one, as on a Mac."""
    k, mid, body = 14, 20, STYLE + '<rect id="hint-stretch-borders" x="380" y="0" width="4" height="4" fill="#f0f"/>'
    clear = 'fill="#000" opacity="0"'

    def mark(w, paint):
        return {"bottom": lambda x, y, tw, th: f'<rect x="{x+(tw-w)/2}" y="{y+th-6}" width="{w}" height="3.500" rx="1.75" {paint}/>'}
    states = {
        "normal": (clear, mark(3.500, f'{FG} opacity=".50"')),
        "minimized": (clear, mark(3.500, f'{FG} opacity=".28"')),
        "focus": (clear, mark(3.500, f'{FG} opacity=".95"')),
        "hover": (f'{FG} opacity=".08"', None),
        "attention": (f'{HL} opacity=".30"', mark(8, HL)),
        "progress": (f'{HL} opacity=".38"', None),
    }
    for i, (st, (paint, extra)) in enumerate(states.items()):
        body += slices(f"{st}-", 12, mid, paint, k=k, ox=60 * i, extra=extra)
    body += hints((4, 5, 4, 4), "normal-", 100)
    arrow = '<path d="M{x} 140h6l-3 3z" ' + FG + ' opacity=".7" id="group-expander-{s}"/>'
    body += "".join(arrow.format(x=20 * i, s=s) for i, s in enumerate(("top", "bottom", "left", "right")))
    return SVG.format(w=400, h=160, body=body)


def plasma_theme(out):
    """The shell theme. Light and dark are twins: a new name is what makes the shell load every picture again."""
    for look in ("", "-glass", "-cool"):
        glass, cool = bool(look), look == "-cool"
        files = {}
        panel_see, popup_see = (.24, .58) if cool else (.50, .82) if glass else (.72, .86)
        for folder, panel, popup in (("", .97, 1), ("translucent/", panel_see, popup_see), ("solid/", 1, 1), ("opaque/", 1, 1)):
            files[f"{folder}widgets/panel-background.svg"] = surface(RADIUS_DOCK, panel, (3, 3, 6, 6), (5, 5, 8, 8), sh=(22, .17), glass=glass)
            files[f"{folder}dialogs/background.svg"] = surface(RADIUS_POPUP, popup, 9, sh=(34, .28), glass=glass)
            files[f"{folder}widgets/tooltip.svg"] = surface(10, min(1, popup + .06), 8, sh=(18, .22))
        files["widgets/background.svg"] = surface(RADIUS_POPUP, .60 if glass else .90, 12, sh=(20, .28))
        files["widgets/translucentbackground.svg"] = surface(RADIUS_POPUP, .40 if glass else .55, 12, sh=(16, .20))
        files["widgets/tasks.svg"] = tasks()
        files["widgets/viewitem.svg"] = items()
        files["widgets/clock.svg"] = clock()
        files["widgets/tabbar.svg"] = pills()
        for twin in ("", "-dark"):
            name = "aros" + look + twin
            d = out / "plasma/desktoptheme" / name
            for path, text in files.items():
                p = d / path
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text)
            (d / "plasmarc").write_text("[Wallpaper]\ndefaultWallpaperTheme=Shoreline\ndefaultFileSuffix=.jpg\ndefaultWidth=1920\ndefaultHeight=1080\n\n"
                                        "[ContrastEffect]\nenabled=false\n\n"
                                        "[AdaptiveTransparency]\nenabled=true\n\n[BlurBehindEffect]\nenabled=true\n")
            (d / "metadata.json").write_text(json.dumps({
                "KPackageStructure": "Plasma/Theme",
                "KPlugin": {"Id": name, "Name": "AR OS" + (" Cool" if cool else "") + (" Glass" if glass else "") + (" Dark" if twin else ""), "Description": "Soft, translucent surfaces that follow your colour scheme",
                            "License": "GPL-3.0-or-later", "Version": "1.2", "Authors": [{"Name": "AR", "Website": "https://kingar1000.xyz"}]},
                "X-Plasma-API": "5.0"}, indent=2))


BUTTONS = {
    "close": ("#FF5F57", "#7A130D", "M7.200 7.200l5.600 5.600M12.800 7.200l-5.600 5.600"),
    "minimize": ("#FEBC2E", "#7A4D00", "M6.300 10h7.400"),
    "maximize": ("#28C840", "#0B5A17", "M10 6.300v7.400M6.300 10h7.400"),
    "restore": ("#28C840", "#0B5A17", "M7 13l6-6M7.500 9.200V13h3.800"),
}


def art_of(name, state):
    col, ink, glyph = BUTTONS[name]
    fill = {"normal": col, "hover": col, "active": ink, "off": "#808080"}[state]
    g = f'<circle cx="10" cy="10" r="6.5" fill="{fill}" fill-opacity="{.42 if state == "off" else 1}"/>'
    if state in ("normal", "hover"):
        g += '<circle cx="10" cy="10" r="6.1" fill="none" stroke="#000" stroke-opacity=".12" stroke-width=".8"/>'
    if state == "hover":
        g += f'<path d="{glyph}" fill="none" stroke="{ink}" stroke-opacity=".8" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    return SVG.format(w=20, h=20, body=g)


def button(col, ink, glyph, dark):
    off = "#4C4D51" if dark else "#CFD0D3"
    out = []
    # The symbols appear when the pointer is on the button.
    for i, (state, fill, ga, ring) in enumerate((("active", col, 0, .12), ("hover", col, .80, .12), ("pressed", ink, 0, 0),
                                                 ("inactive", off, .0, .10), ("deactivated", off, 0, .05))):
        x = 24 * i
        g = f'<rect x="{x}" y="0" width="20" height="20" fill="#000" opacity="0"/><circle cx="{x+10}" cy="10" r="6.500" fill="{fill}"/>'
        if ring:
            g += f'<circle cx="{x+10}" cy="10" r="6.100" fill="none" stroke="#000" stroke-opacity="{ring}" stroke-width=".8"/>'
        if ga:
            g += f'<path d="{glyph}" transform="translate({x} 0)" fill="none" stroke="{ink}" stroke-opacity="{ga}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        out.append(f'<g id="{state}-center">{g}</g>')
    return SVG.format(w=120, h=20, body="".join(out))


def client_buttons(out):
    """The same buttons for programs that draw their own title bar: GTK 3, GTK 4 and Firefox."""
    files = out / "ar-os/gtk-3.0"
    files.mkdir(parents=True, exist_ok=True)


    def uri(name, state):
        svg = art_of(name, state)
        return f'url("data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}")'

    note = "/* AR OS window buttons. Generated by ar-os-theme. SPDX-License-Identifier: GPL-3.0-or-later */\n"
    states = (("", "normal"), (":backdrop", "off"), (":hover", "hover"), (":active", "active"))
    kinds = (("close", "", "close"), ("minimize", "", "minimize"), ("maximize", "", "maximize"), ("maximize", ".maximized ", "restore"))

    def rule(selectors, body):
        return f"{', '.join(selectors)} {{ {body} }}\n"

    g3 = [f"{w} button.titlebutton" for w in ("headerbar", ".titlebar")]
    css3 = note + "@import 'colors.css';\n" + rule(g3, "min-width: 20px; min-height: 20px; padding: 0; margin: 0 -2px; border: none; box-shadow: none; background-color: transparent; "
                           "background-repeat: no-repeat; background-position: center; background-size: 20px 20px;")
    css3 += rule([f"{s} image" for s in g3], "color: transparent; -gtk-icon-source: none;")
    corners = f"border-radius: {RADIUS_WINDOW}px {RADIUS_WINDOW}px 0 0;"
    css3 += rule(["window.csd > .titlebar:not(headerbar)", "window.csd > headerbar.titlebar", "window.csd > decoration"], corners)
    css3 += rule([f"window.{s} > {x}" for s in ("maximized", "fullscreen", "tiled") for x in (".titlebar", "decoration")], "border-radius: 0;")
    css4 = note + "@import 'colors.css';\n"
    css4 += rule(["windowcontrols"], "border-spacing: 1px;")
    css4 += rule(["windowcontrols > button"], "min-width: 20px; min-height: 20px; padding: 0; margin: 0; border: none; box-shadow: none; background: none; outline: none;")
    css4 += rule(["windowcontrols > button > image"], "min-width: 20px; min-height: 20px; padding: 0; box-shadow: none; color: transparent; -gtk-icon-size: 16px; "
                                                       "background-color: transparent; background-repeat: no-repeat; background-position: center; background-size: 20px 20px;")
    fox = note + '@-moz-document url-prefix("chrome://browser/content/") {\n'
    fox += (".titlebar-buttonbox { --titlebar-button-size: 20px !important; --titlebar-button-spacing: .5px !important; --titlebar-button-end-spacing: 8px !important; }\n"
            ".titlebar-buttonbox-container { padding-inline: 4px !important; }\n"
            ".titlebar-button > .toolbarbutton-icon { background-color: transparent !important; background-size: 20px 20px !important; opacity: 1 !important; transition: none !important; }\n")
    for kind, big, art in kinds:
        cls = {"close": ".titlebar-close", "minimize": ".titlebar-min", "maximize": ".titlebar-max", "restore": ".titlebar-restore"}[art]
        for pseudo, state in states:
            image = f"background-image: {uri(art, state)}"
            # GTK 3 cannot read a picture that is part of the stylesheet.
            (files / f"{art}-{state}.svg").write_text(art_of(art, state))
            css3 += rule([f"{big}{s}.{kind}{pseudo}" for s in g3], f'background-image: url("file:///usr/share/ar-os/gtk-3.0/{art}-{state}.svg");')
            css4 += rule([f"{big}windowcontrols > button.{kind}{pseudo} > image"], image + ";")
            pre, post = (":root:-moz-window-inactive ", "") if state == "off" else ("", pseudo)
            if state in ("hover", "active"):
                pre = ":root "
                post = ":hover:active" if state == "active" else ":hover"
                fox += f":root:-moz-window-inactive {cls}{post} > .toolbarbutton-icon,\n"
            fox += f"{pre}{cls}{post} > .toolbarbutton-icon {{ {image} !important; }}\n"
    # KDE copies the first file into each home folder, but only from the second login on. New home folders get it as gtk.css too.
    for path, text in (("themes/Breeze/window_decorations.css", css3), ("ar-os/gtk-4.0/gtk.css", css4), ("ar-os/firefox.css", fox + "}\n")):
        (out / path).parent.mkdir(parents=True, exist_ok=True)
        (out / path).write_text(text)


def window_frame(t, see=1):
    """Title bar, hairline and a soft shadow that falls slightly downwards."""
    r, dy = RADIUS_WINDOW, 9
    body, defs = [], []
    for si, (state, blur, alpha, head) in enumerate((("", 46, .5 if t["dark"] else .3, t["header"]),
                                                     ("inactive-", 46, .28 if t["dark"] else .16, t["header_inactive"]))):
        b, k, mid, oy, tag = blur, blur + r, 30, 260 * si, f"w{si}"
        far, top = k + mid, b - dy
        bd = f'fill="{t["border"]}" fill-opacity="{t["border_opacity"]}"'
        stops = falloff(alpha, 0)
        for n, x, y in (("tl", k, k), ("tr", far, k), ("bl", k, far), ("br", far, far)):
            defs.append(f'<radialGradient id="{tag}{n}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{oy+y}" r="{k}">{falloff(alpha, r/k, hollow=False)}</radialGradient>')
        for n, a, c in (("t", (0, b), (0, 0)), ("b", (0, far + r), (0, far + k)), ("l", (b, 0), (0, 0)), ("r", (far + r, 0), (far + k, 0))):
            defs.append(f'<linearGradient id="{tag}{n}" gradientUnits="userSpaceOnUse" x1="{a[0]}" y1="{oy+a[1]}" x2="{c[0]}" y2="{oy+c[1]}">{stops}</linearGradient>')
        L, R, T, B = b, far + r, oy + top, oy + far + r - dy
        y0, y1, y2, y3 = oy, oy + k, oy + far, oy + far + k
        W, q = far + k, r - 1

        def tile(name, x, y, w, h, grad, shape, line):
            solid = see if see == 1 or name.startswith("top") else 0      # glass: below the bar only the window itself tints
            hole = shape if see < 1 else ""                               # the shadow would darken a see-through bar
            body.append(f'<g id="decoration-{state}{name}"><path d="M{x} {y}h{w}v{h}h{-w}Z{hole}" fill-rule="evenodd" fill="url(#{tag}{grad})"/>'
                        f'<path d="{shape}" fill="{head}" fill-opacity="{solid}"/>' + (f'<path d="{line}" {bd}/>' if line else "") + "</g>")
        tile("topleft", 0, y0, k, k, "tl", f"M{L} {T+r}A{r} {r} 0 0 1 {L+r} {T}H{k}V{y1}H{L}Z",
             f"M{L} {y1}V{T+r}A{r} {r} 0 0 1 {L+r} {T}H{k}V{T+1}H{L+r}A{q} {q} 0 0 0 {L+1} {T+r}V{y1}Z")
        tile("top", k, y0, mid, k, "t", f"M{k} {T}H{far}V{y1}H{k}Z", f"M{k} {T}H{far}V{T+1}H{k}Z")
        tile("topright", far, y0, k, k, "tr", f"M{far} {T}H{R-r}A{r} {r} 0 0 1 {R} {T+r}V{y1}H{far}Z",
             f"M{far} {T}H{R-r}A{r} {r} 0 0 1 {R} {T+r}V{y1}H{R-1}V{T+r}A{q} {q} 0 0 0 {R-r} {T+1}H{far}Z")
        tile("left", 0, y1, k, mid, "l", f"M{L} {y1}H{k}V{y2}H{L}Z", f"M{L} {y1}H{L+1}V{y2}H{L}Z")
        tile("right", far, y1, k, mid, "r", f"M{far} {y1}H{R}V{y2}H{far}Z", f"M{R-1} {y1}H{R}V{y2}H{R-1}Z")
        tile("bottomleft", 0, y2, k, k, "bl", f"M{L} {y2}H{k}V{B}H{L}Z", f"M{L} {y2}V{B}H{k}V{B-1}H{L+1}V{y2}Z")
        tile("bottom", k, y2, mid, k, "b", f"M{k} {y2}H{far}V{B}H{k}Z", f"M{k} {B-1}H{far}V{B}H{k}Z")
        tile("bottomright", far, y2, k, k, "br", f"M{far} {y2}H{R}V{B}H{far}Z", f"M{R} {y2}V{B}H{far}V{B-1}H{R-1}V{y2}Z")
        body.append(f'<rect id="decoration-{state}center" x="{k}" y="{y1}" width="{mid}" height="{mid}" fill="{head}" fill-opacity="{int(see)}"/>')
        body.append(f'<rect id="decoration-maximized-{state}center" x="{W+20}" y="{oy}" width="40" height="40" fill="{head}"/>')
    return SVG.format(w=260, h=520, body=f"<defs>{''.join(defs)}</defs>" + "".join(body)), 46, dy


def frame(out, t):
    """The pictures of the window frame in src/frame."""
    d = out / "ar-os/frame" / ("dark" if t["dark"] else "light")
    d.mkdir(parents=True, exist_ok=True)
    (d / "frame.svg").write_text(window_frame(t)[0])
    (d / "glass.svg").write_text(window_frame(t, GLASS)[0])
    for n in BUTTONS:
        for state in ("normal", "hover", "active", "off"):
            (d / f"{n}-{state}.svg").write_text(art_of(n, state))


def frames(out, src):
    """One window frame for each look. KWin loads a frame again only when its name changes."""
    for t in (LIGHT, DARK):
        for see in (1, GLASS):
            tail = ("_glass" if see < 1 else "") + ("_dark" if t["dark"] else "")
            d = out / f"kwin/decorations/kwin4_decoration_qml_aros{tail}"
            shutil.copytree(src, d, dirs_exist_ok=True)
            meta = json.loads((src / "metadata.json").read_text())
            meta["KPlugin"].update(Id=d.name, Name="AR OS" + (" Glass" if see < 1 else "") + (" Dark" if t["dark"] else ""))
            (d / "metadata.json").write_text(json.dumps(meta, indent=4))
            bar = [f"#{round(255 * see):02X}{t[k][1:]}" for k in ("header", "header_inactive")]
            (d / "contents/ui/Tone.qml").write_text(
                "// Written by gen/shell.py\nimport QtQuick\nQtObject {\n"
                f"    readonly property bool dark: {str(t['dark']).lower()}\n    readonly property bool glass: {str(see < 1).lower()}\n"
                f'    readonly property color bar: "{bar[0]}"\n    readonly property color barInactive: "{bar[1]}"\n'
                f'    readonly property color ink: "{t["text"]}"\n    readonly property color inkInactive: "{t["text_dim"]}"\n}}\n')


def aurorae(out, t):
    """The frame of AR OS 1.0. It stays until every user of that version has signed in once."""
    name = "AROSDark" if t["dark"] else "AROSLight"
    d = out / "aurorae/themes" / name
    d.mkdir(parents=True, exist_ok=True)
    svg, b, dy = window_frame(t)
    (d / "decoration.svg").write_text(svg)
    for n, (col, ink, g) in BUTTONS.items():
        (d / f"{n}.svg").write_text(button(col, ink, g, t["dark"]))
    (d / f"{name}rc").write_text(f"""[General]
ActiveTextColor={css(t['text'])},255
InactiveTextColor={css(t['text_dim'])},255
UseTextShadow=false
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=140
LeftButtons=XIA
RightButtons=
Shadow=true

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=8
TitleEdgeBottom=8
TitleEdgeLeft=10
TitleEdgeRight=10
TitleEdgeTopMaximized=6
TitleEdgeBottomMaximized=6
TitleEdgeLeftMaximized=10
TitleEdgeRightMaximized=10
TitleBorderLeft=10
TitleBorderRight=10
TitleHeight=20
ButtonWidth=20
ButtonHeight=20
ButtonSpacing=1
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop={b-dy}
PaddingBottom={b+dy}
PaddingLeft={b}
PaddingRight={b}
""")
    (d / "metadata.desktop").write_text(f"[Desktop Entry]\nName={t['title']}\nComment=AR OS window frame\nX-KDE-PluginInfo-Author=AR\n"
                                        f"X-KDE-PluginInfo-Name={name}\nX-KDE-PluginInfo-Version=1.0\nX-KDE-PluginInfo-License=GPL-3.0-or-later\n")


def color_scheme(out, t):
    common = (f"DecorationFocus={css(t['accent'])}\nDecorationHover={css(t['accent'])}\nForegroundActive={css(t['accent'])}\n"
              f"ForegroundInactive={css(t['text_dim'])}\nForegroundLink={css(t['link'])}\nForegroundNegative={css(t['bad'])}\n"
              f"ForegroundNeutral={css(t['warn'])}\nForegroundNormal={css(t['text'])}\nForegroundPositive={css(t['good'])}\nForegroundVisited={css(t['visited'])}\n")

    def sec(name, bg, alt):
        return f"[Colors:{name}]\nBackgroundNormal={css(bg)}\nBackgroundAlternate={css(alt)}\n{common}\n"
    sel = (f"[Colors:Selection]\nBackgroundNormal={css(t['accent'])}\nBackgroundAlternate={css(t['accent'])}\n"
           + "".join(f"Foreground{k}={css(t['accent_text'])}\n" for k in ("Active", "Link", "Negative", "Neutral", "Normal", "Positive", "Visited"))
           + f"ForegroundInactive={css('#DCE9FB')}\nDecorationFocus={css(t['accent'])}\nDecorationHover={css(t['accent'])}\n\n")
    text = (sec("Window", t["window"], t["window_alt"]) + sec("View", t["view"], t["view_alt"]) + sec("Button", t["button"], t["window_alt"])
            + sec("Header", t["header"], t["window_alt"]) + sec("Header][Inactive", t["header_inactive"], t["window_alt"])
            + sec("Tooltip", t["tooltip"], t["window_alt"]) + sec("Complementary", DARK["window"], DARK["window_alt"]).replace(css(t["text"]), css(DARK["text"])).replace(css(t["text_dim"]), css(DARK["text_dim"])) + sel
            + "[ColorEffects:Disabled]\nColor=56,56,64\nColorAmount=0\nColorEffect=0\nContrastAmount=0.65\nContrastEffect=1\nIntensityAmount=0.1\nIntensityEffect=2\n\n"
              "[ColorEffects:Inactive]\nChangeSelectionColor=false\nColor=112,111,110\nColorAmount=0.02\nColorEffect=2\nContrastAmount=0.1\nContrastEffect=2\nEnable=false\nIntensityAmount=0\nIntensityEffect=0\n\n"
            + f"[General]\nColorScheme={t['name']}\nName={t['title']}\nshadeSortColumn=true\n\n[KDE]\ncontrast=0\n\n"
            + f"[WM]\nactiveBackground={css(t['header'])}\nactiveBlend={css(t['header'])}\nactiveForeground={css(t['text'])}\n"
              f"inactiveBackground={css(t['header_inactive'])}\ninactiveBlend={css(t['header_inactive'])}\ninactiveForeground={css(t['text_dim'])}\n")
    d = out / "color-schemes"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{t['name']}.colors").write_text(text)


if __name__ == "__main__":
    share = Path(sys.argv[1])
    plasma_theme(share)
    client_buttons(share)
    frames(share, Path(__file__).resolve().parent.parent / "src/frame")
    for tone in (LIGHT, DARK):
        frame(share, tone)
        aurorae(share, tone)
        color_scheme(share, tone)
