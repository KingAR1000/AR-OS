// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Text {
    textFormat: Text.PlainText; wrapMode: Text.Wrap; Layout.fillWidth: true; Layout.leftMargin: 2; visible: text !== ""
    color: Qt.alpha(Kirigami.Theme.textColor, 0.6); font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize - 1 }
}
