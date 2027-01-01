// SPDX-License-Identifier: GPL-3.0-or-later
import QtMultimedia
import QtQuick
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

Item {
    id: media
    readonly property bool film: look.kind === "video"
    readonly property color ink: film ? "white" : Kirigami.Theme.textColor
    function clock(ms) { const s = Math.floor(ms / 1000); return Math.floor(s / 60) + ":" + ("0" + s % 60).slice(-2) }
    Rectangle { anchors.fill: parent; visible: media.film; color: "black" }
    VideoOutput { id: output; anchors.fill: parent; visible: media.film }
    MediaPlayer { id: player; source: look.url; videoOutput: output; audioOutput: AudioOutput { } Component.onCompleted: play() }
    Kirigami.Icon { visible: !media.film; anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 34 } width: 112; height: 112; roundToIconSize: false; source: look.icon }
    Text { visible: !media.film; anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 158 } width: parent.width - 40; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideMiddle; text: player.metaData.stringValue(0) || look.name; textFormat: Text.PlainText; color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 15; weight: Font.DemiBold } }
    TapHandler { onTapped: player.playing ? player.pause() : player.play() }
    HoverHandler { id: over }
    Rectangle {
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 14 }
        height: 40; radius: 12; color: media.film ? Qt.rgba(0.1, 0.1, 0.11, 0.72) : Qt.alpha(Kirigami.Theme.textColor, 0.06)
        opacity: !media.film || over.hovered || !player.playing ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 160 } }
        T.AbstractButton {
            id: key
            x: 6; width: 32; height: parent.height
            onClicked: player.playing ? player.pause() : player.play()
            contentItem: Item { Kirigami.Icon { anchors.centerIn: parent; width: 20; height: 20; source: player.playing ? "media-playback-pause-symbolic" : "media-playback-start-symbolic"; isMask: true; color: media.ink } }
        }
        Text { id: now; anchors { left: key.right; leftMargin: 4; verticalCenter: parent.verticalCenter } width: 42; text: media.clock(player.position); color: media.ink; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 12 } }
        T.Slider {
            id: line
            anchors { left: now.right; right: end.left; leftMargin: 4; rightMargin: 8; verticalCenter: parent.verticalCenter }
            height: 20; from: 0; to: Math.max(1, player.duration); value: player.position
            onMoved: player.position = value
            background: Rectangle { y: 8; width: line.width; height: 4; radius: 2; color: Qt.alpha(media.ink, 0.25); Rectangle { height: 4; radius: 2; width: line.visualPosition * parent.width; color: media.ink } }
            handle: Rectangle { x: line.visualPosition * (line.width - width); y: 4; width: 12; height: 12; radius: 6; color: "white"; border { width: 1; color: Qt.rgba(0, 0, 0, 0.2) } }
        }
        Text { id: end; anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } width: 40; text: media.clock(player.duration); horizontalAlignment: Text.AlignRight; color: media.ink; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 12 } }
    }
}
