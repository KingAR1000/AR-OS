#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the AR OS icon theme: system apps, folders, documents, drives and the trash.

Other apps keep their own logo; ar-icon-tiles puts it on the shared tile when the app is
installed. Line symbols that symbols.py does not draw come from Breeze.
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import settings
import symbols
from art import NS, SYSTEM, ci, f, lift, lin, mark, rr, s, used
from tokens import DARK, LIGHT

MIME = Path("/usr/share/mime/packages/freedesktop.org.xml")
FOLDER_INK = "#2E7FC4"


def sheet(body):
    return f'<svg {NS} viewBox="0 0 128 128" width="128" height="128"><defs>{used(body)}</defs>{body}</svg>'


def logo_mono(col):
    return (f'<svg {NS} viewBox="4 4 120 120" width="120" height="120">'
            f'<style id="current-color-scheme" type="text/css">.ColorScheme-Text{{color:{col};}}</style>'
            f'<g class="ColorScheme-Text">{mark()}</g></svg>')


def controls_mono(col):
    """Two switches: the sign of the Control Center in the menu bar."""
    pill = "M{x} {y}h{w}a{r} {r} 0 0 1 0 {d}h-{w}a{r} {r} 0 0 1 0-{d}Z"
    return (f'<svg {NS} viewBox="0 0 22 22" width="22" height="22">'
            f'<style id="current-color-scheme" type="text/css">.ColorScheme-Text{{color:{col};}}</style><g class="ColorScheme-Text" fill="currentColor">'
            f'<path fill-rule="evenodd" d="{pill.format(x=6.75, y=3, w=8.5, r=3.75, d=7.5)}M15.25 4.300a2.450 2.450 0 1 0 .01 0Z"/>'
            f'<path fill-rule="evenodd" d="{pill.format(x=6.75, y=11.5, w=8.5, r=3.75, d=7.5)}{pill.format(x=6.75, y=12.8, w=8.5, r=2.45, d=4.9)}M6.750 13.900a1.350 1.350 0 1 0 .01 0Z"/></g></svg>')


def folder(glyph="", open_=False):
    back = "M9 31q0-9 9-9h23q5.500 0 9 3l4.500 3.800q3 2.400 7 2.400H110q9 0 9 9V90H9Z"
    front = ("M9 47q0-8 8-8h94q8 0 8 8v53q0 9-9 9H18q-9 0-9-9Z" if not open_ else
             "M4.500 58q-1-8 7-8h105q8 0 7 8l-5 43q-1 8-9 8H18.500q-8 0-9-8Z")
    line = "M9.800 47q0-7.200 7.200-7.200h94q7.200 0 7.200 7.200" if not open_ else "M5.400 57.500q-.6-6.700 6.100-6.700h105q6.700 0 6.100 6.700"
    return sheet(lift(back, lin("#4FB2EC", "#2F8FD2"), dy=3, spread=5, a=.035) + f(rr(14, 34, 100, 30, 3), "#fff", .55 if open_ else 0)
                 + lift(front, lin("#93D9FC", "#58B4EE"), dy=-.8, spread=3, a=.03) + s(line, 1.500, "#fff", .6, cap="butt")
                 + f'<g opacity=".78" transform="translate(0 {3 if open_ else 0})">{glyph}</g>')


