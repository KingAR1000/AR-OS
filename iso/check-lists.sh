#!/bin/sh
# Verify that every package named in the lists exists in the configured archive.
# One apt-cache call for all names, so it takes about a second.
cd "$(dirname "$0")/config/package-lists" || exit 1
want=$(mktemp) have=$(mktemp)
trap 'rm -f "$want" "$have"' EXIT
sed 's/#.*//' ./*.list.* | tr -s ' \n' '\n' | grep -v -e '^ar-os-' -e '^$' | sort -u >"$want"
# shellcheck disable=SC2046
apt-cache policy $(cat "$want") 2>/dev/null |
  awk '/^[^ ].*:$/ {p=substr($0,1,length($0)-1)} /Candidate:/ && $2!="(none)" {print p}' | sort -u >"$have"
missing=$(comm -23 "$want" "$have")
[ -z "$missing" ] && { echo "all $(wc -l <"$want") packages available"; exit 0; }
echo "missing:"; echo "$missing"; exit 1
