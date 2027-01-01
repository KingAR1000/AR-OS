// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

// One row: a name, perhaps a sentence, and the control at the right. With "go" the whole row can be clicked.
Item {
    id: entry
    property string icon: ""
    property int iconSize: 28
    property bool symbol: false
    property string title: ""
    property string text: ""
    property string value: ""
    property string badge: ""
    property bool go: false
    property bool strong: false
    property int pad: 14
    signal clicked
    default property alias trailing: tail.data
    Layout.fillWidth: true
    implicitHeight: Math.max(44, line.implicitHeight + 18)
    activeFocusOnTab: go
    Accessible.role: go ? Accessible.Button : Accessible.StaticText
    Accessible.name: title
    Accessible.description: text
    Keys.onReturnPressed: if (go) clicked()
    Keys.onSpacePressed: if (go) clicked()
    Rectangle { visible: entry.y > 1; x: 14; width: parent.width - 14; height: 1; color: Qt.alpha(Kirigami.Theme.textColor, 0.075) }
    Rectangle { anchors { fill: parent; margins: 3 } radius: 8; visible: entry.go && (touch.containsMouse || entry.activeFocus); color: Qt.alpha(Kirigami.Theme.textColor, touch.pressed ? 0.09 : 0.05); border { width: entry.activeFocus ? 2 : 0; color: Kirigami.Theme.focusColor } }
    MouseArea { id: touch; anchors.fill: parent; enabled: entry.go; hoverEnabled: entry.go; onClicked: entry.clicked() }
    RowLayout {
        id: line
        anchors { left: parent.left; right: parent.right; leftMargin: entry.pad; rightMargin: entry.pad; verticalCenter: parent.verticalCenter }
        spacing: 12
        Kirigami.Icon { source: entry.icon; visible: entry.icon !== ""; implicitWidth: entry.iconSize; implicitHeight: entry.iconSize; roundToIconSize: false; isMask: entry.symbol; color: entry.symbol ? Kirigami.Theme.textColor : "transparent" }
        ColumnLayout {
            spacing: 1
            Layout.fillWidth: true
            Layout.minimumWidth: 90
            RowLayout {
                spacing: 8
                Text { text: entry.title; textFormat: Text.PlainText; Layout.fillWidth: true; Layout.maximumWidth: implicitWidth + 1; elide: Text.ElideRight; color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize; weight: entry.strong ? Font.DemiBold : Font.Normal } }
                Rectangle {
                    visible: entry.badge !== ""
                    implicitWidth: label.implicitWidth + 12; implicitHeight: label.implicitHeight + 3; radius: height / 2; color: Qt.alpha(Kirigami.Theme.neutralTextColor, 0.15)
                    Text { id: label; anchors.centerIn: parent; text: entry.badge; color: Kirigami.Theme.neutralTextColor; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 11; weight: Font.Medium } }
                }
                Item { Layout.fillWidth: true }
            }
            Text { text: entry.text; visible: text !== ""; textFormat: Text.PlainText; Layout.fillWidth: true; wrapMode: Text.Wrap; color: Qt.alpha(Kirigami.Theme.textColor, 0.6); font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize - 1 } }
        }
        Text { visible: entry.value !== ""; text: entry.value; textFormat: Text.PlainText; elide: Text.ElideMiddle; Layout.maximumWidth: 340; color: Qt.alpha(Kirigami.Theme.textColor, 0.6); font: Kirigami.Theme.defaultFont }
        RowLayout { id: tail; spacing: 8; visible: children.length > 0 }
        Kirigami.Icon { visible: entry.go; source: "go-next-symbolic"; implicitWidth: 12; implicitHeight: 12; roundToIconSize: false; isMask: true; color: Qt.alpha(Kirigami.Theme.textColor, 0.4) }
    }
}