def folders():
    k = FOLDER_INK
    return {
        "folder inode-directory folder-blue": folder(),
        "folder-documents folder-text folder-document": folder("".join(s(f"M47 {y}H{x}", 5, k) for y, x in ((64, 81), (75, 81), (86, 67)))),
        "folder-download folder-downloads": folder(s("M64 57v30M51 75l13 13 13-13", 6.500, k)),
        "folder-pictures folder-images folder-image": folder(s("M44 60h40v29H44z", 4.500, k) + f("M46 87L57 73l8 8 5-5 12 11z", k) + f(ci(75, 68, 3.600), k)),
        "folder-music folder-sound": folder(f("M55 63.500q0-2 2-2.500l19-4.200q2.500-.5 2.500 2V83a7 6 0 1 1-4.600-5.700V66.500L59.600 70V87.500a7 6 0 1 1-4.600-5.700Z", k)),
        "folder-videos folder-video": folder(f(rr(43, 61, 29, 26, 5) + "M75 70L84.500 63.500V84.500L75 78Z", k)),
        "folder-publicshare folder-public folder-network folder-remote": folder(f(ci(64, 65, 8.500) + "M47 91q0-15 17-15t17 15Z", k)),
        "folder-templates": folder(s("M46 59h36v31H46zM46 69h36M59 69v21", 4.500, k)),
        "folder-games folder-steam": folder(f("M54 61H74Q83 61 85.500 75 88 90 81 90 77 90 73 83H55Q51 90 47 90 40 90 42.500 75 45 61 54 61Z", k)),
        "folder-cloud folder-onedrive folder-dropbox folder-nextcloud": folder(f("M52 88a10.500 10.500 0 0 1-1-21 14.500 14.500 0 0 1 27.500-1.500A11.500 11.500 0 0 1 77 88Z", k)),
        "folder-favorites folder-bookmark": folder(f("M64 57l5.200 11 12 1.500-8.800 8.300 2.300 12L64 84l-10.700 5.800 2.300-12-8.800-8.300 12-1.500Z", k)),
        "folder-recent": folder(s(ci(64, 74, 16), 5, k) + s("M64 65V75L71 79", 5, k)),
        "user-home folder-home": folder(s("M46 75l18-16 18 16", 6, k) + f("M51.500 76L64 65 76.500 76V90H51.500Z", k)),
        "user-desktop folder-desktop": folder(s("M44 59h40v25H44zM55 91h18", 5, k)),
        "folder-open folder-drag-accept": folder(open_=True),
    }


def trash(full):
    back = "M27 30a37 8.500 0 0 1 74 0a37 8.500 0 0 1-74 0Z"
    paper = (lift("M37 34L45 14 62 21 60 37Z", "#fff", dy=1, spread=3) + lift("M58 36L67 11 88 18 90 35Z", "#F4F6F9", dy=1, spread=3) + f("M52 37L63 23 78 27 76 38Z", "#DDE2E9")) if full else ""
    ribs = "".join(s(f"M{64 + 30*k:.1f} {45 - 3*abs(k):.1f}L{64 + 23.500*k:.1f} {103 - 3*abs(k):.1f}", 3.200, "#8D949F", .42) for k in (-.88, -.54, -.18, .18, .54, .88))
    return sheet(f("M34 109a30 5 0 0 1 60 0a30 5 0 0 1-60 0Z", "#000", .07) + f("M38 109a26 3.600 0 0 1 52 0a26 3.600 0 0 1-52 0Z", "#000", .10) + f(back, lin("#7F8691", "#AEB4BD")) + paper
                 + f("M27 30a37 8.500 0 0 0 74 0L93.500 103Q92 111 64 111T34.500 103Z", lin(("#C9CED6", .97), ("#F7F8FA", .95), ("#E6E9ED", .95), ("#BCC2CB", .97), a=(0, 0), b=(1, 0))) + ribs
                 + s("M27.500 30a36.500 8 0 0 0 73 0", 2.600, "#fff") + s("M27.500 30a36.500 8 0 0 1 73 0", 1.600, "#fff", .7))


def page(glyph="", band=None):
    """A sheet of paper with a folded corner; the band names the family by colour."""
    body = "M31 14q0-6 6-6H77L99 30V113q0 6-6 6H37q-6 0-6-6Z"
    return sheet(lift(body, lin("#FFFFFF", "#F1F3F5"), dy=1.500, spread=5, a=.045) + s(body, .8, "#000", .13) + (f("M31 91H99V113q0 6-6 6H37q-6 0-6-6Z", lin(*band)) if band else "")
                 + lift("M77 8V25q0 5 5 5H99Z", lin("#FFFFFF", "#D9DDE3", a=(1, 0), b=(0, 1)), dy=1.200, spread=3, a=.04) + glyph)


