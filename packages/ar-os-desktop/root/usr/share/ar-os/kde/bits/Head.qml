// SPDX-License-Identifier: GPL-3.0-or-later
// The title of a pop-up or of a part of it, with a switch when it can go on and off.
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

RowLayout {
    id: head
    property string text
    property bool small: false
    property bool switchable: false
    property bool on: false
    signal asked(bool to)
    Layout.fillWidth: true; Layout.leftMargin: 8; Layout.rightMargin: 8; Layout.topMargin: small ? 4 : 2
    Text { Layout.fillWidth: true; text: head.text; elide: Text.ElideRight; color: Kirigami.Theme.textColor; opacity: head.small ? .6 : 1; font { family: "Inter"; pixelSize: head.small ? 11 : 13; weight: head.small ? Font.DemiBold : Font.Bold } }
    T.Switch {
        visible: head.switchable
        implicitWidth: 38; implicitHeight: 22
        checked: head.on
        Accessible.name: head.text
        onToggled: { head.asked(checked); checked = Qt.binding(() => head.on) }
        background: Rectangle { radius: 11; color: head.on ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, .22); border { width: parent.visualFocus ? 2 : 0; color: Kirigami.Theme.textColor } Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } } }
        indicator: Rectangle { x: head.on ? 18 : 2; y: 2; width: 18; height: 18; radius: 9; color: "white"; Behavior on x { NumberAnimation { duration: Kirigami.Units.shortDuration; easing.type: Easing.OutCubic } } }
    }
}
