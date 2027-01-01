# SPDX-License-Identifier: GPL-3.0-or-later
"""One small window that explains a file and offers what to do with it.

Used by the .deb installer.
"""
import os
import sys
import threading

from PySide6.QtCore import Property, QObject, QProcess, QUrl, Signal, Slot
from PySide6.QtGui import QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtWidgets import QApplication

import lang
from lang import tr

EMPTY = {"heading": "", "icon": "", "facts": "", "text": "", "note": "", "primary": "", "secondary": "", "act": "", "busy": False,
         "percent": -1.0, "good": False, "bad": False}


class Sheet(QObject):
    changed = Signal()
    _result = Signal(object, object)

    def __init__(self):
        super().__init__()
        self._view = dict(EMPTY)
        self._result.connect(lambda then, value: then(value))

    view = Property("QVariantMap", lambda s: s._view, notify=changed)

    def show(self, **kw):
        self._view = {**EMPTY, **kw}
        self.changed.emit()

    def keep(self, **kw):
        """Change part of what is shown."""
        self._view = {**self._view, **kw}
        self.changed.emit()

    def background(self, work, then):
        def run():
            try:
                self._result.emit(then, work())
            except Exception as e:      # shown to the person instead of a window that never finishes
                print(f"{type(e).__name__}: {e}", file=sys.stderr)
                self._result.emit(self.unreadable, None)
        threading.Thread(target=run, daemon=True).start()

    def unreadable(self, _):
        self.keep(text=tr("This file could not be read. It may be damaged or not downloaded completely."), bad=True, busy=False, secondary=tr("Close"))

    def command(self, argv, line, done):
        p = self._job = QProcess(self)
        buf = [b""]

        def out():
            *lines, buf[0] = (buf[0] + bytes(p.readAllStandardOutput())).split(b"\n")
            for ln in lines:
                line(ln.decode(errors="replace"))

        def end(code, _status):
            out()
            done(code)
        p.readyReadStandardOutput.connect(out)
        p.finished.connect(end)
        p.errorOccurred.connect(lambda e: done(1) if e == QProcess.ProcessError.FailedToStart else None)
        p.start(argv[0], argv[1:])

    @Slot()
    def quit(self):
        QApplication.quit()

    @Slot(str)
    def press(self, name):
        if name == "close":
            self.quit()
        elif self._view["busy"]:
            return                      # a second Return key must not start the work twice
        else:
            self.action(name)


def run_sheet(cls, title, desktop, icon):
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "org.kde.desktop")
    app = QApplication(sys.argv[:1])
    lang.start(app)
    title = tr(title)
    app.setApplicationDisplayName(title)
    app.setDesktopFileName(desktop)
    app.setWindowIcon(QIcon.fromTheme(icon))
    sheet = cls()
    engine = QQmlApplicationEngine()
    engine.setInitialProperties({"sheet": sheet, "title": title})
    engine.load(QUrl.fromLocalFile("/usr/share/ar-os/center/Sheet.qml"))
    if not engine.rootObjects():
        sys.exit(1)
    sheet.start()
    app.exec()
