// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

// A picture with a name, one of a few.
T.AbstractButton {
    id: choice
    property string caption: ""
    property bool chosen: false
    property alias picture: pic.data
    default property alias pictures: pic.data
    Layout.fillWidth: true
    implicitHeight: column.implicitHeight
    hoverEnabled: true
    Accessible.role: Accessible.RadioButton
    Accessible.checked: chosen
    contentItem: ColumnLayout {
        id: column
        spacing: 5
        Item {
            Layout.fillWidth: true; implicitHeight: pic.childrenRect.height + 8
            Rectangle { z: 1; anchors.fill: parent; radius: 13; color: "transparent"; border { width: choice.chosen || choice.visualFocus ? 3 : choice.hovered ? 2 : 0; color: choice.chosen || choice.visualFocus ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, 0.2) } }
            Item { id: pic; x: 4; y: 4; width: parent.width - 8; height: childrenRect.height }
        }
        Text { text: choice.text; Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize; weight: choice.chosen ? Font.DemiBold : Font.Normal } }
        Text { text: choice.caption; visible: text !== ""; Layout.fillWidth: true; Layout.topMargin: -3; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; color: Qt.alpha(Kirigami.Theme.textColor, 0.6); font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize - 1 } }
    }
}
