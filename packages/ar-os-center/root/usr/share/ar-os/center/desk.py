# SPDX-License-Identifier: GPL-3.0-or-later
"""What the pages of Settings show and change. Everything here belongs to the user; nothing needs root.

STATES: name -> function that returns what a page shows. ACTIONS: name -> (function, state to read again).
Both run in a background thread, so a slow tool never freezes the window.
"""
import json
import os
import re
import subprocess
from pathlib import Path

CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
STATES, ACTIONS = {}, {}


def state(name):
    return lambda f: STATES.setdefault(name, f)


def action(name, after=""):
    return lambda f: ACTIONS.setdefault(name, (f, after))


# --- tools ------------------------------------------------------------------------------------------------
def out(*argv, timeout=15, stdin=None):
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=timeout, input=stdin, errors="replace").stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def ok(*argv, timeout=30):
    try:
        return subprocess.run(argv, capture_output=True, timeout=timeout).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def parse(text):
    groups, here = {}, ""
    for ln in text.splitlines():
        ln = ln.strip()
        if ln.startswith("[") and ln.endswith("]"):
            here = ln
        elif "=" in ln and not ln.startswith("#"):
            k, _, v = ln.partition("=")
            groups.setdefault(here, {})[k.split("[$")[0].strip()] = v.strip()
    return groups


def conf(name):
    """KDE settings as they apply: the system's, then the theme's, then the user's."""
    merged = {}
    for base in (Path("/etc/xdg"), CONFIG / "kdedefaults", CONFIG):
        try:
            for g, kv in parse((base / name).read_text(errors="replace")).items():
                merged.setdefault(g, {}).update(kv)
        except OSError:
            pass
    return lambda group, key, default="": merged.get("".join(f"[{g}]" for g in group.split("/")), {}).get(key, default)


def put(name, group, key, value):
    args = ["kwriteconfig6", "--notify", "--file", name]
    for g in group.split("/"):
        args += ["--group", g]
    if value is None:
        return ok(*args, "--key", key, "--delete")
    if isinstance(value, bool):
        value = "true" if value else "false"
    return ok(*args, "--key", key, "--", str(value))


def signal(path, name, *args):
    return ok("dbus-send", "--session", "--type=signal", path, name, *args)


def kwin(method, *args):
    return out("dbus-send", "--session", "--print-reply=literal", "--dest=org.kde.KWin", *([method] if method.startswith("/") else ["/KWin", f"org.kde.KWin.{method}"]), *args)


def effect(name, on):
    put("kwinrc", "Plugins", f"{name}Enabled", on)
    kwin("/Effects", f"org.kde.kwin.Effects.{'load' if on else 'unload'}Effect", f"string:{name}")
    signal("/KWin", "org.kde.KWin.reloadConfig")


def shell(script):
    return out("dbus-send", "--session", "--print-reply=literal", "--dest=org.kde.plasmashell", "/PlasmaShell",
               "org.kde.PlasmaShell.evaluateScript", f"string:{script}", timeout=25).strip()


def yes(text):
    return str(text).lower() in ("true", "1", "yes", "on")


def number(text, default=0.0):
    try:
        return float(text)
    except (TypeError, ValueError):
        return default


def within(value, low, high):
    return min(high, max(low, value))


# --- appearance ---------------------------------------------------------------------------------------------
TEXT = (9, 10, 11, 12, 14, 16)


@state("look")
def look():
    try:
        s = json.loads(out("ar-look", "current", "--json"))
    except ValueError:
        s = {"now": "light", "mode": "light", "style": "classic", "accent": "blue", "layout": "ar", "canGlass": False}
    g, k, m = conf("kdeglobals"), conf("kwinrc"), conf("kcminputrc")
    s["text"] = int(number(g("General", "font").split(",")[1:2] and g("General", "font").split(",")[1], 10))
    s["cursor"] = int(number(m("Mouse", "cursorSize"), 24))
    s["motion"] = number(g("KDE", "AnimationDurationFactor"), 1) > 0
    s["round"] = yes(k("Plugins", "aros_cornersEnabled", "true"))
    s["blur"] = yes(k("Plugins", "blurEnabled", "true"))
    s["buttons"] = "right" if k("org.kde.kdecoration2", "ButtonsOnRight") else "left"
    s["single"] = yes(g("KDE", "SingleClick"))
    return s


