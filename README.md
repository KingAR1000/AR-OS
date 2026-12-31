<div align="center">
<img src="docs/images/logo.svg" width="112" alt="">

# AR OS

**A calm, beautiful, free operating system for every PC.**<br>
Built on Debian 13 "Trixie" and KDE Plasma. No accounts, no ads, no tracking.

**Made by [AR](https://kingar1000.xyz)** · [os.kingar1000.xyz](https://os.kingar1000.xyz)

</div>

![The AR OS desktop in light mode](docs/images/desktop-light.png)

| Dark mode | AR Center |
| --- | --- |
| ![Dark mode](docs/images/desktop-dark.png) | ![AR Center](docs/images/ar-center.png) |

| Apps | Search |
| --- | --- |
| ![The Apps grid](docs/images/apps.png) | ![Search](docs/images/search.png) |

## What you get

- **A desktop that feels familiar.** A menu bar and dock if you come from a Mac, or a
  taskbar and start menu if you come from Windows. Switch in one click.
- **The comfort of a Mac.** Search with Super + Space, a full-screen Apps grid, Control Center
  for Wi-Fi, sound and dark mode, menus in the menu bar, a Downloads stack in the dock, and
  window shortcuts you already know. An optional extra lets Super + C and Super + V copy and paste.
- **Windows apps and games, if you want them.** Tick a box in the installer to get Wine,
  Proton, Lutris or Steam. Then double-click an `.exe` and AR OS offers to run it.
- **Speed on old and new hardware.** AR OS measures the computer at every start and picks
  a profile: *Light* drops blur and shortens animations on small machines, *Full effects*
  makes use of powerful ones.
- **Safe from the first minute.** Firewall on, updates installed automatically, no
  root password, AppArmor, optional full-disk encryption, Secure Boot support, and Firefox
  with uBlock Origin and telemetry off.
- **No terminal needed.** Apps come from Discover, and a downloaded `.deb` file installs with a
  double click, together with everything it needs. Everything AR OS adds lives in one
  place, AR Center.
- **Debian underneath.** Tens of thousands of packages and dependable updates.

## Hardware

| | Minimum | Comfortable |
| --- | --- | --- |
| Processor | 64-bit Intel or AMD (x86-64), 2 cores | 4 cores |
| Memory | 2 GB | 8 GB |
| Disk | 18 GB | 64 GB SSD |
| Start-up | UEFI (with or without Secure Boot) or BIOS | |

In a virtual machine without 3D graphics, AR OS switches to **light mode**, which draws the
desktop without 3D. Light mode can also be chosen in the start menu of the ISO. The one thing it
cannot do is take screenshots, because KDE needs 3D for that.

## Build it

You need Docker or Podman on any Linux system, about 15 GB of free disk space and an
internet connection.

```sh
git clone https://github.com/KingAR1000/AR-OS
cd AR-OS
sudo ./build.sh          # writes out/ar-os-1.0-amd64.iso
```

`./build.sh --help` lists the options, including `--fast` for test builds and `--libre`
for an ISO without any non-free firmware.

Write the ISO to a USB stick with [Ventoy](https://www.ventoy.net),
[balenaEtcher](https://etcher.balena.io) or `dd`, start the computer from it, and choose
**Try or install AR OS**. You can try everything before installing. To test it in a virtual
machine instead, run `tests/vm.sh out/ar-os-1.0-amd64.iso`.

## Is it really all free software?

Everything AR OS writes is GPL-3.0-or-later, and every preinstalled app comes from
Debian's free `main` archive. There is one exception, stated plainly: the standard ISO
includes **device firmware** that is not free software, just like Debian's official images,
because most Wi-Fi and many graphics chips are dead without it. Use `--libre` to leave it
out.

Proprietary extras (Steam, the NVIDIA driver, closed-source apps in Discover) are never
preselected and are labelled wherever they are offered.

## How it is put together

| Path | Purpose |
| --- | --- |
| `packages/ar-os-base` | Identity, security and performance defaults, and `ar-feature`, which installs extras |
| `packages/ar-os-theme` | Icons, wallpapers, window frames, colours, boot and login screens |
| `packages/ar-os-desktop` | Plasma defaults, performance profiles, light/dark and layout switching |
| `packages/ar-os-center` | AR Center and the Windows app launcher |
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
