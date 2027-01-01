// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

// "moved" while dragging, "done" when let go.
T.Slider {
    id: bar
    property real at: 0
    property bool held: false
    signal done(real to)
    implicitWidth: 200; implicitHeight: 22
    live: true
    onAtChanged: if (!pressed && !held) value = at
    Component.onCompleted: value = at
    onPressedChanged: if (!pressed) { held = true; free.restart(); done(value) }
    Timer { id: free; interval: 2500; onTriggered: { bar.held = false; if (!bar.pressed) bar.value = bar.at } }
    Keys.onReleased: if (!pressed) done(value)
    opacity: enabled ? 1 : 0.45
    background: Rectangle {
        y: 9; x: 2; width: bar.width - 4; height: 4; radius: 2; color: Qt.alpha(Kirigami.Theme.textColor, 0.16)
        Rectangle { width: Math.max(4, bar.visualPosition * parent.width); height: 4; radius: 2; color: Kirigami.Theme.highlightColor }
        Repeater {
            model: bar.stepSize > 0 && (bar.to - bar.from) / bar.stepSize <= 10 ? Math.round((bar.to - bar.from) / bar.stepSize) + 1 : 0
            Rectangle { required property int index; z: -1; x: 8 + index * (parent.width - 18) / ((bar.to - bar.from) / bar.stepSize); y: 8; width: 2; height: 5; radius: 1; color: Qt.alpha(Kirigami.Theme.textColor, 0.25) }
        }
    }
    handle: Rectangle {
        x: bar.visualPosition * (bar.width - width); y: 1; width: 20; height: 20; radius: 10; color: bar.pressed ? "#F0F0F2" : "white"
        border { width: bar.visualFocus ? 2 : 1; color: bar.visualFocus ? Kirigami.Theme.highlightColor : Qt.rgba(0, 0, 0, 0.17) }
    }
}