@action("look.mode", "look")
def set_mode(mode):
    return mode in ("light", "dark", "auto") and ok("ar-look", mode, timeout=60)


@action("look.style", "look")
def set_style(style):
    return style in ("classic", "glass", "cool") and ok("ar-look", "style", style, timeout=60)


@action("look.accent", "look")
def set_accent(name):
    return bool(re.fullmatch(r"[a-z]+|#[0-9a-fA-F]{6}", name)) and ok("ar-look", "accent", name, timeout=60)


@action("look.layout", "look")
def set_layout(layout):
    return layout in ("ar", "classic") and ok("ar-look", "layout", layout, timeout=60)


@action("look.buttons", "look")
def set_buttons(side):
    return side in ("left", "right") and ok("ar-look", "buttons", side, timeout=60)


@action("look.text", "look")
def set_text(pt):
    pt = int(within(int(pt), min(TEXT), max(TEXT)))
    g = conf("kdeglobals")
    for group, key, size in (("General", "font", pt), ("General", "menuFont", pt), ("General", "toolBarFont", pt),
                             ("General", "smallestReadableFont", pt - 2), ("General", "fixed", pt), ("WM", "activeFont", pt)):
        bits = (g(group, key) or "Inter,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1").split(",")
        put("kdeglobals", group, key, ",".join([bits[0], str(size), *bits[2:]]))
    return signal("/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:1", "int32:0")


@action("look.cursor", "look")
def set_cursor(size):
    size = int(within(int(size), 24, 96))
    put("kcminputrc", "Mouse", "cursorSize", size)
    ok("gsettings", "set", "org.gnome.desktop.interface", "cursor-size", str(size))
    return signal("/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:5", "int32:0")


@action("look.motion", "look")
def set_motion(on):
    put("kdeglobals", "KDE", "AnimationDurationFactor", "1" if on else "0")
    return signal("/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:3", "int32:0")


@action("look.round", "look")
def set_round(on):
    effect("aros_corners", bool(on))


@action("look.blur", "look")
def set_blur(on):
    effect("blur", bool(on))


@action("look.single", "look")
def set_single(on):
    put("kdeglobals", "KDE", "SingleClick", bool(on))
    signal("/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:3", "int32:0")


# --- wallpaper ------------------------------------------------------------------------------------------------
PICTURES = (".jpg", ".jpeg", ".png", ".webp", ".avif")


def best(folder, width=480):
    """The smallest picture in a wallpaper package that is still sharp as a preview."""
    found = []
    for p in folder.glob("*.*"):
        m = re.match(r"(\d+)x(\d+)$", p.stem)
        if p.suffix in PICTURES and m:
            found.append((int(m[1]), str(p)))
    return min((f for f in found if f[0] >= width), default=max(found, default=(0, "")))[1]


@state("wallpaper")
def wallpaper():
    rows = []
    for base in (Path("/usr/share/wallpapers"), Path.home() / ".local/share/wallpapers"):
        for d in sorted(base.glob("*/metadata.json")):
            try:
                meta = json.loads(d.read_text())["KPlugin"]
            except (OSError, ValueError, KeyError):
                continue
            light = best(d.parent / "contents/images")
            if light and d.parent.name != "Next":                # KDE's own, which has nothing to do with this desktop
                rows.append({"name": meta.get("Name", d.parent.name), "path": str(d.parent), "image": light, "dark": best(d.parent / "contents/images_dark")})
    first = ("Shoreline",)
    rows.sort(key=lambda r: (not r["path"].startswith("/usr/share/wallpapers/") or Path(r["path"]).name not in first, r["name"]))
    now = shell("var d = desktops()[0]; if (d) { d.currentConfigGroup = ['Wallpaper', 'org.kde.image', 'General']; print(d.wallpaperPlugin + '|' + d.readConfig('Image')); }")
    plugin, _, image = now.partition("|")
    image = re.sub(r"^file://", "", image).rstrip("/")
    return {"all": rows, "now": image, "slideshow": plugin == "org.kde.slideshow",
            "lock": re.sub(r"^file://", "", conf("kscreenlockerrc")("Greeter/Wallpaper/org.kde.image/General", "Image")).rstrip("/")}


