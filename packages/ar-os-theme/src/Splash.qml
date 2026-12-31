// SPDX-License-Identifier: GPL-3.0-or-later
// Shown for the moment between login and the ready desktop.
import QtQuick

Rectangle {
    id: root
    property int stage: 0
    color: "#101113"

    Item {
        // The same places as in the start screen (plymouth/ar-os.script), so that nothing jumps.
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.round(root.height * 0.44 - height / 2)
        width: Math.round(Math.max(90, Math.min(200, root.height * 0.13)))
        height: width
        opacity: root.stage >= 1 ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }

        Image {
            anchors.fill: parent
            source: "images/logo.svg"
            sourceSize: Qt.size(width, height)
            asynchronous: true
            scale: root.stage >= 6 ? 1.06 : 1
            Behavior on scale { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } }
        }
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            y: Math.round(root.height * 0.62 - 2) - parent.y
            width: Math.round(parent.width * 1.3)
            height: 4
            radius: 2
            color: "#22FFFFFF"
            Rectangle {
                height: parent.height
                radius: 2
                color: "#F2F2F4"
                width: parent.width * Math.min(1, root.stage / 6)
                Behavior on width { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
            }
        }
    }
}
