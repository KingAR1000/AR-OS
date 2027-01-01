# SPDX-License-Identifier: GPL-3.0-or-later
"""Icons of the pages in System Settings: a coloured tile with one bold white sign.

They are shown at 22 px, so every line is thick and there is only one idea per sign.
"""
from art import ci, f, rr, s, tile

W = "#fff"
BLUE, SKY, NAVY = ("#4DA9FF", "#1466F0"), ("#6FD0FF", "#1E9BEA"), ("#6B7BD6", "#3B3FA8")
RED, PINK, ORANGE = ("#FF7A70", "#EE3328"), ("#FF82B2", "#EE3A78"), ("#FFB04D", "#F5810F")
GREEN, TEAL, PURPLE = ("#6EE07F", "#22AF46"), ("#5FD9D0", "#0F9DA3"), ("#C08BFF", "#8441E8")
GRAY, INK = ("#A9AFBA", "#6B717C"), ("#5A5E68", "#26282D")

wifi = s("M33 56Q64 28 95 56M45 70Q64 53 83 70", 9, W) + f(ci(64, 86, 8), W)
globe = s(ci(64, 64, 30) + "M34 64H94M64 34Q46 64 64 94M64 34Q82 64 64 94", 6.500, W)
blue = s("M46 47L82 81 64 97V31L82 47 46 81", 7.500, W)
speaker = f("M34 54H48L68 37V91L48 74H34Z", W) + s("M79 52Q87 64 79 76M89 43Q103 64 89 85", 7.500, W)
bell = f("M64 32Q84 33 84 58 84 74 93 82H35Q44 74 44 58 44 33 64 32Z", W) + f("M54 88H74Q72 98 64 98T54 88Z", W)
keys = f(rr(28, 42, 72, 44, 9), W) + "".join(f(rr(x, y, 8, 8, 2), c) for y, xs in ((50, (36, 48.500, 61, 73.500, 86)), (62, (36, 48.500, 61, 73.500, 86))) for x in xs for c in ("#7B818C",)) + f(rr(46, 74, 36, 6, 2.500), "#7B818C")
mouse = f("M64 30Q86 30 86 56V72Q86 98 64 98T42 72V56Q42 30 64 30Z", W) + s("M64 42V56", 7, "#7B818C")
pad = f(rr(31, 36, 66, 56, 9), W) + s("M31 76H97M64 76V92", 4.500, "#7B818C")
screen = f(rr(28, 34, 72, 48, 7), W) + f("M54 82H74L78 95H50Z", W)
screens = s(rr(31, 50, 48, 35, 5), 6.500, W) + f("M55 34H94Q100 34 100 40V66Q100 72 94 72H87V48Q87 42 81 42H49V40Q49 34 55 34Z", W)
finger = f("M57 40a7 7 0 0 1 14 0V60L87 64Q94 66 93 74L90 90Q88 98 80 98H64Q58 98 54 92L41 74q-3-5 2-8 5-2 9 2l5 5Z", W)
stick = f("M50 45H78Q94 45 98 66 101 86 92 88 86 89 80 78H48Q42 89 36 88 27 86 30 66 34 45 50 45Z", W) + s("M49 56V70M42 63H56", 5.500, "#7B818C") + f(ci(78, 59, 4) + ci(86, 67, 4), "#7B818C")
bolt = f("M70 28L40 70H60L55 100 88 56H67Z", W)
disk = f("M42 36H86L98 70V84Q98 92 90 92H38Q30 92 30 84V70Z", W) + s("M31 70H97", 4, "#7B818C") + f(ci(86, 81, 4), "#7B818C")
battery = s(rr(29, 47, 62, 34, 9), 6.500, W) + f(rr(37, 55, 34, 18, 3), W) + f("M96 57q6 2 6 7t-6 7Z", W)
person = f(ci(64, 49, 15), W) + f("M34 94Q34 70 64 70T94 94Z", W)
people = f(ci(52, 50, 13) + ci(83, 54, 10), W) + f("M27 92Q27 69 52 69 66 69 73 78 77 85 77 92ZM84 92Q84 78 77 71 80 69.500 83 69.500 103 69.500 103 92Z", W)
lock = s("M50 60V48a14 14 0 0 1 28 0V60", 8, W) + f(rr(39, 58, 50, 38, 8), W)
hand = f("M64 28Q78 36 94 37V62Q94 88 64 101 34 88 34 62V37Q50 36 64 28Z", W)
clock = f(ci(64, 64, 34), W) + s("M64 43V65L78 73", 7, "#4A4E57")
flag = s(ci(64, 64, 30), 6.500, W) + s("M52 82L64 46 76 82M56.500 71H71.500", 7, W)
text = s("M33 90L51 40 69 90M39.500 73H62.500", 8, W) + s(ci(82, 78, 11) + "M93 66V90", 7.500, W)
find = s(ci(58, 58, 21), 8.500, W) + s("M74 74L94 94", 10, W)
windows = f(rr(30, 36, 50, 40, 7), W, .55) + f(rr(46, 52, 54, 42, 7), W) + "".join(f(ci(54.500 + 8 * i, 60, 2.600), "#6B717C") for i in range(3))
grid = "".join(f(rr(33 + 34 * (i % 2), 33 + 34 * (i // 2), 28, 28, 7), W, 1 if i != 3 else .55) for i in range(4))
drop = f("M64 28Q92 62 92 74A28 28 0 0 1 36 74Q36 62 64 28Z", W)
picture = f(rr(29, 36, 70, 56, 8), W) + f("M35 84L54 58 68 76 76 67 93 84Z", "#36A7E8") + f(ci(80, 51, 6), "#FFB93B")
brush = f("M92 30q8 4 3 12L69 76 57 66 84 33q4-5 8-3Z", W) + f("M52 70L65 81Q62 99 34 96 46 90 42 80 43 71 52 70Z", W)
wand = s("M36 94L74 56", 11, W) + "".join(s(f"M{x} {y-r}V{y+r}M{x-r} {y}H{x+r}", 5.500, W) for x, y, r in ((86, 42, 12), (52, 40, 7), (91, 73, 7)))
arrow = f("M46 30L90 66 70 69 80 91 69 96 59 74 46 88Z", W)
printer = f("M44 32H84V48H44Z", W) + f(rr(30, 50, 68, 32, 7), W) + f(rr(44, 70, 40, 26, 3), "#7B818C") + f(rr(48, 74, 32, 18, 2), W)
phone = f(rr(45, 28, 38, 72, 9), W) + f(rr(50, 38, 28, 46, 2), "#17A79C") + f(ci(64, 92, 3), "#17A79C")
power = s("M50 41A30 30 0 1 0 78 41M64 30V62", 9, W)
gears = s(ci(64, 64, 17), 9, W) + "".join(s(p, 11, W, cap="butt") for p in ("M64 31V44M64 84V97M31 64H44M84 64H97M40.700 40.700L49.900 49.900M78.100 78.100L87.300 87.300M40.700 87.300L49.900 78.100M78.100 49.900L87.300 40.700",))
papers = f("M44 30H72L88 46V96H44Z", W) + s("M54 62H78M54 74H78M54 86H68", 5.500, "#7B818C")
proxy = s("M34 50H88M76 37L90 50 76 63M94 80H40M52 67L38 80 52 93", 8, W)
heart = s("M30 66H46L55 46 69 86 78 66H98", 8, W)
pen = f("M88 30q10 6 6 14L62 86 46 94 49 76 80 33q4-5 8-3Z", W)
loops = "".join(f"M{x - 9} {y}a9 9 0 1 1 18 0a9 9 0 1 1-18 0Z" for x in (45, 83) for y in (45, 83))
command = s(loops + "M54 45V83M74 45V83M45 54H83M45 74H83", 6.500, W)

# Pages of AR OS's own Settings app
dockbar = s(rr(28, 38, 72, 54, 8), 6.500, W) + f(rr(40, 74, 48, 11, 4), W)
gauge = s("M36 84A32 32 0 1 1 92 84", 8.500, W) + s("M64 68L80 50", 8, W) + f(ci(64, 68, 7), W)
refresh = s("M92 50A31 31 0 1 0 95 68M94 32V51H75", 8.500, W)
bulb = f("M64 27a24 24 0 0 1 14 43.500q-3 3-3 7.500H53q0-4.500-3-7.500A24 24 0 0 1 64 27Z", W) + f(rr(53, 82, 22, 6, 3) + rr(56, 91, 16, 6, 3), W)
info = s("M64 61V90", 11, W) + f(ci(64, 41, 7.500), W)
bag = f("M36 50H92L96 92Q96 98 90 98H38Q32 98 32 92Z", W) + s("M50 56V46a14 14 0 0 1 28 0V56", 6.500, W) + s("M64 62V86M52 74H76", 6, "#1E7BF0")
figure = f(ci(64, 37, 8.500), W) + s("M38 53Q64 60 90 53M64 57V70M64 70L53 96M64 70L75 96", 8.500, W)
half = s(ci(64, 64, 29), 7, W) + f("M64 35A29 29 0 0 1 64 93Z", W)
camera = f("M34 44H48L54 36H74L80 44H94Q100 44 100 50V86Q100 92 94 92H34Q28 92 28 86V50Q28 44 34 44Z", W) + s(ci(64, 67, 13), 6, "#7B818C")


def pages():
    """Icon names of the pages, with the sign that belongs to each.

    Names that menus and the tray also use, such as system-log-out, are left to Breeze: a tile looks wrong there.
    """
    table = {
        "preferences-system-network preferences-system-network-connection": (BLUE, wifi),
        "preferences-system-bluetooth": (BLUE, blue),
        "preferences-system-network-proxy": (BLUE, proxy),
        "preferences-web-browser-shortcuts": (SKY, globe),
        "preferences-desktop-locale": (SKY, flag),
        "preferences-desktop-sound preferences-desktop-multimedia": (RED, speaker),
        "preferences-desktop-notification-bell preferences-desktop-notification": (RED, bell),
        "preferences-desktop-keyboard input-keyboard-virtual": (GRAY, keys),
        "preferences-desktop-keyboard-shortcut preferences-desktop-keyboard-shortcuts": (GRAY, command),
        "preferences-desktop-mouse": (GRAY, mouse),
        "preferences-desktop-touchpad": (GRAY, pad),
        "preferences-desktop-cursors": (INK, arrow),
        "preferences-desktop-tablet": (PURPLE, pen),
        "preferences-desktop-touchscreen": (TEAL, finger),
        "preferences-desktop-gaming": (PURPLE, stick),
        "preferences-desktop-display preferences-desktop-display-randr": (BLUE, screen),
        "preferences-desktop-virtual preferences-desktop-activities preferences-system-tabbox": (NAVY, screens),
        "preferences-desktop-thunderbolt": (INK, bolt),
        "preferences-desktop-peripherals": (GRAY, printer),
        "preferences-system-disks preferences-smart-status": (GRAY, disk),
        "preferences-kde-connect": (TEAL, phone),
        "battery preferences-system-power-management": (GREEN, battery),
        "preferences-system-users preferences-desktop-user": (BLUE, people),
        "preferences-desktop-user-password": (INK, lock),
        "preferences-system-login": (GRAY, person),
        "preferences-security preferences-security-apparmor": (BLUE, hand),
        "preferences-system-time": (INK, clock),
        "preferences-desktop-font preferences-desktop-font-installer preferences-desktop-text": (INK, text),
        "preferences-desktop-search preferences-desktop-baloo plasma-search krunner": (GRAY, find),
        "preferences-system-windows preferences-system-windows-actions preferences-desktop-theme-windowdecorations": (ORANGE, windows),
        "preferences-desktop-default-applications": (GRAY, grid),
        "preferences-desktop-color": (PINK, drop),
        "preferences-desktop-wallpaper": (("#8FE0F5", "#2DB3DB"), picture),
        "preferences-desktop-icons preferences-desktop-theme-applications preferences-desktop-plasma-theme": (PINK, brush),
        "preferences-desktop-effects preferences-system-splash": (PURPLE, wand),
        "preferences-system-session-services": (GRAY, gears),
        "preferences-desktop-feedback": (GREEN, heart),
        "preferences-desktop-filetype-association": (SKY, papers),
        "xorg": (INK, windows),
        "ar-page-look": (INK, half),
        "ar-page-dock": (INK, dockbar),
        "ar-page-speed": (TEAL, gauge),
        "ar-page-update": (GRAY, refresh),
        "ar-page-tips": (ORANGE, bulb),
        "ar-page-about": (GRAY, info),
        "ar-page-extras": (BLUE, bag),
        "ar-page-access": (BLUE, figure),
        "ar-page-check": (GREEN, heart),
        "ar-page-camera": (GRAY, camera),
    }
    return {names: tile(colours, sign) for names, (colours, sign) in table.items()}
