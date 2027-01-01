# SPDX-License-Identifier: GPL-3.0-or-later
"""Line symbols for toolbars, menus and the menu bar: one weight, round ends, in the text colour.

Drawn on a 22 pixel grid. Names follow the freedesktop icon names, so every program finds them.
"""
from art import NS

W = 1.45


def l(d, w=W, o=1):
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' + (f' opacity="{o}"' if o != 1 else "") + "/>"


def f(d, o=1):
    return f'<path d="{d}" fill="currentColor" fill-rule="evenodd"' + (f' opacity="{o}"' if o != 1 else "") + "/>"


def r(x, y, w, h, q):
    return f"M{x+q} {y}H{x+w-q}A{q} {q} 0 0 1 {x+w} {y+q}V{y+h-q}A{q} {q} 0 0 1 {x+w-q} {y+h}H{x+q}A{q} {q} 0 0 1 {x} {y+h-q}V{y+q}A{q} {q} 0 0 1 {x+q} {y}Z"


def c(x, y, q):
    return f"M{x-q} {y}A{q} {q} 0 1 1 {x+q} {y}A{q} {q} 0 1 1 {x-q} {y}Z"


def dot(x, y, q=1.1):
    return f(c(x, y, q))


def art(body, col, role="Text"):
    return (f'<svg {NS} viewBox="0 0 22 22" width="22" height="22"><style id="current-color-scheme" type="text/css">.ColorScheme-{role}{{color:{col};}}</style>'
            f'<g class="ColorScheme-{role}">{body}</g></svg>')


CROSS, PLUS, MINUS = "M6 6L16 16M16 6L6 16", "M11 4.500V17.500M4.500 11H17.500", "M4.500 11H17.500"
DOC = l("M6 2.800H12L16.800 7.600V17.200A2 2 0 0 1 14.800 19.200H7.200A2 2 0 0 1 5.200 17.200V4.800A2 2 0 0 1 7.200 2.800M12 2.800V6.100A1.500 1.500 0 0 0 13.500 7.600H16.800")
FOLDER = l("M2.800 7V5.500A1.800 1.800 0 0 1 4.600 3.700H8.100L10.200 5.800H17.400A1.800 1.800 0 0 1 19.200 7.600V16A1.800 1.800 0 0 1 17.400 17.800H4.600A1.800 1.800 0 0 1 2.800 16V7M2.800 8.800H19.200")
RING = l(c(11, 11, 8.200))
LENS = l(c(9.600, 9.600, 6.100)) + l("M14.200 14.200L18.600 18.600", 1.700)
PEN = l("M4 18L4.900 14.200L14.600 4.500A1.900 1.900 0 0 1 17.500 7.400L7.800 17.100ZM12.800 6.300L15.700 9.200")
TRASH = l("M3.800 5.800H18.200M8.200 5.600V4.300A1.300 1.300 0 0 1 9.500 3H12.500A1.300 1.300 0 0 1 13.800 4.300V5.600M5.300 5.900L6.100 17.300A1.900 1.900 0 0 0 8 19H14A1.900 1.900 0 0 0 15.900 17.300L16.700 5.900M9 9.200L9.300 15.600M13 9.200L12.700 15.600")
GEAR = l("M9.600 3H12.400L12.900 5.300L14.700 6.300L16.900 5.500L18.300 7.900L16.600 9.500V12.500L18.300 14.100L16.900 16.500L14.700 15.700L12.900 16.700L12.400 19H9.600L9.100 16.700L7.300 15.700L5.100 16.500L3.700 14.100L5.400 12.500V9.500L3.700 7.900L5.100 5.500L7.300 6.300L9.100 5.300Z") + l(c(11, 11, 2.700))
SPEAKER = f("M3 8.800A1 1 0 0 1 4 7.800H6.100L9.700 4.700A.9.9 0 0 1 11.200 5.400V16.600A.9.9 0 0 1 9.700 17.300L6.100 14.200H4A1 1 0 0 1 3 13.200Z")
WAVES = ("M13.600 8.600A3.400 3.400 0 0 1 13.600 13.400", "M15.700 6.500A6.400 6.400 0 0 1 15.700 15.500", "M17.800 4.400A9.300 9.300 0 0 1 17.800 17.600")
SCREEN = l(r(2.800, 4, 16.400, 11, 2)) + l("M11 15V18M7.500 18.300H14.500")
WINDOW = l(r(2.800, 4, 16.400, 14, 2.500))
CLOCK = RING + l("M11 6.200V11L14 13")
SHIELD = l("M11 2.700L17.800 5.200V10.500C17.800 14.700 15 17.700 11 19.300C7 17.700 4.200 14.700 4.200 10.500V5.200Z")
LOCK = l(r(4.800, 9.600, 12.400, 9, 2)) + l("M7.500 9.400V6.800A3.500 3.500 0 0 1 14.500 6.800V9.400")
BELL = l("M5.200 15.200C6.500 13.700 6.600 12.300 6.600 9.300A4.400 4.400 0 0 1 15.400 9.300C15.400 12.300 15.500 13.700 16.800 15.200ZM9.300 18A1.900 1.900 0 0 0 12.700 18")
MOON = "M17.800 13.200A7.500 7.500 0 0 1 8.800 4.200A7.500 7.500 0 1 0 17.800 13.200Z"
SUN = l(c(11, 11, 3.600)) + l("M11 2.600V4.300M11 17.700V19.400M2.600 11H4.300M17.700 11H19.400M5.100 5.100L6.300 6.300M15.700 15.700L16.900 16.900M5.100 16.900L6.300 15.700M15.700 6.300L16.900 5.100")
BOLT = "M12.300 2.600L5.400 12.100H10.300L9.300 19.400L16.600 9.700H11.600Z"
PICTURE = l(r(2.800, 4, 16.400, 14, 2.500)) + l("M3.200 15.500L7.700 10.800L11.300 14.400L13.600 12.300L18.800 16.800") + dot(14, 8.100, 1.400)
CLIP = l("M7.800 4.300H6.600A2 2 0 0 0 4.600 6.300V17.200A2 2 0 0 0 6.600 19.200H15.400A2 2 0 0 0 17.400 17.200V6.300A2 2 0 0 0 15.400 4.300H14.200") + l(r(7.800, 2.700, 6.400, 3.300, 1.300))
BLUE = l("M6.300 7L15.300 15L11 19V3L15.300 7L6.300 15")
PLUG = l("M7.700 3V7M14.300 3V7M5.500 7H16.500V10.500A5.500 5.500 0 0 1 5.500 10.500ZM11 16V19.500")
GLOBE = RING + l("M2.800 11H19.200M11 2.800C6.800 7.500 6.800 14.500 11 19.200M11 2.800C15.200 7.500 15.200 14.500 11 19.200", 1.200)
CAMERA = l("M7.200 6L8.300 4.300H13.700L14.800 6H17.200A2 2 0 0 1 19.200 8V15.700A2 2 0 0 1 17.200 17.700H4.800A2 2 0 0 1 2.800 15.700V8A2 2 0 0 1 4.800 6Z") + l(c(11, 11.700, 3.200))
VIDEO = l(r(2.500, 5.800, 11.300, 10.400, 2.300)) + l("M13.800 10L19.300 7V15L13.800 12Z")
MIC = l(r(8.200, 2.700, 5.600, 10, 2.800)) + l("M5.500 10.200A5.500 5.500 0 0 0 16.500 10.200M11 15.900V19.200M8.200 19.200H13.800")
SLASH = l("M4 4L18 18", 1.700)
EYE = l("M2.300 11C5.500 5.800 16.500 5.800 19.700 11C16.500 16.200 5.500 16.200 2.300 11Z") + l(c(11, 11, 2.600))
KEYS = l(r(2.300, 5.800, 17.400, 10.400, 2)) + "".join(dot(x, 9, .8) for x in (5.500, 8.250, 11, 13.750, 16.500)) + l("M7.500 13H14.500")
MOUSE = l(r(6.200, 2.800, 9.600, 16.400, 4.800)) + l("M11 6V9")
SAVE = l("M11 3V13.500M7 9.700L11 13.700L15 9.700M3.500 13.500V16.700A2 2 0 0 0 5.500 18.700H16.500A2 2 0 0 0 18.500 16.700V13.500")
SHARE = l("M11 13V2.900M7.500 6.100L11 2.700L14.500 6.100M7.500 9H6.300A1.800 1.800 0 0 0 4.500 10.800V17.200A1.800 1.800 0 0 0 6.300 19H15.700A1.800 1.800 0 0 0 17.500 17.200V10.800A1.800 1.800 0 0 0 15.700 9H14.500")
PLAY = "M6.300 4.700A1.300 1.300 0 0 1 8.300 3.600L17.800 9.900A1.300 1.300 0 0 1 17.800 12.100L8.300 18.400A1.300 1.300 0 0 1 6.300 17.300Z"
STAR = "M11 3L13.400 8.200L19 8.900L14.900 12.800L16 18.400L11 15.600L6 18.400L7.100 12.800L3 8.900L8.600 8.200Z"
LINK = l("M9.300 12.700A3.700 3.700 0 0 0 14.600 12.700L17.600 9.700A3.700 3.700 0 0 0 12.300 4.400L11.300 5.400M12.700 9.300A3.700 3.700 0 0 0 7.400 9.300L4.400 12.300A3.700 3.700 0 0 0 9.700 17.600L10.700 16.600")