def documents():
    ln = lambda *ys: "".join(s(f"M43 {y}H{x}", 3, "#BCC3CD") for y, x in ys)
    red, blue, green, amber, grey, violet, teal = (("#FF7568", "#E33A2C"), ("#59B7FF", "#1F74EC"), ("#6FDB7E", "#27A74B"), ("#FFC552", "#F28F14"), ("#A3AAB5", "#6B727E"), ("#B794F2", "#7D4FD6"), ("#4ADBC8", "#0A93A6"))
    pic = f(rr(41, 42, 48, 38, 4), lin("#6CC5FF", "#CDEBFD")) + f(ci(78, 52, 4.500), "#FFD84D") + f("M41 74L54 57 66 72 72 65 89 80H45q-4 0-4-4Z", lin("#4FBE66", "#24894A"))
    zipper = "".join(f(rr(59.500 if i % 2 else 65, 9 + 5 * i, 5, 3, .8), "#7C828C") for i in range(12)) + lift(rr(58, 68, 13, 17, 4) + rr(62, 75, 5, 6, 2), lin("#F4F5F7", "#B4B9C2"), dy=1, spread=2)
    note = f("M55 49q0-3 3-3.700l19-4.300q3.500-.7 3.500 2.800V71a8 7 0 1 1-5-6.500V52L60 55.500V77.500a8 7 0 1 1-5-6.500Z", lin("#FF6F85", "#F5183A"))
    play = f("M53 45q0-4 3.500-2L82 58q3 2 0 4L56.500 77q-3.500 2-3.500-2Z", lin("#4DB9FF", "#1561EE"))
    grid = f(rr(42, 40, 46, 40, 3), "#E7F6EA") + s("M42 50.500H88M42 60.500H88M42 70.500H88M57 40V80M73 40V80", 2, "#58BD6E")
    slide = f(rr(42, 42, 46, 34, 3), "#FFF0DA") + f("M65 48a11 11 0 1 0 11 11H65Z", "#F28F14") + f("M68 45.500a11 11 0 0 1 10.500 10.500H68Z", "#FFC552")
    code = s("M54 48L42 61 54 74M76 48L88 61 76 74", 4.500, "#5C6675") + s("M69 44L61 78", 4.500, "#2F86F0")
    globe = s(ci(65, 60, 19), 3.500, "#2F86F0") + s("M46 60H84M65 41Q51 60 65 79M65 41Q79 60 65 79", 3, "#2F86F0")
    win = lift(rr(40, 41, 50, 40, 5), "#fff", dy=1, spread=3) + f("M45 41H85a5 5 0 0 1 5 5V51H40V46a5 5 0 0 1 5-5Z", "#C9CED6") + f("M58 58q0-2.500 2.200-1.200L74 65q2 1.300 0 2.600L60.200 76Q58 77 58 74.500Z", lin("#4DB9FF", "#1561EE"))
    disc = lift(ci(65, 60, 21), lin("#FFFFFF", "#AEB5C0", "#F2F4F7", a=(0, 0), b=(1, 1)), dy=1, spread=3) + f(ci(65, 60, 6.500), "#8A919C") + f(ci(65, 60, 3), "#fff")
    box = lift("M42 52L65 42 88 52V74L65 84 42 74Z", lin("#E9BE85", "#C08C4C"), dy=1, spread=3) + f("M65 62L88 52V74L65 84Z", "#000", .14) + f("M42 52L65 42 88 52 65 62Z", "#fff", .30) + f("M53 47.200L76.500 57V63L71.500 65V59.200L48.500 49.200Z", "#fff", .65)
    fnt = f("M61 42H69L84 81H76L72.500 71.500H57.500L54 81H46ZM65 51L60 65H70Z", "#4A505B")
    return {
        "text-plain application-x-zerosize unknown application-octet-stream": page(ln((44, 87), (54, 87), (64, 87), (74, 87), (84, 87), (94, 68))),
        "x-office-document application-msword application-vnd.oasis.opendocument.text application-vnd.openxmlformats-officedocument.wordprocessingml.document application-rtf text-rtf libreoffice-oasis-text libreoffice-document": page(ln((44, 87), (54, 87), (64, 87), (74, 70)), blue),
        "x-office-spreadsheet application-vnd.ms-excel text-csv application-vnd.oasis.opendocument.spreadsheet application-vnd.openxmlformats-officedocument.spreadsheetml.sheet libreoffice-oasis-spreadsheet libreoffice-spreadsheet": page(grid, green),
        "x-office-presentation application-vnd.ms-powerpoint application-vnd.oasis.opendocument.presentation application-vnd.openxmlformats-officedocument.presentationml.presentation libreoffice-oasis-presentation libreoffice-presentation": page(slide, amber),
        "application-pdf viewpdf": page(ln((44, 87), (54, 87), (64, 87), (74, 70)), red),
        "application-epub+zip": page(ln((44, 87), (54, 87), (64, 87), (74, 70)), violet),
        "image-png image-jpeg image-svg+xml image-gif image-webp": page(pic),
        "audio-mpeg audio-x-flac audio-x-wav audio-ogg": page(note),
        "video-mp4 video-x-matroska video-webm": page(play),
        "application-zip application-x-tar application-x-compressed-tar application-x-7z-compressed application-vnd.rar application-x-rar application-gzip application-x-gzip application-x-bzip application-x-xz application-zstd": page(zipper),
        "application-x-deb application-vnd.debian.binary-package application-vnd.flatpak application-vnd.flatpak.ref application-x-rpm": page(box),
        "application-x-ar-os-windows-app application-x-ms-dos-executable application-vnd.microsoft.portable-executable application-x-msdownload application-x-dosexec application-x-ms-ne-executable application-x-msi application-x-ms-shortcut": page(win),
        "application-x-cd-image application-vnd.efi.iso application-x-iso9660-image application-x-iso": page(disc),
        "text-html application-xhtml+xml viewhtml": page(globe),
        "text-x-script application-x-shellscript application-javascript application-json text-javascript text-x-python text-x-c++src text-x-csrc text-css application-xml text-xml application-x-executable application-x-executable-script": page(code),
        "font-ttf font-otf application-x-font-ttf application-x-font-otf": page(fnt),
        "message-rfc822 x-office-address-book": page(ln((44, 87), (54, 87), (64, 87), (74, 70)), teal),
        "application-certificate application-pgp-keys": page(ln((44, 87), (54, 87), (64, 87), (74, 70)), grey),
    }