@action("wallpaper.set", "wallpaper")
def set_wallpaper(path, lock=True):
    path = re.sub(r"^file://", "", str(path))
    if not os.path.exists(path):
        return False
    done = ok("plasma-apply-wallpaperimage", path)
    if lock:
        for key in ("Image", "PreviewImage"):
            put("kscreenlockerrc", "Greeter/Wallpaper/org.kde.image/General", key, f"file://{path}")
    return done


# --- desktop and dock --------------------------------------------------------------------------------------------
CORNERS = {"none": "", "overview": "", "grid": "", "desktop": "ShowDesktop", "lock": "LockScreen", "apps": "ApplicationLauncher"}
EDGE = {"TopLeft": "7", "TopRight": "1", "BottomLeft": "5", "BottomRight": "3"}
CLOCKS = "function CLOCKS(w) { return w.type === 'org.aros.clock' || w.type === 'org.kde.plasma.digitalclock'; } "
READ = CLOCKS + """
var all = panels().map(function (p) { return {id: p.id, at: p.location, size: p.height, hide: p.hiding, floating: p.floating,
  widgets: p.widgets().map(function (w) { return w.type; })}; });
var clock = {};
panels().forEach(function (p) { p.widgets().filter(CLOCKS).forEach(function (w) { w.currentConfigGroup = ['Appearance'];
  clock = {date: '' + w.readConfig('showDate', true), seconds: '' + w.readConfig('showSeconds', 0), type: w.type}; }); });
var d = desktops()[0]; var icons = '3'; if (d) { d.currentConfigGroup = ['General']; icons = '' + d.readConfig('iconSize', 3); }
print(JSON.stringify({panels: all, clock: clock, icons: icons, widgets: d ? d.widgets().map(function (w) { return w.type; }) : []}));
"""
DOCK = "var dock = null; panels().forEach(function (p) { if (p.widgets('org.kde.plasma.icontasks').length) { dock = p; } }); "
CLOCK = CLOCKS + "panels().forEach(function (p) { p.widgets().filter(CLOCKS).forEach(function (w) { w.currentConfigGroup = ['Appearance']; %s w.reloadConfig(); }); });"


@state("dock")
def dock():
    k = conf("kwinrc")
    try:
        s = json.loads(shell(READ))
    except ValueError:
        s = {"panels": [], "clock": {}, "icons": "3", "widgets": []}
    bar = next((p for p in s["panels"] if "org.kde.plasma.icontasks" in p["widgets"]), None)
    over, grid = k("Effect-overview", "BorderActivate", "9").split(","), k("Effect-overview", "GridBorderActivate", "9").split(",")
    corners = {}
    for name, edge in EDGE.items():
        own = k("ElectricBorders", name, "None")
        corners[name] = "overview" if edge in over else "grid" if edge in grid else next((c for c, v in CORNERS.items() if v and v == own), "none")
    return {"found": bar is not None, "size": bar["size"] if bar else 66, "side": bar["at"] if bar else "bottom", "hide": bar["hide"] if bar else "none",
            "date": yes(s["clock"].get("date", "true")), "seconds": s["clock"].get("seconds") not in (None, "0", "false"), "corners": corners,
            "icons": int(number(s["icons"], 3)), "widgets": s["widgets"], "genie": yes(k("Plugins", "magiclampEnabled", "true")),
            "snap": yes(k("Windows", "ElectricBorderTiling", "true")), "spaces": int(number(k("Desktops", "Number"), 1)),
            "recent": False}


@action("dock.size", "dock")
def dock_size(px):
    shell(DOCK + f"if (dock) {{ dock.height = {2 * round(within(float(px), 40, 120) / 2)}; }}")


@action("dock.side", "dock")
def dock_side(side):
    if side in ("bottom", "left", "right"):
        shell(DOCK + f"if (dock) {{ dock.location = '{side}'; }}")


@action("dock.hide", "dock")
def dock_hide(how):
    if how in ("none", "autohide", "dodgewindows"):
        shell(DOCK + f"if (dock) {{ dock.hiding = '{how}'; }}")


