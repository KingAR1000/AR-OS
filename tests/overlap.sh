#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Stop when an AR OS package contains a file that a Debian package has too: dpkg would refuse the update
# on every computer that has both.   tests/overlap.sh DIRECTORY-WITH-DEBS
set -euo pipefail
debs=${1:?Give the directory with the .deb files}
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
# These are set aside with dpkg-divert, so both may have them. The last one is only in the settings for phones.
cat >"$tmp/known" <<K
usr/lib/os-release
usr/share/plasma/plasmoids/org.kde.kdeconnect/metadata.json
usr/share/themes/Breeze/window_decorations.css
etc/firefox/policies/policies.json
K
for d in "$debs"/ar-os-*.deb; do
  case $d in */ar-os-installer_*) continue ;; esac      # conflicts with the package it shares files with
  dpkg-deb --fsys-tarfile "$d" | tar -tf - | sed 's|^\./||' | grep -v '/$'
done | sort -u | grep -vxFf "$tmp/known" >"$tmp/ours"
for arch in amd64 all; do
  curl -fsSL --retry 4 "http://deb.debian.org/debian/dists/trixie/main/Contents-$arch.gz" | gzip -dc | sed 's/[[:space:]]\+[^[:space:]]*$//'
done | sort -u >"$tmp/theirs"
[ "$(wc -l <"$tmp/theirs")" -gt 1000000 ] || { echo "The file lists of Debian are incomplete." >&2; exit 1; }
if both=$(comm -12 "$tmp/ours" "$tmp/theirs") && [ -n "$both" ]; then
  printf 'Debian packages have these files too:\n%s\n' "$both" >&2
  exit 1
fi
echo "No file of AR OS ($(wc -l <"$tmp/ours")) is in a Debian package."
