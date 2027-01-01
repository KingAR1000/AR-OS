// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Accessibility")
    topics: ["look"]
    readonly property var s: center.data.look
    Group { text: qsTr("Seeing"); Layout.topMargin: 0 }
    Card {
        Entry { title: qsTr("Text size"); Pick { choices: [[9, qsTr("Small")], [10, qsTr("Normal")], [11, qsTr("Large")], [12, qsTr("Larger")], [14, qsTr("Very large")], [16, qsTr("Huge")]]; value: page.s.text; onChosen: to => page.center.act("look.text", [to]) } }
        Entry { title: qsTr("Pointer size"); text: qsTr("Shake the mouse to find the pointer"); Pick { choices: [[24, qsTr("Normal")], [32, qsTr("Large")], [48, qsTr("Larger")], [64, qsTr("Huge")]]; value: page.s.cursor; onChosen: to => page.center.act("look.cursor", [to]) } }
        Entry { title: qsTr("Animations"); text: qsTr("Turn off if movement makes you dizzy"); Toggle { on: page.s.motion ?? true; onAsked: to => page.center.act("look.motion", [to]) } }
        Entry { title: qsTr("Zoom"); text: qsTr("Super and + makes the screen bigger, Super and − smaller") }
        Entry { title: qsTr("Screen reader"); text: qsTr("Reads aloud what is on the screen. Super + Alt + S turns it on and off.") }
    }
    Card { Entry { go: true; title: qsTr("Keyboard help, colour filters and more"); onClicked: page.center.kcm("kcm_access") } }
}