GENERIC = {"text-x-generic": "text-plain", "image-x-generic": "image-png", "audio-x-generic": "audio-mpeg", "video-x-generic": "video-mp4",
           "package-x-generic": "application-zip", "font-x-generic": "font-ttf"}


def link_file_types(root):
    """Link every registered file type to its picture.

    The *-x-generic names stay out of the theme on purpose: KDE would take them for
    status icons such as audio-volume-muted before it looks in the parent theme.
    """
    ns = "{http://www.freedesktop.org/standards/shared-mime-info}"
    for t in ET.parse(MIME).getroot().iter(ns + "mime-type"):
        g = t.find(ns + "generic-icon")
        icon = g.get("name") if g is not None else t.get("type").split("/")[0] + "-x-generic"
        target = root / f"{GENERIC.get(icon, icon)}.svg"
        for name in [t.get("type")] + [a.get("type") for a in t.iter(ns + "alias")]:
            p = root / f"{name.replace('/', '-')}.svg"
            if target.exists() and not p.exists() and not p.is_symlink():
                p.symlink_to(target.name)


def drive(top, side, mark=""):
    return sheet(lift(rr(16, 24, 96, 84, 12), lin(*side), dy=2.500, spread=6) + f(rr(16, 24, 96, 66, 12), lin(*top)) + s("M27 25H101", 1.200, "#fff", .7)
                 + f(ci(98, 99, 3), "#45CF66") + s("M28 99H56", 3.200, "#000", .22) + mark)