def plus_at(x=16.200, y=16.200):
    return l(f"M{x} {y-2.800}V{y+2.800}M{x-2.800} {y}H{x+2.800}")


def turn(back=True):
    d = "M7.500 4L3.700 7.800L7.500 11.600M4.200 7.800H12.800A5 5 0 0 1 12.800 17.800H8"
    return l(d) if back else f'<g transform="matrix(-1 0 0 1 22 0)">{l(d)}</g>'


def spin(sense=1):
    g = l("M17.800 8A7.600 7.600 0 1 0 18.600 11.400M18.300 3.700V8.200H13.800")
    return g if sense == 1 else f'<g transform="matrix(-1 0 0 1 22 0)">{g}</g>'


def rows(*w):
    return "".join(l(f"M4 {y}H{4 + n}") for y, n in zip((5.500, 9.170, 12.830, 16.500) if len(w) == 4 else (6, 11, 16), w))


def actions():
    chevron = {"left": "M13.500 4.500L7 11L13.500 17.500", "right": "M8.500 4.500L15 11L8.500 17.500", "up": "M4.500 13.500L11 7L17.500 13.500", "down": "M4.500 8.500L11 15L17.500 8.500"}
    small = {"left": "M12.700 7L8.700 11L12.700 15", "right": "M9.300 7L13.300 11L9.300 15", "up": "M7 12.700L11 8.700L15 12.700", "down": "M7 9.300L11 13.300L15 9.300"}
    split = lambda d: WINDOW + l(d)
    align = lambda a: "".join(l(f"M{ {'left': 4, 'center': 11 - n / 2, 'right': 18 - n}[a]} {y}h{n}") for y, n in zip((5.500, 9.170, 12.830, 16.500), (14, 9, 14, 7)))
    num = lambda *d: LENS + l("".join(d), 1.300)
    return {
        # Moving around
        "go-previous go-previous-view draw-arrow-back": l(chevron["left"], 1.7), "go-next go-next-view draw-arrow-forward": l(chevron["right"], 1.7),
        "go-up": l(chevron["up"], 1.7), "go-down": l(chevron["down"], 1.7),
        "arrow-left pan-start": l(small["left"]), "arrow-right pan-end": l(small["right"]), "arrow-up pan-up collapse": l(small["up"]), "arrow-down pan-down expand": l(small["down"]),
        "arrow-up-double": l("M7 10.500L11 6.500L15 10.500M7 15.500L11 11.500L15 15.500"), "arrow-down-double": l("M7 6.500L11 10.500L15 6.500M7 11.500L11 15.500L15 11.500"),
        "arrow-left-double": l("M10.500 7L6.500 11L10.500 15M15.500 7L11.500 11L15.500 15"), "arrow-right-double": l("M6.500 7L10.500 11L6.500 15M11.500 7L15.500 11L11.500 15"),
        "go-top go-first": l("M4.500 4H17.500M5.500 13L11 7.500L16.500 13M11 8V18.500"), "go-bottom go-last": l("M4.500 18H17.500M5.500 9L11 14.500L16.500 9M11 14V3.500"),
        "go-first-view go-first-view-page go-first-page": l("M5 5V17M15.500 5L9.500 11L15.500 17"), "go-last-view go-last-view-page go-last-page": l("M17 5V17M6.500 5L12.500 11L6.500 17"),
        "go-next-view-page go-next-page go-down-search": l(chevron["down"]), "go-previous-view-page go-previous-page go-up-search": l(chevron["up"]),
        "go-home": l("M3.300 10.400L11 3.600L18.700 10.400M5.300 9V17A1.500 1.500 0 0 0 6.800 18.500H15.200A1.500 1.500 0 0 0 16.700 17V9M9 18.300V13.800A1 1 0 0 1 10 12.800H12A1 1 0 0 1 13 13.800V18.300"),
        "go-jump go-jump-definition": l("M4 11H17.500M12.500 6L17.500 11L12.500 16"), "go-jump-today": l(r(3.500, 4.500, 15, 14, 2.500)) + l("M3.800 8.700H18.200M7.300 2.800V5.500M14.700 2.800V5.500") + dot(11, 13.500, 2),
        # The groups of the start menu
        "applications-graphics": PEN, "applications-internet applications-network": GLOBE, "applications-multimedia": l(PLAY), "applications-office": DOC,
        "applications-system preferences-system-group": GEAR, "applications-development": l("M7.500 6L2.800 11L7.500 16M14.500 6L19.200 11L14.500 16M12.500 4.500L9.500 17.500"),
        "applications-utilities applications-accessories": l(r(2.800, 7, 16.400, 11.500, 2.200)) + l("M7.500 6.800V5.300A1.800 1.800 0 0 1 9.300 3.500H12.700A1.800 1.800 0 0 1 14.500 5.300V6.800M3 12H19M8.500 10.500V13.500M13.500 10.500V13.500"),
        "applications-games": l(r(2.500, 6, 17, 10.500, 5)) + l("M7.500 9V13.500M5.250 11.250H9.750") + dot(13.500, 12.500) + dot(16, 10),
        "applications-education applications-science": l("M5 18.500H17L12.800 10V3.500H9.200V10ZM7.800 3.500H14.200M7.200 14.500H14.800"),
        "preferences-desktop-accessibility": RING + dot(11, 6.900, 1.250) + l("M6.900 9.500L11 10.200L15.100 9.500M11 10.200V12.800M8.800 16.300L11 12.800L13.200 16.300", 1.300),
        # Files
        "document-new": DOC + l("M11 10.300V15.700M8.300 13H13.700"), "document-open document-open-folder": FOLDER, "folder-new folder-add": FOLDER + l("M11 10.700V15.700M8.500 13.200H13.500"),
        "document-open-recent-symbolic view-history edit-history": CLOCK, "document-save": SAVE, "document-save-as document-save-all document-export archive-extract": SAVE + dot(18.300, 5, 1.500),
        "document-import archive-insert": l("M11 13.500V3M7 6.800L11 2.800L15 6.800M3.500 13.500V16.700A2 2 0 0 0 5.500 18.700H16.500A2 2 0 0 0 18.500 16.700V13.500"), "document-share emblem-shared": SHARE,
        "document-close": DOC + l("M8.900 11L13.100 15.200M13.100 11L8.900 15.200"), "document-edit edit-entry story-editor editor edit-rename": PEN, "document-properties configure-symbolic-info": RING + l("M11 10V15.500") + dot(11, 6.900),
        "document-preview view-preview document-print-preview document-preview-archive": EYE, "document-print printer": l("M6.500 7.500V3H15.500V7.500M6.500 15.500H4.800A2 2 0 0 1 2.800 13.500V9.500A2 2 0 0 1 4.800 7.500H17.200A2 2 0 0 1 19.200 9.500V13.500A2 2 0 0 1 17.200 15.500H15.500M6.500 12.500H15.500V19H6.500Z") + dot(16, 10, .9),
        "document-revert edit-reset": spin(-1), "document-swap swap-panels exchange-positions": l("M3.500 7.500H18M14.500 4L18 7.500L14.500 11M18.500 14.500H4M7.500 11L4 14.500L7.500 18"),
        "document-multiple edit-copy": l(r(7.300, 7.300, 11.700, 11.700, 2.300)) + l("M4.800 14.700A1.800 1.800 0 0 1 3 12.900V5.300A2.300 2.300 0 0 1 5.300 3H12.900A1.800 1.800 0 0 1 14.700 4.800"), "edit-duplicate tab-duplicate": l(r(7.300, 7.300, 11.700, 11.700, 2.300)) + l("M4.800 14.700A1.800 1.800 0 0 1 3 12.900V5.300A2.300 2.300 0 0 1 5.300 3H12.900A1.800 1.800 0 0 1 14.700 4.800M13.150 10.500V15.800M10.500 13.150H15.800", 1.350),
        "edit-copy-path edit-link insert-link link": LINK, "archive-remove": FOLDER + l("M8.500 13.200H13.500"), "folder-open": FOLDER,
        # Editing
        "edit-cut": l(c(6, 16, 2.500)) + l(c(16, 16, 2.500)) + l("M7.500 14L15.500 3M14.500 14L6.500 3"), "edit-paste": CLIP, "edit-delete edit-delete-remove edit-clear-history": TRASH,
        "edit-undo": turn(), "edit-redo": turn(False), "edit-find search edit-find-symbolic system-search": LENS, "edit-find-replace": l(c(8.600, 8.600, 5)) + l("M12.400 12.400L14.500 14.500") + l("M13 19L13.600 16.700L17.700 12.600L19.400 14.300L15.300 18.400Z", 1.200),
        "edit-clear edit-clear-all edit-clear-locationbar-rtl edit-clear-locationbar-ltr": f(c(11, 11, 8) + "M8.100 7L11 9.900L13.900 7L15 8.100L12.100 11L15 13.900L13.900 15L11 12.100L8.100 15L7 13.900L9.900 11L7 8.100Z", .75),
        "edit-select-all edit-select": l("M3.500 6V5A1.500 1.500 0 0 1 5 3.500H6M9 3.500H13M16 3.500H17A1.500 1.500 0 0 1 18.500 5V6M18.500 9V13M18.500 16V17A1.500 1.500 0 0 1 17 18.500H16M13 18.500H9M6 18.500H5A1.500 1.500 0 0 1 3.500 17V16M3.500 13V9") + l("M7.500 11.200L10 13.700L14.500 8.300"),
        "edit-select-none edit-none edit-select-invert select-rectangular": l("M3.500 6V5A1.500 1.500 0 0 1 5 3.500H6M9 3.500H13M16 3.500H17A1.500 1.500 0 0 1 18.500 5V6M18.500 9V13M18.500 16V17A1.500 1.500 0 0 1 17 18.500H16M13 18.500H9M6 18.500H5A1.500 1.500 0 0 1 3.500 17V16M3.500 13V9"),
        "edit-move transform-move transform-browse": l("M11 2.800V19.200M2.800 11H19.200M8.600 5.200L11 2.800L13.400 5.200M8.600 16.800L11 19.200L13.400 16.800M5.200 8.600L2.800 11L5.200 13.400M16.800 8.600L19.200 11L16.800 13.400"),
        "edit-comment irc-voice": l("M4.800 4H17.200A2 2 0 0 1 19.200 6V13A2 2 0 0 1 17.200 15H10.500L6.500 18.500V15H4.800A2 2 0 0 1 2.800 13V6A2 2 0 0 1 4.800 4Z"), "edit-image": PICTURE,
        "list-add add tab-new": l(PLUS), "list-remove remove": l(MINUS), "view-filter filter filter-symbolic": l("M3.500 6H18.500M6.500 11H15.500M9.500 16H12.500"), "view-sort view-sort-ascending": l("M6.500 4V18M3.500 7L6.500 4L9.500 7M15.500 18V4M12.500 15L15.500 18L18.500 15"), "view-sort-descending": l("M6.500 4V18M3.500 15L6.500 18L9.500 15M15.500 18V4M12.500 7L15.500 4L18.500 7"),
        # Showing
        "view-list-icons view-grid view-app-grid": "".join(l(r(x, y, 6, 6, 1.600)) for x in (3.500, 12.500) for y in (3.500, 12.500)), "view-list-details view-list-text": "".join(dot(4.500, y) + l(f"M8 {y}H18.500") for y in (5.500, 11, 16.500)),
        "view-list-tree": dot(4.500, 5.500) + l("M8 5.500H18.500M11.500 11H18.500M11.500 16.500H18.500") + dot(8, 11) + dot(8, 16.500), "view-list-compact view-compact": "".join(l(f"M{x} {y}H{x+5.500}") for x in (3.500, 13) for y in (5.500, 11, 16.500)), "view-group": l(r(3.500, 3.500, 15, 6, 1.600)) + l(r(3.500, 12.500, 15, 6, 1.600)),
        "view-choose": "".join(l(r(x, y, 6, 6, 1.600)) for x in (3.500, 12.500) for y in (3.500, 12.500)), "view-hidden hint view-private": EYE + l("M4 18L18 4"), "view-visible": EYE, "view-refresh reload": spin(), "view-restore view-fullscreen-exit": l("M8.500 3.500V8.500H3.500M13.500 3.500V8.500H18.500M8.500 18.500V13.500H3.500M13.500 18.500V13.500H18.500"),
        "view-fullscreen": l("M8 3.500H3.500V8M14 3.500H18.500V8M8 18.500H3.500V14M14 18.500H18.500V14"), "view-split-left-right": split("M11 4V18"), "view-split-top-bottom": split("M2.800 11H19.200"), "view-close": split("M8.500 8.500L13.500 13.500M13.500 8.500L8.500 13.500"),
        "view-sidetree sidebar-show sidebar-expand-left view-left-close sidebar-collapse-left": split("M8.500 4V18M4.800 7.200H6.500M4.800 9.900H6.500"), "sidebar-expand-right view-right-close sidebar-collapse-right": split("M13.500 4V18M15.500 7.200H17.200M15.500 9.900H17.200"),
        "view-calendar view-calendar-day view-calendar-month view-calendar-week office-calendar": l(r(3.500, 4.500, 15, 14, 2.500)) + l("M3.800 8.700H18.200M7.300 2.800V5.500M14.700 2.800V5.500"), "view-pin window-pin": l("M8 3H14L13.500 9L16.500 12.500H5.500L8.500 9ZM11 12.500V19"),
        "view-more view-more-horizontal overflow-menu": "".join(dot(x, 11, 1.500) for x in (5, 11, 17)), "application-menu show-menu open-menu": l("M4 6H18M4 11H18M4 16H18"), "zoom-in": num("M9.600 6.900V12.300M6.900 9.600H12.300"), "zoom-out": num("M6.900 9.600H12.300"), "zoom-original zoom": num("M8.400 7.600L9.800 6.800V12.400"),
        "zoom-fit-best zoom-fit-page page-zoom": l("M8 3.500H3.500V8M14 3.500H18.500V8M8 18.500H3.500V14M14 18.500H18.500V14") + l(r(7.200, 7.200, 7.600, 7.600, 1.200), 1.250), "zoom-fit-width": l("M3.500 4.500V17.500M18.500 4.500V17.500M6.500 11H15.500M9 8.500L6.500 11L9 13.500M13 8.500L15.500 11L13 13.500"), "zoom-fit-height": l("M4.500 3.500H17.500M4.500 18.500H17.500M11 6.500V15.500M8.500 9L11 6.500L13.500 9M8.500 13L11 15.500L13.500 13"),
        # Programs and windows
        "configure settings-configure configure-toolbars configure-shortcuts preferences-other preferences-configure": l("M3.500 7H9.500M15 7H18.500M3.500 15H7M12.500 15H18.500") + l(c(12.250, 7, 2.600)) + l(c(9.750, 15, 2.600)), "application-exit system-log-out": l("M9 3.500H5.800A2 2 0 0 0 3.800 5.500V16.500A2 2 0 0 0 5.800 18.500H9M9 11H18.500M14.700 7.200L18.500 11L14.700 14.800"),
        "window-close dialog-close tab-close": l(CROSS, 1.600), "dialog-cancel process-stop": RING + l("M7.800 7.800L14.200 14.200M14.200 7.800L7.800 14.200"), "window-new": WINDOW + l("M11 8V14M8 11H14"), "window-minimize": l("M5 11H17"), "window-maximize": l(r(5, 5, 12, 12, 2)), "window-restore": l(r(4.500, 7.500, 10, 10, 2)) + l("M8 4.500H15.500A2 2 0 0 1 17.500 6.500V14"),
        "window-duplicate tab-detach window": WINDOW + l("M2.800 8.300H19.200"), "tab-close-other": l(CROSS, 1.600), "dialog-ok dialog-ok-apply checkmark emblem-ok": l("M4.500 11.500L9 16L17.500 6.500", 1.700), "system-run utilities-terminal": WINDOW + l("M6.500 8L9.500 11L6.500 14M11.500 14.300H15.500"),
        "system-shutdown": l("M11 3V10.500M6.400 5.800A7.300 7.300 0 1 0 15.600 5.800", 1.600), "system-reboot": spin(), "system-suspend system-suspend-hibernate": l(MOON), "system-lock-screen object-locked emblem-locked": LOCK, "object-unlocked": l(r(4.800, 9.600, 12.400, 9, 2)) + l("M7.500 9.400V6.800A3.500 3.500 0 0 1 14.300 5.700"), "system-switch-user user-identity im-user system-users": l(c(11, 7.300, 3.600)) + l("M4 18.500C4.300 14.900 7 13 11 13S17.700 14.900 18 18.500"),
        "help-contents help-about help-contextual help-hint": RING + l("M8.500 8.600A2.500 2.500 0 1 1 12.200 10.700C11.300 11.200 11 11.700 11 12.700") + dot(11, 15.600, 1), "help-donate help-donate-ars help-donate-eur help-donate-usd emblem-favorite": l("M11 18.500C5 14.500 2.800 11.500 2.800 8.300A4.300 4.300 0 0 1 11 6.700A4.300 4.300 0 0 1 19.200 8.300C19.200 11.500 17 14.500 11 18.500Z"), "tools-report-bug": l("M7.500 8.500H14.500V13.500A3.500 3.500 0 0 1 7.500 13.500ZM8.500 8.300A2.500 2.500 0 0 1 13.500 8.300M7.300 11H3.500M14.700 11H18.500M7.500 14.500L4.500 17M14.500 14.500L17.500 17M7.300 8.500L5 6M14.700 8.500L17 6M11 9V17"),
        "bookmark-new bookmarks bookmarks-organize": l("M6 3H16V18.500L11 14.700L6 18.500Z"), "bookmark-remove": l("M6 3H16V18.500L11 14.700L6 18.500Z") + l("M8.700 8.500H13.300"), "rating starred": f(STAR), "rating-unrated non-starred": l(STAR), "tag mail-tagged": l("M3.500 4.500A1 1 0 0 1 4.500 3.500H10.500L18.300 11.300A1.800 1.800 0 0 1 18.300 13.800L13.800 18.300A1.800 1.800 0 0 1 11.300 18.300L3.500 10.500Z") + dot(7.300, 7.300, 1.200), "mail-send mail-message-new": l("M3 10.300L19 3.500L13.500 19L10.500 12.500ZM10.500 12.500L19 3.500"), "mail-attachment": l("M17.500 10L10.300 17.200A3.900 3.900 0 0 1 4.800 11.700L12.300 4.200A2.600 2.600 0 0 1 16 7.900L8.700 15.200A1.300 1.300 0 0 1 6.900 13.400L13.500 6.800"),
        # Play
        "media-playback-start media-playback-playing": f(PLAY), "media-playback-pause media-playback-paused": f(r(5.500, 4, 4, 14, 1.200) + r(12.500, 4, 4, 14, 1.200)), "media-playback-stop media-playback-stopped": f(r(5, 5, 12, 12, 2)), "media-record": f(c(11, 11, 6.500)), "media-skip-forward": f("M4 5.900A1 1 0 0 1 5.600 5.100L13 10.200V5.500H15.500V16.500H13V11.800L5.600 16.900A1 1 0 0 1 4 16.100Z"), "media-skip-backward": f("M18 5.900A1 1 0 0 0 16.400 5.100L9 10.200V5.500H6.500V16.500H9V11.800L16.400 16.900A1 1 0 0 0 18 16.100Z"),
        "media-seek-forward": f("M3 6.400A1 1 0 0 1 4.600 5.600L11 10.300V6.400A1 1 0 0 1 12.600 5.600L18.800 10.200A1 1 0 0 1 18.800 11.800L12.600 16.400A1 1 0 0 1 11 15.600V11.700L4.600 16.400A1 1 0 0 1 3 15.600Z"), "media-seek-backward": f("M19 6.400A1 1 0 0 0 17.400 5.600L11 10.300V6.400A1 1 0 0 0 9.400 5.600L3.200 10.200A1 1 0 0 0 3.200 11.800L9.400 16.400A1 1 0 0 0 11 15.600V11.700L17.400 16.400A1 1 0 0 0 19 15.600Z"), "media-eject": f("M11 4.500L18 12.500H4Z") + f(r(4, 14.800, 14, 2.200, .8)), "media-mount": f("M11 12.500L4 4.500H18Z") + f(r(4, 14.800, 14, 2.200, .8)),
        "media-playlist-repeat": l("M4 10V8.500A3 3 0 0 1 7 5.500H17.500M15 3L17.500 5.500L15 8M18 12V13.500A3 3 0 0 1 15 16.500H4.500M7 14L4.500 16.500L7 19"), "media-playlist-shuffle": l("M3.500 6.500H6C10.500 6.500 11.500 15.500 16 15.500H18.500M3.500 15.500H6C7.800 15.500 9 14 10 12.300M12 9.700C13 8 14.200 6.500 16 6.500H18.500M16.300 4L18.800 6.500L16.300 9M16.300 13L18.800 15.500L16.300 18"), "view-media-playlist media-playlist-append view-playlist": l("M3.500 5.500H18.500M3.500 10.500H11M3.500 15.500H9") + f("M13.500 11.500L19 15L13.500 18.500Z"), "add-subtitle": WINDOW + l("M6 11H10M13 11H16M6 14.300H13M15.500 14.300H16"),
        # Pictures and drawing
        "object-rotate-left": spin(-1), "object-rotate-right": spin(), "object-flip-horizontal": l("M11 3V19M8 6L3 16H8ZM14 6L19 16H14Z"), "object-flip-vertical": l("M3 11H19M6 8L16 3V8ZM6 14L16 19V14Z"), "transform-crop transform-crop-and-resize": l("M6.500 2.800V15.500H19.200M2.800 6.500H15.500V19.200"), "transform-scale": l(r(3.500, 9, 9.500, 9.500, 1.500)) + l("M12 3.500H18.500V10M18 4L13 9"),
        "draw-arrow": l("M4.500 17.500L17 5M9.500 4.700H17.300V12.500"), "draw-ellipse": RING, "draw-rectangle": l(r(3, 5, 16, 12, 1.500)), "draw-line": l("M4.500 17.500L17.500 4.500"), "draw-polyline": l("M3.500 16L8.500 6L13 13L18.500 5"), "draw-freehand draw-brush": l("M3.500 14C5 6 9 6 8.500 11S10 18 13 12S17 5 18.500 8.500"), "draw-highlight format-text-color fill-color format-fill-color": l("M7.500 12.500L13.500 4.500A1.500 1.500 0 0 1 15.800 4.200L17.300 5.500A1.500 1.500 0 0 1 17.400 7.700L10.700 15.200ZM7.500 12.500L6 16L8.500 16.500L10.700 15.200M4 19H18"), "draw-text tool-text": l("M5 6.500V4H17V6.500M11 4V18M8.500 18H13.500"), "draw-eraser draw-eraser-delete-objects": l("M4 13.500L12.500 5A1.800 1.800 0 0 1 15 5L18 8A1.800 1.800 0 0 1 18 10.500L11 17.500H8ZM8.500 9L14 14.500M11 17.500H18.500"), "draw-number": RING + l("M9.400 8.300L11.600 7V15"), "color-picker": l("M4 18L5 14.500L12 7.500L14.500 10L7.500 17ZM11 6.500L15.500 11M13.500 6L15.300 4.200A1.700 1.700 0 0 1 17.800 6.700L16 8.500"),
        "format-justify-left": align("left"), "format-justify-center": align("center"), "format-justify-right": align("right"), "format-justify-fill format-list-unordered": rows(14, 14, 14, 14), "format-text-bold": l("M6.500 4H11.500A3.300 3.300 0 0 1 11.500 10.600H6.500ZM6.500 10.600H12.500A3.700 3.700 0 0 1 12.500 18H6.500Z", 1.900), "format-text-italic": l("M9 4H15.500M6.500 18H13M12.300 4L9.700 18"), "format-text-underline": l("M6.500 3.500V9.500A4.500 4.500 0 0 0 15.500 9.500V3.500M5 18.500H17"), "format-text-strikethrough": l("M15.500 6.500C14.800 4.800 13.200 4 11 4C8.500 4 6.800 5.300 6.800 7.300C6.800 9.500 9 10.200 11 11M3.500 11H18.500M15 13C16 16 13.800 18 11 18C8.600 18 6.900 17 6.300 15"), "format-font-size-more": l("M3 17L8 4.500L13 17M4.800 13H11.200M16.500 7V12M14 9.500H19"), "format-font-size-less": l("M3 17L8 4.500L13 17M4.800 13H11.200M14 9.500H19"), "tools-check-spelling": l("M4 11L7.500 3.500L11 11M5.200 8.500H9.800M7.500 15.500L11 19L18.500 10.500"),
        "vcs-commit": l(c(11, 11, 3.500)) + l("M2.800 11H7.500M14.500 11H19.200"), "vcs-branch vcs-diff vcs-merge": l(c(6.500, 5.300, 2.100)) + l(c(6.500, 16.700, 2.100)) + l(c(15.500, 7.300, 2.100)) + l("M6.500 7.500V14.500M15.500 9.500C15.500 13 6.500 11.500 6.500 14.500"), "internet-services network-server applications-internet": GLOBE, "collapse-all": l("M4.500 11H17.500M8 3.500L11 6.500L14 3.500M8 18.500L11 15.500L14 18.500"), "expand-all": l("M4.500 11H17.500M8 6.500L11 3.500L14 6.500M8 15.500L11 18.500L14 15.500"), "inline-reply mail-reply-sender": turn(),
        "code-context code-class": l("M8 5L2.800 11L8 17M14 5L19.200 11L14 17"), "view-pages-single": l(r(6, 3, 10, 16, 1.800)), "view-pages-facing view-pages-facing-first-centered": l(r(2.800, 4.500, 7.400, 13, 1.500)) + l(r(11.800, 4.500, 7.400, 13, 1.500)), "view-pages-continuous": l("M6 2.800V7A1.500 1.500 0 0 0 7.500 8.500H14.500A1.500 1.500 0 0 0 16 7V2.800M6 19.200V14A1.500 1.500 0 0 1 7.500 12.500H14.500A1.500 1.500 0 0 1 16 14V19.200"), "view-pages-overview": "".join(l(r(x, y, 6, 6, 1.600)) for x in (3.500, 12.500) for y in (3.500, 12.500)), "view-presentation": SCREEN, "get-hot-new-stuff download": l("M11 3V14M6.500 9.700L11 14.200L15.500 9.700M4 18.500H18"), "camera-photo": CAMERA, "camera-video camera-web camera-on camera-ready video-display-camera": VIDEO, "quickopen": l(BOLT), "color-management": l("M11 3C7 8 5.500 10.500 5.500 13.300A5.500 5.500 0 0 0 16.500 13.300C16.500 10.500 15 8 11 3Z"),
    }


