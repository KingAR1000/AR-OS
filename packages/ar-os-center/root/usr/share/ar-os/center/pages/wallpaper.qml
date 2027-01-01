// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Wallpaper")
    topics: ["wallpaper", "look"]
    readonly property var s: center.data.wallpaper
    readonly property bool dark: center.data.look.now === "dark"
    GridLayout {
        id: grid
        columns: Math.max(2, Math.floor(page.width / 210)); columnSpacing: 10; rowSpacing: 10; uniformCellWidths: true
        Layout.fillWidth: true
        Repeater {
            model: page.s.all ?? []
            Choice {
                required property var modelData
                text: modelData.name; chosen: page.s.now === modelData.path
                onClicked: page.center.act("wallpaper.set", [modelData.path])
                Item {
                    width: parent.width; height: Math.round(width * 0.6)
                    Rectangle { anchors.fill: parent; color: Qt.alpha(Kirigami.Theme.textColor, 0.1) }
                    Image { anchors.fill: parent; source: "file://" + (page.dark && modelData.dark ? modelData.dark : modelData.image); sourceSize.width: 480; fillMode: Image.PreserveAspectCrop; asynchronous: true }
                    Rectangle { anchors { fill: parent; margins: -4 } radius: 13; color: "transparent"; border { width: 4; color: Window.window ? Window.window.color : Kirigami.Theme.backgroundColor } }
                }
            }
        }
    }
    Hint { text: qsTr("These have a light and a dark picture and change along with the appearance.") }
    Card {
        Layout.topMargin: 6
        Entry { title: qsTr("Your own picture"); text: !page.s.now || (page.s.all ?? []).some(w => w.path === page.s.now) ? "" : page.s.now.split("/").pop(); Push { text: qsTr("Choose…"); onClicked: page.app.pickPicture(path => page.center.act("wallpaper.set", [path])) } }
        Entry { go: true; title: qsTr("A new picture every day, or a slideshow"); onClicked: page.center.kcm("kcm_wallpaper") }
    }
}
