# Credits

**AR OS is made by AR ([kingar1000.xyz](https://kingar1000.xyz)).** Copyright © 2026 AR.

AR OS is a small layer of design, defaults and tools on top of an enormous amount of
work by other people. Thank you.

AR OS's own code and artwork are licensed under the **GNU General Public License,
version 3 or later**. Every other component keeps its own licence. On an installed
system, the exact licence and authors of each package are in
`/usr/share/doc/<package>/copyright`.

## The foundation

| Project | What it gives AR OS | Licence |
| --- | --- | --- |
| [Debian](https://www.debian.org) 13 "Trixie" | The whole base system, packages and security updates | Many free licences, see the Debian Free Software Guidelines |
| [Linux](https://kernel.org) | Kernel | GPL-2.0 only |
| [GNU](https://www.gnu.org) | Core tools, compiler, C library, GRUB | GPL-3.0+, LGPL-2.1+ |
| [systemd](https://systemd.io) | Start-up and services | LGPL-2.1+ |
| [live-build and live-boot](https://live-team.pages.debian.net) | ISO creation and the live session | GPL-3.0+ |

## The desktop

| Project | What it gives AR OS | Licence |
| --- | --- | --- |
| [KDE Plasma, Frameworks and Gear](https://kde.org) | Desktop, window manager, settings and most apps | GPL-2.0+, LGPL-2.1+ |
| [Qt](https://www.qt.io) and Qt for Python | Application toolkit | LGPL-3.0, GPL |
| [Calamares](https://calamares.io) | Installer framework | GPL-3.0+ |
| [Kvantum](https://github.com/tsujan/Kvantum) by Pedram Pourang | Draws the AR OS controls in Qt apps | GPL-3.0+ |
| [Breeze](https://invent.kde.org/plasma/breeze) | Some status icons, and styles for older apps | LGPL-3.0+, GPL-2.0+ |
| [Plasma](https://invent.kde.org/plasma/plasma-workspace) | The logic below our lock screen, notifications and menus | GPL-2.0+ |
| Breeze Dark by Volker Krause and Dominik Haumann | Base of the text editor colours | MIT |
| [Bibata](https://github.com/ful1e5/Bibata_Cursor) | Mouse cursors | GPL-3.0 |
| [Inter](https://rsms.me/inter/) by Rasmus Andersson | Interface typeface | SIL OFL 1.1 |
| [JetBrains Mono](https://www.jetbrains.com/lp/mono/) | Monospaced typeface | SIL OFL 1.1 |
| [Noto](https://fonts.google.com/noto) | Typefaces for the world's languages, emoji | SIL OFL 1.1 |

## Included apps

[Firefox ESR](https://www.mozilla.org/firefox/) (MPL-2.0),
[uBlock Origin](https://github.com/gorhill/uBlock) (GPL-3.0+),
[Haruna](https://haruna.kde.org) (GPL-3.0+),
[Flatpak](https://flatpak.org) (LGPL-2.1+),
[CUPS](https://openprinting.github.io/cups/) (Apache-2.0),
[PipeWire](https://pipewire.org) (MIT),
[Poppler](https://poppler.freedesktop.org) (GPL-2.0+),
[FFmpeg](https://ffmpeg.org) (LGPL-2.1+, GPL-2.0+).

## Optional extras, downloaded only when you choose them

| Project | Licence |
| --- | --- |
| [Wine](https://www.winehq.org) | LGPL-2.1+ |
| [XylarBlox](https://github.com/XylarBloxHQ/XylarBlox), which downloads Roblox (proprietary) | GPL-3.0 |
| [keyd](https://github.com/rvaiya/keyd) | MIT |
| [Winetricks](https://github.com/Winetricks/winetricks) | LGPL-2.1+ |
| [DXVK](https://github.com/doitsujin/dxvk) | Zlib |
| [Proton](https://github.com/ValveSoftware/Proton) by Valve, and [GE-Proton](https://github.com/GloriousEggroll/proton-ge-custom) by GloriousEggroll | BSD-3-Clause and the licences of its parts |
| [Lutris](https://lutris.net), [GameMode](https://github.com/FeralInteractive/gamemode), [MangoHud](https://github.com/flightlessmango/MangoHud) | GPL-3.0+, BSD-3-Clause, MIT |
| [LibreOffice](https://www.libreoffice.org) | MPL-2.0, LGPL-3.0+ |
| Steam | **Proprietary**, Valve Corporation |
| NVIDIA driver | **Proprietary**, NVIDIA Corporation |

## Not free software, but in the standard ISO

The standard ISO contains device **firmware** from Debian's `non-free-firmware` section,
as Debian's own official images do. Most Wi-Fi cards and many graphics chips do not work
without it. Its redistribution terms are in the `copyright` file of each `firmware-*`
package. `./build.sh --libre` builds an ISO without it.

## Trademarks

AR OS is an independent project. It is not affiliated with or endorsed by Debian, KDE,
Apple, Microsoft, Valve, Mozilla or any other company or project named here. Debian is a
registered trademark of Software in the Public Interest, Inc. KDE and Plasma are
trademarks of KDE e.V. Linux is a registered trademark of Linus Torvalds. Mac and macOS
are trademarks of Apple Inc. Windows is a trademark of Microsoft. Steam and Proton are
trademarks of Valve Corporation. All other names belong to their owners.

## Artwork

The AR OS logo, system app icons, folders and documents are original work, drawn by the
programs in `packages/ar-os-theme/gen`. They follow the shape and lighting that Mac users
know, but contain no Apple artwork. The icons of all other apps are the apps' own logos,
taken unchanged from the installed app and shown on a tile. They belong to their owners.

The Shoreline wallpaper is original work too. It is drawn by a small program,
`packages/ar-os-theme/gen/shoreline.py`, and is under the same licence as the rest of AR OS.
