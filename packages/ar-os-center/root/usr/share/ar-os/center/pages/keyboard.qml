// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Keyboard")
    topics: ["keyboard"]
    readonly property var s: center.data.keyboard
    readonly property var codes: (s.mine ?? []).map(l => l.code)
    property bool adding: false
    Group { text: qsTr("Layouts"); Layout.topMargin: 0 }
    Card {
        Repeater {
            model: page.s.mine ?? []
            Entry {
                required property var modelData
                required property int index
                title: modelData.name; text: index === 0 && page.codes.length > 1 ? qsTr("Used first") : ""
                Push { visible: index > 0; text: qsTr("Use first"); onClicked: page.center.act("keyboard.layouts", [[modelData.code].concat(page.codes.filter(c => c !== modelData.code))]) }
                Push { visible: page.codes.length > 1; text: qsTr("Remove"); onClicked: page.center.act("keyboard.layouts", [page.codes.filter(c => c !== modelData.code)]) }
            }
        }
        Entry { visible: !page.adding && page.codes.length < 4; go: true; icon: "list-add-symbolic"; symbol: true; iconSize: 18; title: qsTr("Add a layout…"); onClicked: { page.adding = true; filter.forceActiveFocus() } }
        ColumnLayout {
            visible: page.adding; spacing: 6; Layout.margins: 12
            RowLayout { Field { id: filter; hint: qsTr("Country or language"); Layout.fillWidth: true; Keys.onEscapePressed: page.adding = false } Push { text: qsTr("Cancel"); onClicked: page.adding = false } }
            ListView {
                Layout.fillWidth: true; implicitHeight: 200; clip: true
                model: page.adding ? (page.s.all ?? []).filter(l => !page.codes.includes(l.code) && (filter.text === "" ? !l.code.includes("(") : l.name.toLowerCase().includes(filter.text.toLowerCase()))) : []
                delegate: Entry { required property var modelData; width: ListView.view.width; implicitHeight: 34; title: modelData.name; go: true; onClicked: { page.adding = false; filter.clear(); page.center.act("keyboard.layouts", [page.codes.concat([modelData.code])]) } }
            }
        }
    }
    Hint { visible: page.codes.length > 1; text: qsTr("Switch with the letters in the menu bar, or with Super + Alt + K.") }
    Group { text: qsTr("Typing") }
    Card {
        Entry { title: qsTr("Repeat when held down"); text: qsTr("How soon"); Slide { from: -1000; to: -200; stepSize: 50; at: -(page.s.delay ?? 600); onDone: to => page.center.act("keyboard.repeat", [-to, page.s.rate]) } }
        Entry { title: qsTr("Repeat speed"); Slide { from: 5; to: 60; stepSize: 1; at: page.s.rate ?? 25; onDone: to => page.center.act("keyboard.repeat", [page.s.delay, to]) } }
        Entry { title: qsTr("Number keys on at login"); Toggle { on: page.s.numlock === "0"; onAsked: to => page.center.act("keyboard.numlock", [to]) } }
    }
    Card {
        Entry {
            readonly property var mac: page.center.features.find(f => f.id === "mac-keys")
            visible: mac !== undefined; title: qsTr("Mac keyboard shortcuts"); text: qsTr("Copy, paste and undo with Super + C, V and Z in every app, like Command on a Mac.")
            Toggle { on: parent.parent.parent.mac?.installed ?? false; enabled: page.center.busy === ""; onAsked: to => page.center.setFeature("mac-keys", to) }
        }
        Entry { go: true; title: qsTr("All shortcuts"); onClicked: page.center.kcm("kcm_keys") }
        Entry { go: true; title: qsTr("On-screen keyboard"); onClicked: page.center.kcm("kcm_virtualkeyboard") }
        Entry { go: true; title: qsTr("More keyboard settings"); onClicked: page.center.kcm("kcm_keyboard") }
    }
}