def status():
    out = {}
    # Wi-Fi: three arcs and a dot; what is missing stays faint
    arcs = ("M8.100 13.600A4.300 4.300 0 0 1 13.900 13.600", "M5.300 10.600A8.300 8.300 0 0 1 16.700 10.600", "M2.500 7.700A12.300 12.300 0 0 1 19.500 7.700")

    def wifi(n, extra=""):
        return f(c(11, 16.800, 1.550), 1 if n >= 0 else .3) + "".join(l(a, 1.900, 1 if i < n else .28) for i, a in enumerate(arcs)) + extra
    warn = f'{l("M18.600 12.800V16.300", 1.700)}{dot(18.600, 18.900, 1)}'
    for v, n in ((0, 0), (20, 1), (25, 1), (40, 2), (50, 2), (60, 2), (75, 3), (80, 3), (100, 3)):
        out[f"network-wireless-{v} network-wireless-{v}-locked network-wireless-connected-{v:02d}"] = wifi(n)
        out[f"network-wireless-{v}-limited"] = wifi(n, warn)
    for v, n in (("none", 0), ("weak", 1), ("ok", 2), ("good", 3), ("excellent", 3)):
        out[f"network-wireless-signal-{v}"] = wifi(n)
    out["network-wireless network-wireless-on"] = wifi(3)
    out["network-wireless-available network-wireless-acquiring network-wireless-disconnected network-unavailable"] = wifi(-1)
    out["network-wireless-off"] = wifi(-1, l("M4 4L18 18", 1.700))
    out["network-wireless-hotspot"] = l(c(11, 11, 1.700)) + l("M7.300 14.700A5.200 5.200 0 0 1 7.300 7.300M14.700 7.300A5.200 5.200 0 0 1 14.700 14.700M4.600 17.400A9 9 0 0 1 4.600 4.600M17.400 4.600A9 9 0 0 1 17.400 17.400")
    # Mobile signal
    bars = [r(x, y, 2.800, 18 - y, .9) for x, y in ((3, 13.800), (7.400, 10.800), (11.800, 7.500), (16.200, 4))]
    tech = ("", "-5g", "-edge", "-gprs", "-hsdpa", "-hspa", "-hsupa", "-lte", "-umts")
    for v, n in ((0, 0), (20, 1), (40, 2), (60, 3), (80, 4), (100, 4)):
        out[" ".join(f"network-mobile-{v}{t}{k}" for t in tech for k in ("", "-locked"))] = "".join(f(b, 1 if i < n else .28) for i, b in enumerate(bars))
    out["network-mobile-on network-mobile-available"] = "".join(f(b) for b in bars)
    out["network-mobile-off"] = "".join(f(b, .28) for b in bars)
    cable = l(r(3.500, 3.500, 15, 15, 3)) + l("M7 14.500V9.800H8.800V7.500H13.200V9.800H15V14.500Z", 1.300)
    out["network-wired network-wired-activated network-wired-activated-locked network-wired-available network-connect network-rj45-female"] = cable
    out["network-wired-activated-limited network-limited"] = cable
    out["network-wired-disconnected network-wired-unavailable network-offline network-disconnect"] = f'<g opacity=".4">{cable}</g>' + SLASH
    plane = "M11 2.500C12 2.500 12.600 3.700 12.600 5.300V8.300L19 12.300V14L12.600 12V16L14.700 17.600V19L11 18L7.300 19V17.600L9.400 16V12L3 14V12.300L9.400 8.300V5.300C9.400 3.700 10 2.500 11 2.500Z"
    out["network-flightmode-on"], out["network-flightmode-off"] = f(plane), l(plane, 1.2)
    out["network-vpn"] = SHIELD + l("M8 11L10.300 13.300L14.200 8.700")
    out["network-bluetooth network-bluetooth-activated network-bluetooth-activated-locked preferences-system-bluetooth network-wireless-bluetooth"] = BLUE
    out["network-bluetooth-inactive"] = f'<g opacity=".4">{BLUE}</g>'
    # Sound
    def sound(n):
        return SPEAKER + "".join(l(w, 1.500, 1 if i < n else .28) for i, w in enumerate(WAVES))
    for name, n in (("low", 1), ("medium", 2), ("high", 3)):
        out[f"audio-volume-{name}" + (" audio-volume-high-warning audio-volume-high-danger audio-on audio-ready player-volume" if n == 3 else "")] = sound(n)
    out["audio-volume-muted audio-off player-volume-muted"] = f'<g opacity=".55">{SPEAKER}</g>' + l("M14 8.500L19 13.500M19 8.500L14 13.500")
    for name in ("low", "medium", "high"):
        out[f"microphone-sensitivity-{name}" + (" audio-input-microphone" if name == "high" else "")] = MIC
    out["microphone-sensitivity-muted"] = MIC + SLASH
    out["audio-headphones audio-headset"] = l("M4 14V11A7 7 0 0 1 18 11V14") + f(r(3, 12.300, 4, 6.400, 1.800)) + f(r(15, 12.300, 4, 6.400, 1.800))
    out["audio-card audio-speakers"] = l(r(5, 2.800, 12, 16.400, 2.500)) + l(c(11, 13.300, 3.200)) + dot(11, 6.500, 1.300)
    # Battery
    shell = l(r(1.800, 6.200, 16.400, 9.600, 3), 1.250, .55) + f("M19.300 9.200A2.200 2.200 0 0 1 19.300 12.800Z", .55)

    def battery(p, on=False, extra=""):
        w = round(12.800 * p / 100, 2)
        full = f(r(3.600, 8, max(w, 1.800), 6, min(1.500, max(w, 1.800) / 2))) if p else ""
        if on:
            bolt = "M11.700 3.800L6 11.700H9.700L8.700 18.200L14.500 10.200H10.800Z"
            return shell + f'<g opacity=".45">{full}</g>' + f(bolt)
        return shell + full + extra
    for p in range(0, 101, 10):
        for on in (False, True):
            n = f"battery-{p:03d}" + ("-charging" if on else "")
            out[" ".join([n] + [f"{n}-profile-{k}" for k in ("balanced", "performance", "powersave")])] = battery(p, on)
    for n, p in (("full", 100), ("good", 70), ("low", 20), ("caution", 10), ("empty", 0)):
        out[f"battery-{n}"], out[f"battery-{n}-charging"] = battery(p), battery(p, True)
    out["battery-missing battery-ups"] = shell + l("M7.500 8.800L12.500 13.200M12.500 8.800L7.500 13.200", 1.3)
    out["battery-profile-powersave power-profile-power-saver-symbolic"] = l("M4.500 17.500C4.500 8 9 4.500 18 4C18.500 12 15.500 17.500 8.500 16.300M4.500 18.500C6 14 9 10.500 13 8.500")
    out["battery-profile-performance power-profile-performance-symbolic"] = l("M4.500 16.500A8 8 0 1 1 17.500 16.500M11 12.500L14.500 7.500") + dot(11, 12.700, 1.500)
    out["battery-profile-balanced power-profile-balanced-symbolic"] = l("M4.500 16.500A8 8 0 1 1 17.500 16.500M11 12.500V6.500") + dot(11, 12.700, 1.500)
    # Notices, light and the rest
    out["notifications notification-active notification-inactive preferences-desktop-notification-symbolic"] = BELL
    out["notifications-disabled notification-disabled"] = f'<g opacity=".5">{BELL}</g>' + SLASH
    out["redshift-status-on"], out["redshift-status-day weather-clear"], out["redshift-status-off"] = f(MOON), SUN, l(MOON)
    out["video-display-brightness brightness-high high-brightness input-keyboard-brightness contrast"] = SUN
    out["brightness-low low-brightness"] = l(c(11, 11, 3.200)) + "".join(dot(x, y, .9) for x, y in ((11, 4), (11, 18), (4, 11), (18, 11), (6, 6), (16, 16), (6, 16), (16, 6)))
    out["klipper"] = CLIP
    out["input-keyboard input-keyboard-virtual input-keyboard-virtual-on"], out["input-keyboard-virtual-off"] = KEYS, KEYS + SLASH
    out["input-mouse"] = MOUSE
    pad = l(r(3, 4, 16, 14, 2.300)) + l("M3.500 14H18.500M11 14V18")
    out["input-touchpad input-touchpad-on"], out["input-touchpad-off"] = pad, pad + SLASH
    out["input-gaming input-gamepad"] = l("M7 6H15C18 6 19.500 9.500 19.500 13.500C19.500 17 16.800 17 15 14.500H7C5.200 17 2.500 17 2.500 13.500C2.500 9.500 4 6 7 6ZM7.500 8.500V11.700M5.900 10.100H9.100") + dot(14, 9.200) + dot(15.800, 11)
    out["computer video-display"], out["computer-laptop"] = SCREEN, l(r(4.300, 4.500, 13.400, 9.500, 1.800)) + l("M2.300 17.300H19.700")
    out["camera-off"], out["security-high security-medium"], out["security-low"] = VIDEO + SLASH, SHIELD + l("M8 11L10.300 13.300L14.200 8.700"), SHIELD + l("M11 7V11.500") + dot(11, 14.200, 1)
    out["system-suspend-uninhibited"] = l("M4.500 8.500H15V13A4 4 0 0 1 11 17H8.500A4 4 0 0 1 4.500 13ZM15 9.800H16.500A2.200 2.200 0 0 1 16.500 14.200H15M8 3V5.500M11.500 3V5.500")
    out["system-suspend-inhibited"] = f("M4.500 8.500H15V13A4 4 0 0 1 11 17H8.500A4 4 0 0 1 4.500 13Z") + l("M15 9.800H16.500A2.200 2.200 0 0 1 16.500 14.200H15M8 3V5.500M11.500 3V5.500")
    box = l("M11 2.800L18.500 6.700V15.300L11 19.200L3.500 15.300V6.700ZM3.800 6.900L11 10.700L18.200 6.900M11 10.700V19")
    out["update-none update-low update-medium update-high system-software-update"] = box
    out["kdeconnect-tray"] = l(r(6, 2.500, 10, 17, 2.300)) + l("M10 16.800H12")
    out["state-ok emblem-success data-success"], out["state-error data-error"] = RING + l("M7.500 11.300L10 13.800L14.500 8.500"), RING + l("M11 6.500V11.800") + dot(11, 15)
    out["state-warning data-warning emblem-warning security-warning"] = l("M9.600 4.100A1.600 1.600 0 0 1 12.400 4.100L19.200 16A1.600 1.600 0 0 1 17.800 18.400H4.200A1.600 1.600 0 0 1 2.800 16ZM11 8.500V12.300") + dot(11, 15.200)
    out["state-information data-information"], out["state-pause"], out["state-sync"] = RING + l("M11 10V15.500") + dot(11, 6.900), RING + l("M9 8V14M13 8V14"), spin()
    out["state-download"] = RING + l("M11 6.500V14.500M8 11.700L11 14.700L14 11.700")
    out["power-saver power-plug ac-adapter"] = PLUG
    return out


