// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

// The switch follows "on". Pressing it only asks: the page shows what really happened.
T.AbstractButton {
    id: sw
    property bool on: false
    property bool shown: on
    signal asked(bool to)
    onOnChanged: shown = on
    implicitWidth: 38; implicitHeight: 22
    opacity: enabled ? 1 : 0.45
    Accessible.role: Accessible.CheckBox
    Accessible.checked: shown
    Accessible.name: parent && parent.parent && parent.parent.parent && parent.parent.parent.title ? parent.parent.parent.title : ""
    onClicked: { shown = !shown; asked(shown); back.restart() }
    Timer { id: back; interval: 6000; onTriggered: sw.shown = sw.on }
    background: Rectangle {
        radius: 11; color: sw.shown ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, 0.2)
        Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
        Rectangle { visible: sw.visualFocus; anchors { fill: parent; margins: -3 } radius: 14; color: "transparent"; border { width: 2; color: Qt.alpha(Kirigami.Theme.highlightColor, 0.5) } }
        Rectangle {
            x: sw.shown ? parent.width - width - 2 : 2; y: 2; width: sw.down ? 21 : 18; height: 18; radius: 9; color: "white"; border { width: 1; color: Qt.rgba(0, 0, 0, 0.08) }
            Behavior on x { NumberAnimation { duration: Kirigami.Units.shortDuration; easing.type: Easing.OutCubic } }
        }
    }
}