def drives():
    grey, dark = (("#FAFBFC", "#CBD0D7"), ("#B4BAC4", "#8A919C")), (("#F9B957", "#EE8A1B"), ("#D0761A", "#A55A0E"))
    usb = "M64 77V40M56 48l8-9 8 9M64 68L51 60V53M64 62L77 54V48"
    stick = sheet(lift(rr(48, 10, 32, 32, 3), lin("#F4F5F7", "#A9AFB9", a=(0, 0), b=(1, 0)), a=.04) + f(rr(55, 19, 6, 9, 1) + rr(67, 19, 6, 9, 1), "#5C626B") + lift(rr(39, 38, 50, 80, 10), lin("#5CC4FF", "#1E6FE8"), a=.04)
                  + f(rr(39, 38, 50, 16, 8), "#fff", .18) + s("M64 104V68M57 76l7-8 7 8M64 97L54 90V85M64 91L74 84V80", 4, "#fff"))
    disc = sheet(lift(ci(64, 64, 52), lin("#FFFFFF", "#A9B0BC", "#F6F8FA", "#B4BAC4", a=(0, 0), b=(1, 1)), a=.05) + f(ci(64, 64, 17), "#8A919C", .55) + f(ci(64, 64, 14), "#E9ECF0") + f(ci(64, 64, 6.500), "#8A919C"))
    phone = sheet(lift(rr(36, 9, 56, 110, 12), lin("#4A4D53", "#17181A"), a=.05) + f(rr(40, 14, 48, 100, 8), lin("#5CC4FF", "#1E6FE8")) + f(rr(55, 17, 18, 4.500, 2.200), "#17181A") + s("M54 109H74", 2.500, "#fff", .8))
    return {
        "drive-harddisk drive-harddisk-system drive-harddisk-root drive-multidisk drive-harddisk-solidstate": drive(*grey),
        "drive-removable-media drive-harddisk-usb": drive(*dark, s(usb, 5, "#fff")),
        "drive-removable-media-usb media-flash drive-removable-media-usb-pendrive": stick,
        "media-optical media-optical-dvd media-optical-audio media-optical-video media-optical-data media-optical-blu-ray media-optical-dvd-video media-optical-mixed-cd media-optical-recordable drive-optical": disc,
        "smartphone phone multimedia-player": phone,
    }


def dialogs():
    """Signs in message windows."""
    sign = lambda d: s(d, 11, "#fff") + f(ci(64, 93, 6.800), "#fff")
    disc = lambda a, b, body: sheet(lift(ci(64, 64, 50), lin(a, b), a=.06) + s(ci(64, 64, 49), 1.5, "#fff", .25) + body)
    return {
        "dialog-question": disc("#4FA8FF", "#0B69E3", sign("M48 50Q48 35 64 35T80 49Q80 58 71 62.500 64 66 64 75")),
        "dialog-information": disc("#4FA8FF", "#0B69E3", f(ci(64, 37, 6.800), "#fff") + s("M64 58V93", 11, "#fff")),
        "dialog-error": disc("#FF7A70", "#E0352B", s("M47 47L81 81M81 47L47 81", 11, "#fff")),
        "dialog-warning": sheet(lift("M54 19Q64 3 74 19L119 95Q128 112 109 112H19Q0 112 9 95Z", lin("#FFD65C", "#F5A800"), a=.06) + s("M64 46V74", 11, "#3A2A00") + f(ci(64, 93, 6.800), "#3A2A00")),
    }


def small_drives(col, role="Accent"):
    """Line icons: in the accent colour for the sidebar, like other places, and in the text colour for the menu bar."""
    def icon(body):
        return (f'<svg {NS} viewBox="0 0 22 22" width="22" height="22"><style id="current-color-scheme" type="text/css">.ColorScheme-{role}{{color:{col};}}</style>'
                f'<g class="ColorScheme-{role}" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')
    dot = '<circle cx="{}" cy="{}" r=".9" fill="currentColor" stroke="none"/>'.format
    art = [icon('<path d="M3.500 13.500 6 5.800Q6.300 5 7.200 5H14.800Q15.700 5 16 5.800L18.500 13.500V16Q18.500 17.500 17 17.500H5Q3.500 17.500 3.500 16ZM3.500 13.500H18.500"/>' + dot(15.8, 15.5)),
           icon('<rect x="3.500" y="6" width="15" height="10" rx="2"/><path d="M6.500 13H11"/>' + dot(15.5, 13)),
           icon('<path d="M8.300 8V4Q8.300 3.500 8.800 3.500H13.200Q13.700 3.500 13.700 4V8"/><rect x="6.500" y="8" width="9" height="10.500" rx="2"/>'),
           icon('<circle cx="11" cy="11" r="7.500"/><circle cx="11" cy="11" r="2"/>'),
           icon('<rect x="6.500" y="3.500" width="9" height="15" rx="2"/><path d="M10 16H12"/>')]
    return dict(zip(drives(), art))


