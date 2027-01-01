#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""List every English sentence of Settings and the calculator, and what each language still misses.

  tools/strings.py            all sentences, one JSON string per line
  tools/strings.py nl         only those without a Dutch translation
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "packages"
SHARE = ROOT / "ar-os-center/root/usr/share/ar-os"
STRING = r'"((?:[^"\\]|\\.)*)"'


# What ar-feature, ar-update and ar-install-app say without tr().
SPOKEN = ["Installing %1", "Removing %1", "%1 is ready", "Downloading Proton", "Looking for updates", "Apps from Flathub", "Finished", "Finished with problems",
          "Everything is up to date", "The package manager reported a problem. Details: /var/log/ar-feature.log", "Install App",
          "an Intel or AMD processor", "a 64-bit ARM processor", "a 32-bit ARM processor", "another kind of processor"]


def sentences():
    found = {}
    for f in sorted([*(SHARE / "center").rglob("*.qml"), *(SHARE / "calculator").glob("*.qml")]):
        for m in re.finditer(r"(?:qsTr|calc\.say)\(" + STRING, f.read_text()):
            found[json.loads(f'"{m[1]}"')] = f.name
    for f in [*sorted((SHARE / "center").glob("*.py")), ROOT / "ar-os-center/root/usr/bin/ar-center", ROOT / "ar-os-center/root/usr/bin/ar-calculator", ROOT / "ar-os-center/root/usr/bin/ar-install-app"]:
        for node in ast.walk(ast.parse(f.read_text())):
            if isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", "")) == "tr" and node.args and isinstance(node.args[0], ast.Constant):
                found[node.args[0].value] = f.name
    for f in sorted((ROOT / "ar-os-base/root/usr/share/ar-os/features").glob("*.json")):
        d = json.loads(f.read_text())
        for key in ("name", "summary", "details", "warning"):
            if d.get(key):
                found[d[key]] = f.name
    return {**found, **dict.fromkeys(SPOKEN, "ar-feature")}


if __name__ == "__main__":
    have = json.loads((SHARE / f"center/lang/{sys.argv[1]}.json").read_text()) if sys.argv[1:] else {}
    for text in sentences():
        if text not in have:
            print(json.dumps(text, ensure_ascii=False))
