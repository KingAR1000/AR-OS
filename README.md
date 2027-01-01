<div align="center">
<img src="docs/images/logo.svg" width="112" alt="">

# AR OS

**A calm, beautiful, free operating system for every PC.**<br>
Built on Debian 13 "Trixie" and KDE Plasma. No accounts, no ads, no tracking.

**AR OS is in beta.** Expect some bugs, back up your files and [report problems](https://github.com/KingAR1000/AR-OS/issues).

**Made by [AR](https://kingar1000.xyz)** · [os.kingar1000.xyz](https://os.kingar1000.xyz)

</div>

![The AR OS desktop in light mode](docs/images/desktop-light.webp)

| Dark mode | Search |
| --- | --- |
| ![Dark mode](docs/images/desktop-dark.webp) | ![Search](docs/images/search.webp) |

| Quick Look | Check my computer |
| --- | --- |
| ![Quick Look](docs/images/quicklook.webp) | ![Check my computer](docs/images/check.webp) |

## What you get

- **A desktop that feels familiar.** A menu bar and dock if you come from a Mac, or a
  taskbar and start menu if you come from Windows. Switch in one click.
- **The comfort of a Mac.** Search with Super + Space, a full-screen Apps grid, Control Center
  for Wi-Fi, sound and dark mode, menus in the menu bar, a Downloads stack in the dock, and
  window shortcuts you already know. An optional extra lets Super + C and Super + V copy and paste.
- **Settings that make sense.** One app with a sidebar and a search field for Wi-Fi, sound, screens,
  looks, updates and everything else, in English, Dutch, German, Spanish and French.
- **Your own look.** Light, dark, or automatic with the sun. Classic, Glass or Cool Glass, accent colours,
  hot corners, widgets, and wallpapers that change along.
- **Quick Look.** Select a file and press Space to see photos, PDFs, videos and text.
- **Check my computer.** One page shows whether Wi-Fi, sound, graphics, Bluetooth and the battery
  work, what to do if they don't, and makes a report without your private details.
- **Windows apps and games, if you want them.** Tick a box in the installer to get Wine,
  Proton, Lutris, Steam or XylarBlox for Roblox. Then double-click an `.exe` and AR OS offers to run it.
- **Speed on old and new hardware.** AR OS measures the computer at every start and picks
  a profile: *Lightweight* drops blur and shortens animations on small machines, *Full effects*
  makes use of powerful ones.
- **Safe from the first minute.** Firewall on, updates installed automatically, no
  root password, AppArmor, optional full-disk encryption, Secure Boot support, and Firefox
  with uBlock Origin and telemetry off.
- **No terminal needed.** Apps come from Software, and a downloaded `.deb` file installs with a
  double click, together with everything it needs. Everything AR OS adds lives in one
  place, Settings.
- **Debian underneath.** Tens of thousands of packages and dependable updates.

## Hardware

| | Minimum | Comfortable |
| --- | --- | --- |
| Processor | 64-bit Intel or AMD (x86-64), 2 cores | 4 cores |
| Memory | 2 GB | 8 GB |
| Disk | 18 GB | 64 GB SSD |
| Start-up | UEFI (with or without Secure Boot) or BIOS | |

## Build it

You need Docker or Podman on any Linux system, about 15 GB of free disk space and an
internet connection.

```sh
git clone https://github.com/KingAR1000/AR-OS
cd AR-OS
sudo ./build.sh          # writes out/ar-os-1.2-amd64.iso
```

`./build.sh --help` lists the options, including `--fast` for test builds and `--libre`
for an ISO without any non-free firmware.

Write the ISO to a USB stick with [Ventoy](https://www.ventoy.net),
[balenaEtcher](https://etcher.balena.io) or `dd`, start the computer from it, and choose
**Try or install AR OS**. You can try everything before installing. To test it in a virtual
machine instead, run `tests/vm.sh out/ar-os-1.2-amd64.iso`.

## Is it really all free software?

Everything AR OS writes is GPL-3.0-or-later, and every preinstalled app comes from
Debian's free `main` archive. There is one exception, stated plainly: the standard ISO
includes **device firmware** that is not free software, just like Debian's official images,
because most Wi-Fi and many graphics chips are dead without it. Use `--libre` to leave it
out.

Proprietary extras (Steam, the NVIDIA driver, closed-source apps in Software) are never
preselected and are labelled wherever they are offered.

## How it is put together

| Path | Purpose |
| --- | --- |
| `packages/ar-os-base` | Identity, security and performance defaults, and `ar-feature`, which installs extras |
| `packages/ar-os-theme` | Icons, wallpapers, window frames, colours, boot and login screens |
| `packages/ar-os-desktop` | Plasma defaults, performance profiles, light/dark and layout switching |
| `packages/ar-os-center` | Settings, the calculator and the Windows app launcher |
| `packages/ar-os-quicklook` | Quick Look for the file manager |
| `packages/ar-os-effects` | Round window corners, a small KWin plugin |
| `packages/ar-os-installer` | Calamares settings and helper modules, used on the USB stick only |
| `iso` | live-build configuration and package lists |
| `tools` | Publishing an update to everyone who uses AR OS |
| `website` | [os.kingar1000.xyz](https://os.kingar1000.xyz), ready for Cloudflare |
| `tests` | Quick checks, and a virtual machine runner |

More in [docs/DESIGN.md](docs/DESIGN.md), [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md).

## Licence and credits

AR OS is made and owned by **AR** ([kingar1000.xyz](https://kingar1000.xyz)) and licensed under the [GNU GPL v3 or later](LICENSE). It would not exist without
Debian, KDE and many others: see [CREDITS.md](CREDITS.md). AR OS is an independent project
and is not affiliated with or endorsed by Debian, KDE, Apple, Microsoft or Valve.

## Warranty and privacy

AR OS comes **without any warranty**, and its makers are not liable for damage or lost data, as
sections 15 and 16 of the [licence](LICENSE) explain. Back up your files before installing.
What AR OS connects to is listed on the [privacy page](https://os.kingar1000.xyz/privacy).