@action("dock.date", "dock")
def clock_date(on):
    shell(CLOCK % f"w.writeConfig('showDate', {'true' if on else 'false'});")


@action("dock.seconds", "dock")
def clock_seconds(on):
    shell(CLOCK % f"w.writeConfig('showSeconds', {2 if on else 0});")


@action("dock.icons", "dock")
def icon_size(step):
    shell(f"desktops().forEach(function (d) {{ d.currentConfigGroup = ['General']; d.writeConfig('iconSize', {int(within(int(step), 1, 5))}); d.reloadConfig(); }});")


@action("dock.genie", "dock")
def genie(on):
    effect("squash" if on else "magiclamp", False)
    effect("magiclamp" if on else "squash", True)


@action("dock.snap", "dock")
def snap(on):
    put("kwinrc", "Windows", "ElectricBorderTiling", bool(on))
    put("kwinrc", "Windows", "ElectricBorderMaximize", bool(on))
    signal("/KWin", "org.kde.KWin.reloadConfig")


@action("dock.corner", "dock")
def corner(name, does):
    if name not in EDGE or does not in CORNERS:
        return
    k = conf("kwinrc")
    for key, mine in (("BorderActivate", "overview"), ("GridBorderActivate", "grid")):
        edges = [e for e in k("Effect-overview", key, "9").split(",") if e and e not in (EDGE[name], "9")]
        put("kwinrc", "Effect-overview", key, ",".join(edges + ([EDGE[name]] if does == mine else [])) or "9")
    put("kwinrc", "ElectricBorders", name, CORNERS[does] or "None")
    signal("/KWin", "org.kde.KWin.reloadConfig")
    kwin("/Effects", "org.kde.kwin.Effects.reconfigureEffect", "string:overview")


WIDGETS = ("org.kde.plasma.analogclock", "org.kde.plasma.calendar", "org.kde.plasma.weather", "org.kde.plasma.notes", "org.kde.plasma.systemmonitor.cpu",
           "org.kde.plasma.systemmonitor.memory", "org.kde.plasma.mediacontroller", "org.kde.plasma.systemmonitor.net")
SIZES = {"org.kde.plasma.analogclock": (200, 200), "org.kde.plasma.calendar": (320, 300), "org.kde.plasma.weather": (320, 200), "org.kde.plasma.notes": (260, 260),
         "org.kde.plasma.mediacontroller": (340, 180)}


@action("dock.widget", "dock")
def widget(kind, on):
    if kind not in WIDGETS:
        return
    if not on:
        shell(f"desktops()[0].widgets('{kind}').forEach(function (w) {{ w.remove(); }});")
        return
    w, h = SIZES.get(kind, (220, 220))
    i = WIDGETS.index(kind)
    shell(f"var d = desktops()[0], g = screenGeometry(0); d.addWidget('{kind}', {28 + (i % 4) * 348}, {64 + (i // 4) * 340}, {w}, {h});")


# --- screens ------------------------------------------------------------------------------------------------------
def screens():
    text = out("kscreen-doctor", "-j")
    try:
        return json.loads(text[text.index("{"):]).get("outputs", [])
    except ValueError:
        return []


@state("screens")
def screen_state():
    rows = []
    for o in screens():
        if not o.get("connected"):
            continue
        modes = {m["id"]: m for m in o.get("modes", [])}
        now = modes.get(o.get("currentModeId")) or {"size": {"width": 0, "height": 0}, "refreshRate": 60}
        size = lambda m: (m["size"]["width"], m["size"]["height"])          # noqa: E731
        sizes = sorted({size(m) for m in modes.values()}, reverse=True)
        rates = sorted({round(m["refreshRate"]) for m in modes.values() if size(m) == size(now) and m["refreshRate"]}, reverse=True)
        rows.append({"id": o["id"], "name": o["name"], "on": bool(o.get("enabled")), "inside": o["name"].startswith(("eDP", "LVDS", "DSI")),
                     "size": "{} × {}".format(*size(now)), "sizes": ["{} × {}".format(*s) for s in sizes], "rate": round(now["refreshRate"] or 0), "rates": rates,
                     "scale": round(o.get("scale", 1) * 100), "turn": o.get("rotation", 1), "first": o.get("priority", 1) == 1})
    k = conf("kwinrc")
    return {"all": rows, "wayland": os.environ.get("XDG_SESSION_TYPE") == "wayland",
            "night": yes(k("NightColor", "Active", "false")), "always": k("NightColor", "Mode") == "Constant", "warm": int(number(k("NightColor", "NightTemperature"), 4500)),
            "from": k("NightColor", "EveningBeginFixed", "2000"), "until": k("NightColor", "MorningBeginFixed", "0700"), "timed": k("NightColor", "Mode") == "Times"}


