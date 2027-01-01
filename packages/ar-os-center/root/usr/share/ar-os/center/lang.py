# SPDX-License-Identifier: GPL-3.0-or-later
"""Translations: one JSON dictionary per language, the English sentence is the key.

Used by qsTr() in the interface and by tr() in Python. A sentence that is missing stays English.
"""
import json
import os
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QLocale, QTranslator

HERE = Path(__file__).resolve().parent / "lang"
_words = {}


def chosen():
    for name in [os.environ.get("LANGUAGE", "").split(":")[0], os.environ.get("LC_ALL"), os.environ.get("LC_MESSAGES"), os.environ.get("LANG"), QLocale.system().name()]:
        if name:
            return name.split("_")[0].split(".")[0].split("@")[0].lower()
    return "en"


class Dictionary(QTranslator):
    def translate(self, _context, text, _about=None, _n=-1):
        return _words.get(text, text)

    def isEmpty(self):
        return not _words


def tr(text, *args):
    text = _words.get(text, text)
    for i, a in enumerate(args, 1):
        text = text.replace(f"%{i}", str(a))
    return text


def start(app):
    try:
        _words.update(json.loads((HERE / f"{chosen()}.json").read_text()))
    except (OSError, ValueError):
        return
    app._dictionary = Dictionary()
    QCoreApplication.installTranslator(app._dictionary)
