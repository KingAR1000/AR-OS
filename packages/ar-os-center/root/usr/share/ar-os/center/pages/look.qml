// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Appearance")
    topics: ["look"]
    readonly property var s: center.data.look
    readonly property var tones: ({ blue: "#0B69E3", purple: "#8A4FD3", pink: "#DB3F86", red: "#D93A3A", orange: "#D2620C", yellow: "#A87400", green: "#2B8F45", graphite: "#6A6D74" })
    readonly property var names: ({ blue: qsTr("Blue"), purple: qsTr("Purple"), pink: qsTr("Pink"), red: qsTr("Red"), orange: qsTr("Orange"), yellow: qsTr("Yellow"), green: qsTr("Green"), graphite: qsTr("Graphite") })
    RowLayout {
        spacing: 12; uniformCellSizes: true
        Choice { text: qsTr("Light"); chosen: page.s.mode === "light"; onClicked: page.center.act("look.mode", ["light"]); Mini { classic: page.s.layout === "classic"; accent: Kirigami.Theme.highlightColor } }
        Choice { text: qsTr("Dark"); chosen: page.s.mode === "dark"; onClicked: page.center.act("look.mode", ["dark"]); Mini { dark: true; classic: page.s.layout === "classic"; accent: Kirigami.Theme.highlightColor } }
        Choice { text: qsTr("Automatic"); chosen: page.s.mode === "auto"; onClicked: page.center.act("look.mode", ["auto"]); Mini { both: true; classic: page.s.layout === "classic"; accent: Kirigami.Theme.highlightColor } }
    }
    Hint { text: page.s.mode === "auto" ? qsTr("Light by day, dark from sunset to sunrise. The sun is worked out from your time zone; nothing is looked up online.") : "" }
    Card {
        Layout.topMargin: 4
        Entry {
            title: qsTr("Style"); text: page.s.canGlass === false ? qsTr("Glass needs working graphics on this computer") : qsTr("Classic is the fastest. Glass lets the desktop shine through. Cool Glass also bends it, and needs the most power.")
            Segments { enabled: page.s.canGlass ?? false; choices: [["classic", qsTr("Classic")], ["glass", qsTr("Glass")], ["cool", qsTr("Cool Glass")]]; value: page.s.style; onChosen: to => page.center.act("look.style", [to]) }
        }
        Entry {
            title: qsTr("Accent colour")
            Row {
                spacing: 7
                Repeater {
                    model: Object.keys(page.tones)
                    Rectangle {
                        id: drop
                        required property string modelData
                        readonly property bool here: page.s.accent === modelData
                        width: 20; height: 20; radius: 10; color: page.tones[modelData]
                        border { width: activeFocus ? 2 : 1; color: activeFocus ? Kirigami.Theme.textColor : Qt.rgba(0, 0, 0, 0.15) }
                        activeFocusOnTab: true
                        Accessible.role: Accessible.RadioButton; Accessible.name: page.names[modelData]; Accessible.checked: here
                        Keys.onSpacePressed: page.center.act("look.accent", [modelData])
                        Rectangle { anchors.centerIn: parent; width: 8; height: 8; radius: 4; color: "white"; visible: drop.here }
                        TapHandler { onTapped: page.center.act("look.accent", [drop.modelData]) }
                    }
                }
                Rectangle {
                    readonly property bool here: (page.s.accent ?? "").startsWith("#")
                    width: 20; height: 20; radius: 10; border { width: 1; color: Qt.rgba(0, 0, 0, 0.15) }
                    Accessible.role: Accessible.Button; Accessible.name: qsTr("Another colour")
                    gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#F2564B" } GradientStop { position: 0.35; color: "#F7C331" } GradientStop { position: 0.65; color: "#3FBF6B" } GradientStop { position: 1; color: "#4B7BF2" } }
                    Rectangle { anchors.centerIn: parent; width: 8; height: 8; radius: 4; color: "white"; visible: parent.here }
                    TapHandler { onTapped: page.app.pickColour(page.s.accent, c => page.center.act("look.accent", [c])) }
                }
            }
        }
    }
    Group { text: qsTr("Desktop layout") }
    RowLayout {
        spacing: 12; uniformCellSizes: true
        Choice { text: "AR"; caption: qsTr("Menu bar on top, dock below"); chosen: page.s.layout === "ar"; onClicked: page.app.sure(qsTr("Change the desktop layout?"), qsTr("The bars are made again, so changes you made to them are lost. Your files and apps stay."), () => page.center.act("look.layout", ["ar"])); Mini { dark: page.s.now === "dark"; accent: Kirigami.Theme.highlightColor } }
        Choice { text: qsTr("Taskbar"); caption: qsTr("One bar with a start menu"); chosen: page.s.layout === "classic"; onClicked: page.app.sure(qsTr("Change the desktop layout?"), qsTr("The bars are made again, so changes you made to them are lost. Your files and apps stay."), () => page.center.act("look.layout", ["classic"])); Mini { classic: true; dark: page.s.now === "dark"; accent: Kirigami.Theme.highlightColor } }
    }
    Group { text: qsTr("Windows") }
    Card {
        Entry { title: qsTr("Window buttons"); Segments { choices: [["left", qsTr("Left")], ["right", qsTr("Right")]]; value: page.s.buttons; onChosen: to => page.center.act("look.buttons", [to]) } }
        Entry { title: qsTr("Round corners at the bottom"); visible: page.s.canGlass ?? false; Toggle { on: page.s.round ?? true; onAsked: to => page.center.act("look.round", [to]) } }
        Entry { title: qsTr("Blur behind menus and the dock"); visible: page.s.canGlass ?? false; Toggle { on: page.s.blur ?? true; onAsked: to => page.center.act("look.blur", [to]) } }
        Entry { title: qsTr("Animations"); Toggle { on: page.s.motion ?? true; onAsked: to => page.center.act("look.motion", [to]) } }
    }
    Card {
        Entry { title: qsTr("Text size"); Pick { choices: [[9, qsTr("Small")], [10, qsTr("Normal")], [11, qsTr("Large")], [12, qsTr("Larger")], [14, qsTr("Very large")], [16, qsTr("Huge")]]; value: page.s.text; onChosen: to => page.center.act("look.text", [to]) } }
        Entry { title: qsTr("Pointer size"); Pick { choices: [[24, qsTr("Normal")], [32, qsTr("Large")], [48, qsTr("Larger")], [64, qsTr("Huge")]]; value: page.s.cursor; onChosen: to => page.center.act("look.cursor", [to]) } }
    }
    Card {
        Entry { go: true; title: qsTr("Fonts"); onClicked: page.center.kcm("kcm_fonts") }
        Entry { go: true; title: qsTr("Icons"); onClicked: page.center.kcm("kcm_icons") }
        Entry { go: true; title: qsTr("More effects"); onClicked: page.center.kcm("kcm_kwin_effects") }
    }
}