TURNS = {1: "none", 2: "left", 4: "inverted", 8: "right"}


def screen_args(o, what, value):
    name = f"output.{o['name']}"
    modes, now = o.get("modes", []), None
    for m in modes:
        now = m if m["id"] == o.get("currentModeId") else now
    if what == "size":
        w, h = (int(x) for x in re.findall(r"\d+", str(value))[:2])
        fits = [m for m in modes if (m["size"]["width"], m["size"]["height"]) == (w, h)]
        near = min(fits, key=lambda m: abs((m["refreshRate"] or 0) - ((now or m)["refreshRate"] or 0)), default=None)
        return [f"{name}.mode.{near['id']}"] if near else []
    if what == "rate" and now:
        near = min((m for m in modes if m["size"] == now["size"]), key=lambda m: abs((m["refreshRate"] or 0) - float(value)))
        return [f"{name}.mode.{near['id']}"]
    if what == "scale":
        return [f"{name}.scale.{within(float(value) / 100, 1, 3)}"]
    if what == "turn" and int(value) in TURNS:
        return [f"{name}.rotation.{TURNS[int(value)]}"]
    if what == "on":
        return [f"{name}.{'enable' if value else 'disable'}"]
    if what == "first":
        return [f"{name}.primary"]
    return []


@action("screens.set", "screens")
def set_screen(ident, what, value):
    o = next((o for o in screens() if o["id"] == int(ident)), None)
    args = screen_args(o, what, value) if o else []
    return bool(args) and ok("kscreen-doctor", *args)


@action("screens.night", "screens")
def night(key, value):
    if key == "on":
        put("kwinrc", "NightColor", "Active", bool(value))
    elif key == "mode" and value in ("Automatic", "Times", "Constant"):
        put("kwinrc", "NightColor", "Mode", value)
    elif key == "warm":
        put("kwinrc", "NightColor", "NightTemperature", int(within(float(value), 2000, 6000)))
    elif key in ("from", "until") and re.fullmatch(r"([01]\d|2[0-3])[0-5]\d", str(value)):
        put("kwinrc", "NightColor", "EveningBeginFixed" if key == "from" else "MorningBeginFixed", value)
    signal("/KWin", "org.kde.KWin.reloadConfig")


# --- keyboard -------------------------------------------------------------------------------------------------------
def layouts(path="/usr/share/X11/xkb/rules/evdev.lst"):
    """(code, name) of every keyboard layout, and (layout(variant), name) of its variants."""
    rows, part = [], ""
    try:
        lines = Path(path).read_text().splitlines()
    except OSError:
        return []
    for ln in lines:
        if ln.startswith("!"):
            part = ln[1:].strip()
        elif ln.strip() and part == "layout":
            code, name = ln.split(None, 1)
            rows.append((code, name))
        elif ln.strip() and part == "variant":
            variant, rest = ln.split(None, 1)
            code, _, name = rest.partition(": ")
            rows.append((f"{code}({variant})", name))
    return [r for r in rows if r[0] != "custom"]


