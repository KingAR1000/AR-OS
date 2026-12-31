#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Put the AR OS packages into the update server that is part of the website (website/public/apt).
#   tools/publish-update.sh DIR     DIR holds the .deb files that "./build.sh --debs" made
# AR_APT_KEY holds the private signing key as text. Without it, the key ring of the caller is used.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
debs=$(cd "${1:?which folder holds the .deb files?}" && pwd)
apt=${AR_APT_DIR:-$here/website/public/apt}
public=$here/packages/ar-os-base/root/usr/share/keyrings/ar-os-archive-keyring.gpg
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if [ -n "${AR_APT_KEY:-}" ]; then
  export GNUPGHOME=$tmp/gnupg
  mkdir -m 700 "$GNUPGHOME"
  gpg --batch -q --import <<<"$AR_APT_KEY"
fi
key=$(gpg --batch --show-keys --with-colons "$public" | awk -F: '/^fpr/ {print $10; exit}')
gpg --batch --list-secret-keys "$key" >/dev/null || { echo "The private key that belongs to AR OS is missing." >&2; exit 1; }

mkdir -p "$tmp/apt/pool" "$tmp/apt/dists/argon"
# The installer lives on the USB stick only, so it is not offered as an update.
find "$debs" -maxdepth 1 -name 'ar-os-*.deb' ! -name 'ar-os-installer_*' -exec cp {} "$tmp/apt/pool/" \;
[ -n "$(ls "$tmp/apt/pool")" ] || { echo "There are no AR OS packages in $debs." >&2; exit 1; }
for f in "$tmp"/apt/pool/*.deb; do
  name=$(dpkg-deb -f "$f" Package) new=$(dpkg-deb -f "$f" Version)
  for old in "$apt/pool/$name"_*.deb; do
    [ -e "$old" ] || continue
    dpkg --compare-versions "$new" gt "$(dpkg-deb -f "$old" Version)" || { echo "$name $new is not newer than what is online." >&2; exit 1; }
  done
done
cd "$tmp/apt"
d=dists/argon/main/binary-amd64
mkdir -p "$d"
apt-ftparchive --arch amd64 packages pool >"$d/Packages"
gzip -9nk "$d/Packages"
apt-ftparchive -o APT::FTPArchive::Release::Origin="AR OS" -o APT::FTPArchive::Release::Label="AR OS" \
  -o APT::FTPArchive::Release::Suite=argon -o APT::FTPArchive::Release::Codename=argon \
  -o APT::FTPArchive::Release::Architectures="amd64" -o APT::FTPArchive::Release::Components=main \
  release dists/argon >"$tmp/Release"
mv "$tmp/Release" dists/argon/Release
gpg --batch -q --yes -u "$key" --digest-algo SHA512 --clearsign -o dists/argon/InRelease dists/argon/Release
gpg --batch -q --yes -u "$key" --digest-algo SHA512 -abs -o dists/argon/Release.gpg dists/argon/Release
gpgv -q --keyring "$public" dists/argon/InRelease
chmod -R u=rwX,go=rX .
rm -rf "$apt"
cp -r . "$apt"
ls -1 "$apt/pool"
