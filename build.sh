#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build the AR OS ISO.
#
#   ./build.sh            full build (about 10 GB of disk space)
#   ./build.sh --fast     quicker test build: lighter compression, 1080p wallpapers
#   ./build.sh --libre    leave out non-free firmware (many Wi-Fi cards will not work)
#   ./build.sh --debs     build only the AR OS packages
#
# On Debian 13 as root it runs directly. Anywhere else it uses Docker or Podman.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=${AR_OUT:-$here/out}
work=${AR_WORK:-}
export AR_FAST=false AR_LIBRE=false
only_debs=false
# Versions grow with the date of the last change, so that every update counts as newer.
if [ -z "${AR_VERSION:-}" ]; then
  AR_VERSION=1.1.$(TZ=UTC0 git -c safe.directory='*' -C "$here" log -1 --date=format-local:%Y%m%d.%H%M --format=%cd 2>/dev/null || date -u +%Y%m%d.%H%M)
fi
export AR_VERSION
args=("$@")
for a in "$@"; do
  case "$a" in
    --fast) AR_FAST=true ;;
    --libre) AR_LIBRE=true ;;
    --debs) only_debs=true ;;
    -h|--help) sed -n '3,12p' "$0" | cut -c3-; exit 0 ;;
    *) echo "Unknown option: $a (try --help)" >&2; exit 2 ;;
  esac
done

in_trixie() { [ "$(id -u)" = 0 ] && grep -q '^VERSION_CODENAME=trixie' /etc/os-release && command -v apt-get >/dev/null; }
if ! in_trixie; then
  engine=$(command -v docker || command -v podman) || { echo "Install Docker or Podman, or run as root on Debian 13." >&2; exit 1; }
  mkdir -p "$out"
  exec "$engine" run --rm --privileged --network host -v "$here:/src:ro" -v "$out:/out" -e AR_OUT=/out -e AR_VERSION debian:trixie /src/build.sh "${args[@]}"
fi

step() { printf '\n\033[1;35m==>\033[0m \033[1m%s\033[0m\n' "$*"; }
[ -n "$work" ] || work=$(mktemp -d /var/tmp/ar-os.XXXXXX)
mkdir -p "$work/debs" "$out"

step "Installing build tools"
if [ -z "${AR_SKIP_DEPS:-}" ]; then
  apt-get update -q
  DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends \
    build-essential debhelper live-build xorriso squashfs-tools dosfstools mtools apt-utils ca-certificates \
    kwin-dev libepoxy-dev libkf6config-dev libkf6coreaddons-dev libkf6kio-dev pkgconf qt6-base-dev qt6-declarative-dev \
    python3-numpy python3-pil librsvg2-bin fonts-inter fonts-jetbrains-mono grub-common
fi

step "Building the AR OS packages"
cp "$here/CREDITS.md" "$work/CREDITS.md"
[ "$AR_FAST" = true ] && export WALL_SCALE=0.5
pids=()
for p in "$here"/packages/*/; do
  n=$(basename "$p")
  mkdir -p "$work/src/$n"
  tar -C "$p" --exclude=__pycache__ -cf - . | tar -C "$work/src/$n" -xf -
  [ "$n" = ar-os-center ] && cp "$work/CREDITS.md" "$work/src/$n/"
  # File modes come from git, which only knows the executable bit; make the rest exact.
  chmod -R u=rwX,go=rX "$work/src/$n"
  sed -i "1s/([^)]*)/($AR_VERSION)/" "$work/src/$n/debian/changelog"
  (cd "$work/src/$n" && dpkg-buildpackage -b -us -uc >"$work/$n.log" 2>&1) &
  pids+=("$!:$n")
done
failed=0
for x in "${pids[@]}"; do wait "${x%%:*}" || { echo "FAILED: ${x#*:}"; tail -20 "$work/${x#*:}.log"; failed=1; }; done
[ $failed = 0 ] || exit 1
mv "$work"/src/*.deb "$work/debs/"
ls -1 "$work/debs"
if $only_debs; then cp "$work"/debs/*.deb "$out/"; exit 0; fi

step "Building the ISO"
iso=$work/iso
mkdir -p "$iso"
cp -r "$here/iso/." "$iso/"
if [ "$AR_LIBRE" = true ]; then rm "$iso"/config/package-lists/2[67]-firmware-nonfree*; fi
mkdir -p "$iso/config/packages.chroot" "$iso/config/bootloaders/grub-pc/live-theme" "$work/theme"
cp "$work"/debs/*.deb "$iso/config/packages.chroot/"
dpkg -x "$work"/debs/ar-os-theme_*.deb "$work/theme"
cp "$work/theme/usr/share/grub/themes/ar-os/"* "$iso/config/bootloaders/grub-pc/live-theme/"
cd "$iso"
# AR_CACHE=dir keeps downloaded packages between builds.
if [ -n "${AR_CACHE:-}" ]; then mkdir -p "$AR_CACHE"; ln -s "$AR_CACHE" cache; fi
sh auto/config
lb build noauto
# A build without its Wi-Fi firmware, or one that calls itself Debian, must never reach anyone.
[ "$AR_LIBRE" = true ] || [ -e chroot/var/lib/dpkg/info/firmware-iwlwifi.list ] || { echo "The Wi-Fi firmware is missing from the image." >&2; exit 1; }
grep -q '^ID=ar-os$' chroot/etc/os-release || { echo "The image does not identify itself as AR OS." >&2; exit 1; }
name=ar-os-1.1-amd64$([ "$AR_LIBRE" = true ] && echo -libre || true).iso
mv ar-os-1.1-amd64.*iso "$out/$name"
(cd "$out" && sha256sum "$name" >"$name.sha256")
step "Done: $out/$name ($(du -h "$out/$name" | cut -f1))"