@state("keyboard")
def keyboard():
    k, m = conf("kxkbrc"), conf("kcminputrc")
    names = dict(layouts())
    codes, variants = [c for c in k("Layout", "LayoutList").split(",") if c], k("Layout", "VariantList").split(",")
    if not codes or not yes(k("Layout", "Use")):
        sysd = dict(re.findall(r'^(\w+)="?([^"\n]*)"?$', read("/etc/default/keyboard"), re.M))
        codes, variants = (sysd.get("XKBLAYOUT") or "us").split(","), sysd.get("XKBVARIANT", "").split(",")
    mine = [c + (f"({variants[i]})" if i < len(variants) and variants[i] else "") for i, c in enumerate(codes)]
    return {"mine": [{"code": c, "name": names.get(c, c)} for c in mine], "all": [{"code": c, "name": n} for c, n in sorted(names.items(), key=lambda r: r[1])],
            "delay": int(number(m("Keyboard", "RepeatDelay"), 600)), "rate": round(number(m("Keyboard", "RepeatRate"), 25)), "numlock": m("Keyboard", "NumLock", "2")}


def read(path):
    try:
        return Path(path).read_text(errors="replace")
    except OSError:
        return ""


@action("keyboard.layouts", "keyboard")
def set_layouts(codes):
    codes = [str(c) for c in codes if re.fullmatch(r"[a-zA-Z0-9_]+(\([\w-]+\))?", str(c))][:4]
    if codes:
        put("kxkbrc", "Layout", "LayoutList", ",".join(c.split("(")[0] for c in codes))
        put("kxkbrc", "Layout", "VariantList", ",".join(c.partition("(")[2].rstrip(")") for c in codes))
        put("kxkbrc", "Layout", "Use", True)
        signal("/Layouts", "org.kde.keyboard.reloadConfig")


@action("keyboard.repeat", "keyboard")
def set_repeat(delay, rate):
    put("kcminputrc", "Keyboard", "RepeatDelay", int(within(float(delay), 150, 1200)))
    put("kcminputrc", "Keyboard", "RepeatRate", int(within(float(rate), 5, 60)))


@action("keyboard.numlock", "keyboard")
def set_numlock(on):
    put("kcminputrc", "Keyboard", "NumLock", "0" if on else "2")


# --- mouse and touchpad ------------------------------------------------------------------------------------------------
DEVICE = "org.kde.KWin.InputDevice"
WANTED = ("pointerAcceleration", "naturalScroll", "leftHanded", "tapToClick", "disableWhileTyping", "scrollFactor", "clickMethodClickfinger", "pointerAccelerationProfileFlat", "pointerAccelerationProfileAdaptive")


def busget(path, iface):
    text = out("busctl", "--user", "--json=short", "call", "org.kde.KWin", path, "org.freedesktop.DBus.Properties", "GetAll", "s", iface)
    try:
        return {k: v["data"] for k, v in json.loads(text)["data"][0].items()}
    except (ValueError, KeyError, IndexError):
        return {}


@state("pointers")
def pointers():
    rows = []
    for name in busget("/org/kde/KWin/InputDevice", "org.kde.KWin.InputDeviceManager").get("devicesSysNames", []):
        d = busget(f"/org/kde/KWin/InputDevice/{name}", DEVICE)
        if d.get("pointer") and not d.get("keyboard") or d.get("touchpad"):
            rows.append({"id": name, "name": d.get("name", ""), "touchpad": bool(d.get("touchpad")), **{k: d.get(k) for k in WANTED},
                         "canTap": d.get("tapFingerCount", 0) > 0, "canNatural": bool(d.get("supportsNaturalScroll"))})
    return {"all": rows}


@action("pointers.set", "pointers")
def set_pointer(touchpad, key, value):
    kinds = {"pointerAcceleration": "d", "scrollFactor": "d"}
    if key not in WANTED:
        return
    for d in pointers()["all"]:
        if d["touchpad"] == bool(touchpad):
            text = str(within(float(value), -1, 10)) if key in kinds else "true" if value else "false"
            ok("busctl", "--user", "set-property", "org.kde.KWin", f"/org/kde/KWin/InputDevice/{d['id']}", DEVICE, key, kinds.get(key, "b"), "--", text)