def places():
    """What file windows show in their sidebar, in the accent colour."""
    a = actions()
    note = l("M8 16.300V5.600L17 3.700V14.400") + l(c(5.900, 16.300, 2.100)) + l(c(14.900, 14.400, 2.100))
    return {
        "user-home folder-home": a["go-home"], "user-desktop folder-desktop": l(r(2.800, 4, 16.400, 12, 2)) + l("M2.800 12.800H19.200M8 19H14"),
        "folder-documents folder-text": DOC + l("M8.300 11H13.700M8.300 14.300H12"), "folder-download folder-downloads": RING + l("M11 6.500V14.500M7.800 11.500L11 14.700L14.200 11.500"),
        "folder-pictures folder-images": PICTURE, "folder-music folder-sound": note, "folder-videos folder-video": l(r(2.800, 4, 16.400, 14, 2.500)) + l("M6.800 4V18M15.200 4V18M2.800 8.700H6.800M2.800 13.300H6.800M15.200 8.700H19.200M15.200 13.300H19.200"),
        "folder inode-directory folder-blue folder-open": FOLDER, "folder-network folder-remote network-workgroup folder-publicshare": GLOBE, "user-trash user-trash-full trash-empty trash-full": TRASH,
        "folder-recent document-open-recent folder-open-recent": CLOCK, "folder-templates": a["document-multiple edit-copy"], "folder-games": status()["input-gaming input-gamepad"], "folder-favorites folder-bookmark": l(STAR), "folder-cloud": l("M6.300 17A4 4 0 0 1 5.800 9A5.500 5.500 0 0 1 16.300 9.500A3.800 3.800 0 0 1 15.800 17Z"),
    }


def write(root, ink, accent):
    """Every symbol also answers to its -symbolic name."""
    for group, icons in (("actions", actions()), ("status", status()), ("places", places())):
        d = root / f"symbols/{group}"
        d.mkdir(parents=True, exist_ok=True)
        for names, body in icons.items():
            first, *alias = names.split()
            (d / f"{first}.svg").write_text(art(body, accent, "Accent") if group == "places" else art(body, ink))
            more = () if group == "places" else (f"{n}-symbolic" for n in (first, *alias) if not n.endswith("-symbolic"))
            for a in {*alias, *more}:
                p = d / f"{a}.svg"
                if not p.is_symlink() and not p.exists():
                    p.symlink_to(f"{first}.svg")
