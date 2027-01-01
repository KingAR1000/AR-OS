// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Desktop and dock")
    topics: ["dock", "look"]
    readonly property var s: center.data.dock
    readonly property bool dock: center.data.look.layout !== "classic"
    Group { text: page.dock ? qsTr("Dock") : qsTr("Taskbar"); Layout.topMargin: 0 }
    Card {
        enabled: page.s.found ?? false
        Entry { title: qsTr("Size"); Slide { from: 40; to: 110; stepSize: 2; at: page.s.size ?? 66; onDone: to => page.center.act("dock.size", [to]) } }
        Entry { title: qsTr("Place on the screen"); Segments { choices: [["left", qsTr("Left")], ["bottom", qsTr("Bottom")], ["right", qsTr("Right")]]; value: page.s.side; onChosen: to => page.center.act("dock.side", [to]) } }
        Entry { title: qsTr("Hide"); Pick { choices: [["none", qsTr("Never")], ["dodgewindows", qsTr("When a window needs the space")], ["autohide", qsTr("Always, until you point at it")]]; value: page.s.hide; onChosen: to => page.center.act("dock.hide", [to]) } }
        Entry { title: qsTr("Minimise windows with"); Segments { choices: [[true, qsTr("Genie")], [false, qsTr("Shrink")]]; value: page.s.genie; onChosen: to => page.center.act("dock.genie", [to]) } }
    }
    Hint { text: qsTr("Drag an app to or from the dock to keep or remove it.") }
    Group { text: qsTr("Clock") }
    Card {
        Entry { title: qsTr("Show the date"); Toggle { on: page.s.date ?? true; onAsked: to => page.center.act("dock.date", [to]) } }
        Entry { title: qsTr("Show seconds"); Toggle { on: page.s.seconds ?? false; onAsked: to => page.center.act("dock.seconds", [to]) } }
    }
    Group { text: qsTr("Hot corners") }
    Hint { text: qsTr("Push the pointer into a corner of the screen to make something happen.") }
    Card {
        Item {
            Layout.fillWidth: true; implicitHeight: 168
            Rectangle { anchors.centerIn: parent; width: 190; height: 112; radius: 8; color: Qt.alpha(Kirigami.Theme.highlightColor, 0.14); border { width: 3; color: Qt.alpha(Kirigami.Theme.textColor, 0.25) } }
            Repeater {
                model: [["TopLeft", 0, 0], ["TopRight", 1, 0], ["BottomLeft", 0, 1], ["BottomRight", 1, 1]]
                Pick {
                    required property var modelData
                    width: Math.min(178, (parent.width - 220) / 2); x: modelData[1] ? parent.width - width - 14 : 14; y: modelData[2] ? 118 : 20
                    choices: [["none", "–"], ["overview", qsTr("All windows")], ["grid", qsTr("All spaces")], ["desktop", qsTr("Show desktop")], ["lock", qsTr("Lock screen")]]
                    value: (page.s.corners ?? {})[modelData[0]]; onChosen: to => page.center.act("dock.corner", [modelData[0], to])
                }
            }
        }
    }
    Group { text: qsTr("Widgets on the desktop") }
    Flow {
        Layout.fillWidth: true; spacing: 8
        Repeater {
            model: [["org.kde.plasma.analogclock", qsTr("Clock")], ["org.kde.plasma.calendar", qsTr("Calendar")], ["org.kde.plasma.weather", qsTr("Weather")], ["org.kde.plasma.notes", qsTr("Note")], ["org.kde.plasma.mediacontroller", qsTr("Music")], ["org.kde.plasma.systemmonitor.cpu", qsTr("Processor")], ["org.kde.plasma.systemmonitor.memory", qsTr("Memory")]]
            Push { required property var modelData; readonly property bool here: (page.s.widgets ?? []).includes(modelData[0]); main: here; text: modelData[1]; Accessible.checked: here; onClicked: page.center.act("dock.widget", [modelData[0], !here]) }
        }
    }
    Hint { text: qsTr("Hold a widget to move it or make it bigger.") }
    Card {
        Layout.topMargin: 6
        Entry { title: qsTr("Size of the icons on the desktop"); Slide { from: 1; to: 5; stepSize: 1; snapMode: Slide.SnapAlways; at: page.s.icons ?? 3; onDone: to => page.center.act("dock.icons", [to]) } }
        Entry { title: qsTr("Snap windows to the edges of the screen"); text: qsTr("Drag a window to a side to fill half of the screen"); Toggle { on: page.s.snap ?? true; onAsked: to => page.center.act("dock.snap", [to]) } }
        Entry { title: qsTr("Open files and folders with one click"); Toggle { on: page.center.data.look.single ?? false; onAsked: to => page.center.act("look.single", [to]) } }
        Entry { go: true; title: qsTr("Spaces (virtual desktops)"); onClicked: page.center.kcm("kcm_kwin_virtualdesktops") }
    }
}