# --- power and lock -----------------------------------------------------------------------------------------------------
@state("power")
def power():
    p, s = conf("powerdevilrc"), conf("kscreenlockerrc")
    rows = {}
    for plug, off, sleep in (("AC", 600, 900), ("Battery", 300, 600)):
        rows[plug] = {"screen": round(number(p(f"{plug}/Display", "TurnOffDisplayIdleTimeoutSec"), off) / 60) if yes(p(f"{plug}/Display", "TurnOffDisplayWhenIdle", "true")) else 0,
                      "sleep": round(number(p(f"{plug}/SuspendAndShutdown", "AutoSuspendIdleTimeoutSec"), sleep) / 60)
                      if p(f"{plug}/SuspendAndShutdown", "AutoSuspendAction", "1") != "0" else 0,
                      "lid": int(number(p(f"{plug}/SuspendAndShutdown", "LidAction"), 1))}
    return {"plug": rows, "laptop": any(Path("/sys/class/power_supply").glob("BAT*")), "button": int(number(p("AC/SuspendAndShutdown", "PowerButtonAction"), 16)),
            "lock": int(number(s("Daemon", "Timeout"), 5)) if yes(s("Daemon", "Autolock", "true")) else 0, "wake": yes(s("Daemon", "LockOnResume", "true")), "grace": int(number(s("Daemon", "LockGrace"), 5))}


@action("power.set", "power")
def set_power(plug, what, value):
    plugs, value = (("AC", "Battery", "LowBattery") if plug == "all" else ("Battery", "LowBattery") if plug == "Battery" else ("AC",)), int(value)
    for name in plugs:
        if what == "screen":
            put("powerdevilrc", f"{name}/Display", "TurnOffDisplayWhenIdle", value > 0)
            if value:
                put("powerdevilrc", f"{name}/Display", "TurnOffDisplayIdleTimeoutSec", value * 60)
        elif what == "sleep":
            put("powerdevilrc", f"{name}/SuspendAndShutdown", "AutoSuspendAction", 1 if value else 0)
            if value:
                put("powerdevilrc", f"{name}/SuspendAndShutdown", "AutoSuspendIdleTimeoutSec", value * 60)
        elif what == "lid" and value in (0, 1, 32, 64):
            put("powerdevilrc", f"{name}/SuspendAndShutdown", "LidAction", value)
        elif what == "button" and value in (0, 1, 8, 16):
            put("powerdevilrc", f"{name}/SuspendAndShutdown", "PowerButtonAction", value)
    for method in ("reparseConfiguration", "refreshStatus"):
        ok("dbus-send", "--session", "--print-reply", "--dest=org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement", f"org.kde.Solid.PowerManagement.{method}")


@action("lock.set", "power")
def set_lock(what, value):
    if what == "after":
        put("kscreenlockerrc", "Daemon", "Autolock", int(value) > 0)
        if int(value):
            put("kscreenlockerrc", "Daemon", "Timeout", int(value))
    elif what == "wake":
        put("kscreenlockerrc", "Daemon", "LockOnResume", bool(value))
    elif what == "grace":
        put("kscreenlockerrc", "Daemon", "LockGrace", int(within(int(value), 0, 300)))
    ok("dbus-send", "--session", "--print-reply", "--dest=org.kde.screensaver", "/ScreenSaver", "org.kde.screensaver.configure")


# --- this computer ------------------------------------------------------------------------------------------------------
@state("me")
def me():
    import pwd
    u = pwd.getpwuid(os.getuid())
    face = next((p for p in (f"/var/lib/AccountsService/icons/{u.pw_name}", f"{u.pw_dir}/.face") if os.path.exists(p)), "")
    return {"name": u.pw_gecos.split(",")[0] or u.pw_name, "login": u.pw_name, "face": f"file://{face}" if face else "", "host": os.uname().nodename}


@state("net")
def net():
    rows = [ln.split(":") for ln in out("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "device").splitlines()]
    dev = next((r[0] for r in rows if len(r) > 2 and r[1] in ("wifi", "ethernet") and r[2] == "connected"), "")
    info = dict(ln.split(":", 1) for ln in out("nmcli", "-t", "-f", "IP4.ADDRESS,IP4.GATEWAY,IP4.DNS,GENERAL.HWADDR", "device", "show", dev).splitlines() if ":" in ln) if dev else {}
    return {"device": dev, "address": info.get("IP4.ADDRESS[1]", "").split("/")[0], "router": info.get("IP4.GATEWAY", ""), "dns": info.get("IP4.DNS[1]", ""),
            "hardware": info.get("GENERAL.HWADDR", "").replace("\\:", ":")}