INDEX = """[Icon Theme]
Name={name}
Comment=AR OS icons
Inherits={inherits},hicolor
Example=folder
FollowsColorScheme=true
Directories=apps,places,mimetypes,devices,status,devices/22,symbols/actions,symbols/status,symbols/places,{tiles}
ScaledDirectories={scaled}

""" + "".join(f"[{d}]\nSize=64\nMinSize={m}\nMaxSize=1024\nType=Scalable\nContext={c}\n\n" for d, m, c in (
    ("apps", 16, "Applications"), ("places", 24, "Places"), ("mimetypes", 32, "MimeTypes"), ("devices", 32, "Devices"), ("status", 32, "Status"))) + "[devices/22]\nSize=22\nMinSize=8\nMaxSize=31\nType=Scalable\nContext=Devices\n\n" + "".join(
    f"[symbols/{d}]\nSize=22\nMinSize=8\nMaxSize=1024\nType=Scalable\nContext={c}\n\n" for d, c in (("actions", "Actions"), ("status", "Status"))) + "[symbols/places]\nSize=16\nMinSize=8\nMaxSize=23\nType=Scalable\nContext=Places\n\n"

# On a sharp screen KDE asks for "16 pixels, twice as dense". Without an answer it takes the picture for 32, so the small
# line symbols would turn into coloured folders there. The same files answer for both.
SHARP = [(f"{d}@{k}x", d, k, lo, hi, c) for k in (2, 3) for d, lo, hi, c in (
    ("apps", 16, 1024, "Applications"), ("symbols/places", 8, 23, "Places"), ("devices/22", 8, 31, "Devices"), ("symbols/status", 8, 31, "Status"))]
TILE_SIZES = (32, 48, 64, 128, 256)                            # filled by ar-icon-tiles


def write(root, names, svg):
    first, *alias = names.split()
    for n in (first, *alias):
        (root / f"{n}.svg").unlink(missing_ok=True)
    (root / f"{first}.svg").write_text(svg)
    for a in alias:
        (root / f"{a}.svg").symlink_to(f"{first}.svg")


def main(out):
    start = "ar-os-symbolic start-here start-here-kde start-here-symbolic start-here-kde-symbolic"
    for name, title, inherits, ink, accent in (("AR", "AR", "breeze", "#1C1D20", LIGHT["accent"]), ("AR-Dark", "AR Dark", "breeze-dark", "#F2F2F4", DARK["accent"])):
        root = out / name
        for d in ("apps", "places", "mimetypes", "status", "devices/22"):
            (root / d).mkdir(parents=True, exist_ok=True)
        tiles = "".join(f"[tiles/{z}]\nSize={z}\nType=Scalable\nMinSize={lo}\nMaxSize={z if z < 256 else 1024}\nContext=Applications\n\n"
                        for z, lo in zip(TILE_SIZES, (16, 33, 49, 65, 129)))
        (root / "index.theme").write_text(INDEX.format(name=title, inherits=inherits, tiles=",".join(f"tiles/{z}" for z in TILE_SIZES), scaled=",".join(x[0] for x in SHARP)) + tiles + "".join(
            f"[{at}]\nSize=22\nScale={k}\nType=Scalable\nMinSize={lo}\nMaxSize={hi}\nContext={c}\n\n" for at, _, k, lo, hi, c in SHARP))
        for names, draw in SYSTEM.items():
            write(root / "apps", names, draw())
        for names, svg in settings.pages().items():
            write(root / "apps", names, svg)
        write(root / "apps", start, logo_mono(ink))
        write(root / "apps", "ar-controls-symbolic", controls_mono(ink))
        for group, icons in (("places", folders()), ("mimetypes", documents()), ("devices", drives()), ("status", dialogs()), ("devices/22", small_drives(accent))):
            for names, svg in icons.items():
                write(root / group, names, svg)
        symbols.write(root, ink, accent)
        for names, svg in small_drives(ink, "Text").items():             # the menu bar asks for these: a disc there is no place to go
            write(root / "symbols/status", " ".join(f"{n}-symbolic" for n in names.split()), svg)
        link_file_types(root / "mimetypes")
        for at, d, *_ in SHARP:
            if not (root / at).is_symlink():
                (root / at).symlink_to(Path(d).name)
        if name == "AR":
            (root / "tiles").mkdir(exist_ok=True)
        elif not (root / "tiles").is_symlink():
            (root / "tiles").symlink_to("../AR/tiles")
        write(root / "places", "user-trash trash-empty", trash(False))
        write(root / "places", "user-trash-full trash-full", trash(True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
