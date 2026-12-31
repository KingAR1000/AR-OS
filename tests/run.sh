#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Fast checks that need no root and no ISO. Finishes in seconds.
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
fail=0
check() { if out=$("${@:2}" 2>&1); then echo "ok    $1"; else echo "FAIL  $1"; echo "$out" | sed 's/^/      /' | tail -20; fail=1; fi; }

mapfile -t sh < <(grep -rlE '^#!/bin/(ba)?sh' --include='*' build.sh iso packages tests | grep -vE '/build/|\.pyc$')
check "shell syntax" bash -c 'for f in "$@"; do bash -n "$f" || exit 1; done' _ "${sh[@]}"
if command -v shellcheck >/dev/null; then check "shellcheck" shellcheck -S warning "${sh[@]}"; else echo "skip  shellcheck (not installed)"; fi
check "unit tests" python3 -m unittest discover -s tests -q
exit $fail
