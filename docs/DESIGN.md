# Design notes

## Look

Neutral greys, one blue, and a wallpaper of black and silver, or white by day. Colour is kept for icons and for what is active,
so the content of a window is always the loudest thing in it. AR OS takes ideas from macOS,
but no artwork, names or code.

- **One tile.** Every app icon has the same rounded shape, size, light and shadow. The system
  apps are drawn in `packages/ar-os-theme/gen/art.py`. For every other app, `ar-icon-tiles`
  places the app's own logo on the tile when the app is installed.
- **One idea per icon**, drawn as an object: a bin, a drive, a lens. No abstract shapes.
- **Quiet windows.** The window buttons show their symbols only under the pointer.
- **No decoration for its own sake.** No glows, no coloured gradients behind text, no blurred
  blobs.

All colours and radii live in `gen/tokens.py`. Window frames, the shell theme and both colour
schemes are generated from it, so a change there reaches the whole system.

Three rules keep the artwork reliable:

- Qt's SVG renderer ignores `clip-path`, `mask` and `filter`. Shapes are clipped when they
  are generated instead, and a test enforces this.
- Text must reach WCAG AA contrast. A test enforces this too.
- The icon theme must not contain `audio-x-generic` and similar names. KDE would take them for
  status icons such as `audio-volume-muted`. Each file type is linked by its exact name.

## Why Plasma

Plasma has a global menu, a floating dock, blur, fractional scaling, variable refresh rate
and full settings built in. That makes the design possible without third-party extensions
that break on updates. With effects off it runs well on small computers.

## Performance profiles

`ar-tune` runs once at every start and writes the profile to `/run/ar-os/tier`.

| Profile | Chosen when | What changes |
| --- | --- | --- |
| Lightweight (`eco`) | under 4.6 GB of memory, or 2 cores or fewer | No blur, half-length animations, no file indexing, smaller write buffers |
| Balanced | everything else | All effects |
| Full effects (`max`) | 15 GB or more and at least 8 cores | All effects, more file caching |

`ar-session-setup` applies the profile to a user's desktop only when it *changes*, so
effects people switch by hand stay as they set them. All profiles use zram (compressed
memory), a scheduler suited to each drive, and earlyoom, which stops a runaway program
before the computer freezes.

## Extras

`/usr/share/ar-os/features/*.json` is the only place extras are described. The installer
page, Settings and the `ar-feature` command all read it. If the computer is offline during
installation, or a download fails, the extra is queued and installed at the next start with
internet. A failed extra never fails the installation.

## Disk layout and encryption

`/boot` is a separate, unencrypted 1 GB partition. Without it GRUB would have to unlock the
disk, which rules out LUKS2 with Argon2id, takes many seconds and ignores the keyboard
layout. The kernel in `/boot` is signed and checked when Secure Boot is on; the initramfs is
not, as on Debian and most other distributions.

## The EFI directory is called "debian"

Debian's signed GRUB, which Secure Boot needs, has the path `EFI/debian` built in. The boot
menu says "AR OS", but the directory name must stay. See `/etc/default/grub.d/ar-os.cfg`.
GRUB also writes "debian" into the start menu of the PC itself. `ar-boot-name` changes only that
name, after every GRUB update.

## Settings

`ar-center` is a Python program with a QML window. Every page is one file in `pages/`; the parts they
are made of are in `kit/`. What a page shows comes from `desk.STATES`, and what it changes goes through
`desk.ACTIONS`, always in the background, so the window never waits. Settings writes the same files
as KDE's own pages, so both stay in step, and rare options still open the KDE page.

The English sentence is the key of every translation (`lang/*.json`, and `words.js` for the menu bar,
dock and login screen). `tools/strings.py nl` lists what a language misses; a test checks it.

## Light and dark by themselves

`ar-look` works out sunrise and sunset from the time zone, without asking anything online, and sleeps
until the next one. Each wallpaper has a light and a dark picture, and Plasma picks the right one.

## Quick Look

Dolphin has no way to add a key of our own, but it loads "overlay icon" extensions. `ar-os-quicklook`
is such an extension: it adds no icons, it only listens for Space in the list of files. PDF pages are
drawn by a separate process, so a damaged file cannot take Dolphin down.

## Round corners

KWin only rounds the top of a window, and its blur paints a square patch behind the curve. `ar-os-effects`
is a small KWin plugin that cuts the lower corners and keeps what is behind all four corners sharp. Windows
that fill the screen from top to bottom are skipped, so films and games keep the direct way to the screen.
A plugin only fits the KWin version it was made for. With another version KWin leaves it out and the lower
corners are square again. It is off on computers without a fast graphics chip.

## App names

People look for "Files", not "Dolphin". `ar-app-names` writes copies of the menu entries with plain
names to `/var/lib/ar-os/xdg`, which comes first in the search path. The apps themselves are untouched,
and their credits stay in CREDITS.md.
