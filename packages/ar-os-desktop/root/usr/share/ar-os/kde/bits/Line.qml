// SPDX-License-Identifier: GPL-3.0-or-later
// One line of a menu bar pop-up: a round picture, a name, and something small at the end.
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

T.AbstractButton {
    id: line
    property string sign
    property string more
    property bool on: false
    property alias end: tail.data
    readonly property color ink: Kirigami.Theme.textColor
    Layout.fillWidth: true
    implicitHeight: sign ? 38 : 30
    hoverEnabled: true
    Accessible.name: text
    Accessible.description: more
    Keys.onReturnPressed: clicked()
    background: Rectangle { radius: 9; color: Qt.alpha(line.ink, line.down ? .16 : line.hovered || line.visualFocus ? .09 : 0) }
    contentItem: RowLayout {
        spacing: 9
        Rectangle {
            visible: line.sign !== ""
            Layout.leftMargin: 6
            implicitWidth: 26; implicitHeight: 26; radius: 13
            color: line.on ? Kirigami.Theme.highlightColor : Qt.alpha(line.ink, .12)
            Kirigami.Icon { anchors.centerIn: parent; width: 16; height: 16; source: line.sign; isMask: true; color: line.on ? "white" : line.ink }
        }
        ColumnLayout {
            spacing: 0
            Layout.leftMargin: line.sign ? 0 : 8
            Text { Layout.fillWidth: true; text: line.text; textFormat: Text.PlainText; elide: Text.ElideRight; color: line.ink; font { family: "Inter"; pixelSize: 13; weight: line.on ? Font.DemiBold : Font.Medium } }
            Text { Layout.fillWidth: true; visible: text !== ""; text: line.more; textFormat: Text.PlainText; elide: Text.ElideRight; color: line.ink; opacity: .65; font { family: "Inter"; pixelSize: 11 } }
        }
        RowLayout { id: tail; spacing: 6; Layout.rightMargin: 8 }
    }
}
