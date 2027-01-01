// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// A small desktop, drawn rather than photographed, so it always shows what you get.
Item {
    id: mini
    property bool dark: false
    property bool both: false
    property bool classic: false
    property color accent: "#0B69E3"
    width: parent ? parent.width : 200; height: Math.round(width * 0.56)
    component Scene: Item {
        id: scene
        property bool night: false
        readonly property color pane: night ? "#26272A" : "#FFFFFF"
        readonly property color bar: night ? "#E62A2B2E" : "#E6F5F5F7"
        width: mini.width; height: mini.height
        Image { anchors.fill: parent; source: "file:///usr/share/wallpapers/Shoreline/contents/images" + (scene.night ? "_dark" : "") + "/1920x1080.jpg"; sourceSize.width: 640; fillMode: Image.PreserveAspectCrop; asynchronous: true }
        Rectangle { visible: !mini.classic; width: parent.width; height: 7; color: scene.bar }
        Rectangle {
            x: parent.width * 0.2; y: parent.height * 0.2; width: parent.width * 0.6; height: parent.height * 0.5; radius: 5; color: scene.pane; border { width: 1; color: Qt.rgba(0, 0, 0, scene.night ? 0.5 : 0.12) }
            Rectangle { x: 1; y: 1; width: parent.width * 0.3; height: parent.height - 2; radius: 4; color: scene.night ? "#1F2022" : "#EFEFF1" }
            Row { x: 5; y: 5; spacing: 2; Repeater { model: ["#FF5F57", "#FEBC2E", "#28C840"]; Rectangle { required property string modelData; width: 4; height: 4; radius: 2; color: modelData } } }
            Column { x: 5; y: 15; spacing: 3; Repeater { model: 3; Rectangle { required property int index; width: parent.parent.width * 0.3 - 10; height: 5; radius: 2; color: index === 0 ? mini.accent : Qt.alpha(scene.night ? "white" : "black", 0.14) } } }
            Column { x: parent.width * 0.3 + 8; y: 14; spacing: 5; Repeater { model: [0.8, 0.55, 0.7]; Rectangle { required property real modelData; width: parent.parent.width * 0.6 * modelData; height: 3; radius: 1.5; color: Qt.alpha(scene.night ? "white" : "black", 0.17) } } }
        }
        Rectangle {
            anchors { bottom: parent.bottom; bottomMargin: mini.classic ? 0 : 4; horizontalCenter: parent.horizontalCenter }
            width: mini.classic ? parent.width : icons.width + 8; height: 15; radius: mini.classic ? 0 : 5; color: scene.bar
            Row { id: icons; spacing: 3; anchors.verticalCenter: parent.verticalCenter; x: 4; Repeater { model: ["org.kde.dolphin", "firefox-esr", "plasmadiscover", "org.kde.gwenview", "preferences-system"]; Kirigami.Icon { required property string modelData; source: modelData; width: 11; height: 11; roundToIconSize: false } } }
        }
    }
    Scene { night: mini.dark }
    Item { visible: mini.both; x: mini.width / 2; width: mini.width / 2; height: mini.height; clip: true; Scene { x: -mini.width / 2; night: true } }
    // Round corners without a shader, so they are also there in light drawing.
    Rectangle { anchors { fill: parent; margins: -4 } radius: 13; color: "transparent"; border { width: 4; color: Window.window ? Window.window.color : Kirigami.Theme.backgroundColor } }
}
