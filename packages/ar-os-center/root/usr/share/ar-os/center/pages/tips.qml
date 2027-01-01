// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Tips")
    component Table: Card {
        property var rows: []
        Repeater {
            model: parent.parent.rows
            Item {
                id: one
                required property var modelData
                required property int index
                Layout.fillWidth: true; implicitHeight: Math.max(a.implicitHeight, b.implicitHeight) + 18
                Rectangle { visible: one.index > 0; x: 14; width: parent.width - 14; height: 1; color: Qt.alpha(Kirigami.Theme.textColor, 0.075) }
                Text { id: a; x: 14; anchors.verticalCenter: parent.verticalCenter; width: 210; wrapMode: Text.Wrap; text: one.modelData[0]; color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize; weight: Font.Medium } }
                Text { id: b; x: 236; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 250; wrapMode: Text.Wrap; text: one.modelData[1]; color: page.dim; font: Kirigami.Theme.defaultFont }
            }
        }
    }
    Hint { text: qsTr("Super is the key with the Windows or Command sign.") }
    Group { text: qsTr("Keyboard") }
    Table {
        rows: [["Super + Space", qsTr("Search for apps, files, settings and sums")], [qsTr("Space, on a file"), qsTr("Quick Look: see a file without opening it")], ["Super", qsTr("All apps")], ["Ctrl + Up", qsTr("See all windows")],
               ["Super + W, Super + M", qsTr("Close or minimise a window")], ["Super + Tab", qsTr("Switch between windows")], [qsTr("Super + arrow keys"), qsTr("Snap a window to one side")],
               ["Super + Shift + 3, 4, 5", qsTr("Picture of the screen, of a part, or more choices")], ["Super + L", qsTr("Lock the screen")], ["Super + V", qsTr("Clipboard history")],
               ["Super + .", "Emoji"], ["Ctrl + Alt + T", qsTr("Terminal, if you like one. You never have to.")]]
    }
    Group { text: qsTr("Where things are now") }
    Table {
        rows: [[qsTr("Start menu or Launchpad"), qsTr("Apps, the grid in the dock")], [qsTr("Shut down, sleep or log out"), qsTr("The logo at the top left")], [qsTr("Action Center or Control Center"), qsTr("The two switches at the top right")],
               [qsTr("Control Panel or System Settings"), qsTr("Here, in Settings")], [qsTr("Microsoft Store or App Store"), qsTr("Software, the blue bag in the dock")], [qsTr("Explorer or Finder"), qsTr("Files, the folder in the dock")],
               [qsTr("Task Manager or Activity Monitor"), qsTr("System Monitor")], [qsTr("Downloading a setup.exe"), qsTr("First look in Software: apps from there are checked and update themselves. A downloaded .deb file opens with a double click.")],
               ["Word, Excel, PowerPoint", qsTr("Get “Office” under Apps and extras. It opens the same files.")]]
    }
}
