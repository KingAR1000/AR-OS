// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

T.AbstractButton {
    id: button
    property bool main: false
    implicitWidth: Math.max(64, label.implicitWidth + 28); implicitHeight: 28
    hoverEnabled: true
    opacity: enabled ? 1 : 0.45
    Keys.onReturnPressed: clicked()
    readonly property bool dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    background: Rectangle {
        radius: 7
        color: button.main ? (button.down ? Qt.darker(Kirigami.Theme.highlightColor, 1.15) : button.hovered ? Qt.lighter(Kirigami.Theme.highlightColor, 1.07) : Kirigami.Theme.highlightColor)
                           : button.dark ? Qt.rgba(1, 1, 1, button.down ? 0.24 : button.hovered ? 0.18 : 0.14) : button.down ? "#E7E7EA" : button.hovered ? "#F7F7F9" : "#FFFFFF"
        border { width: button.visualFocus ? 2 : button.main || button.dark ? 0 : 1; color: button.visualFocus ? Kirigami.Theme.focusColor : Qt.rgba(0, 0, 0, 0.13) }
    }
    contentItem: Text { id: label; text: button.text; textFormat: Text.PlainText; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; elide: Text.ElideRight; color: button.main ? "white" : Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize; weight: button.main ? Font.Medium : Font.Normal } }
}
