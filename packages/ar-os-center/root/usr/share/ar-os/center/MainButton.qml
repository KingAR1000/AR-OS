// SPDX-License-Identifier: GPL-3.0-or-later
// The one button in a window that does what the window is about.
import QtQuick
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

QQC.Button {
    id: button
    leftPadding: 16; rightPadding: 16; topPadding: 6; bottomPadding: 6
    Keys.onReturnPressed: if (visible && enabled) clicked()
    Keys.onEnterPressed: if (visible && enabled) clicked()
    contentItem: QQC.Label { text: button.text; color: Kirigami.Theme.highlightedTextColor; font.weight: Font.Medium; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    background: Rectangle {
        implicitHeight: 30; radius: 6
        color: button.down ? Qt.darker(Kirigami.Theme.highlightColor, 1.18) : button.hovered ? Qt.lighter(Kirigami.Theme.highlightColor, 1.08) : Kirigami.Theme.highlightColor
        opacity: button.enabled ? 1 : 0.45
        Rectangle { visible: button.visualFocus; anchors.fill: parent; anchors.margins: -3; radius: 9; color: "transparent"; border { width: 2; color: Qt.alpha(Kirigami.Theme.highlightColor, 0.5) } }
    }
}
