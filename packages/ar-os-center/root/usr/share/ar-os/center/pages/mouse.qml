// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Mouse and touchpad")
    topics: ["pointers"]
    readonly property var all: center.data.pointers.all ?? []
    readonly property var mouse: all.find(d => !d.touchpad)
    readonly property var pad: all.find(d => d.touchpad)
    Group { text: qsTr("Touchpad"); visible: page.pad !== undefined; Layout.topMargin: 0 }
    Card {
        visible: page.pad !== undefined
        Entry { title: qsTr("Pointer speed"); Slide { from: -1; to: 1; stepSize: 0.1; at: page.pad?.pointerAcceleration ?? 0; onDone: to => page.center.act("pointers.set", [true, "pointerAcceleration", to]) } }
        Entry { visible: page.pad?.canTap ?? false; title: qsTr("Tap to click"); text: qsTr("Two fingers for the right button"); Toggle { on: page.pad?.tapToClick ?? false; onAsked: to => page.center.act("pointers.set", [true, "tapToClick", to]) } }
        Entry { title: qsTr("Natural scrolling"); text: qsTr("The page follows your fingers, like on a phone"); Toggle { on: page.pad?.naturalScroll ?? false; onAsked: to => page.center.act("pointers.set", [true, "naturalScroll", to]) } }
        Entry { title: qsTr("Press with two fingers for a right click"); Toggle { on: page.pad?.clickMethodClickfinger ?? false; onAsked: to => page.center.act("pointers.set", [true, "clickMethodClickfinger", to]) } }
        Entry { title: qsTr("Ignore the touchpad while I type"); Toggle { on: page.pad?.disableWhileTyping ?? false; onAsked: to => page.center.act("pointers.set", [true, "disableWhileTyping", to]) } }
        Entry { title: qsTr("Scrolling speed"); Slide { from: 0.2; to: 3; stepSize: 0.1; at: page.pad?.scrollFactor ?? 1; onDone: to => page.center.act("pointers.set", [true, "scrollFactor", to]) } }
    }
    Hint { visible: page.pad !== undefined; text: qsTr("Swipe up with four fingers to see all windows, and sideways to go to another space.") }
    Group { text: qsTr("Mouse"); visible: page.mouse !== undefined }
    Card {
        visible: page.mouse !== undefined
        Entry { title: qsTr("Pointer speed"); Slide { from: -1; to: 1; stepSize: 0.1; at: page.mouse?.pointerAcceleration ?? 0; onDone: to => page.center.act("pointers.set", [false, "pointerAcceleration", to]) } }
        Entry { title: qsTr("Speed up when I move fast"); text: qsTr("Many players like this off"); Toggle { on: !(page.mouse?.pointerAccelerationProfileFlat ?? false); onAsked: to => page.center.act("pointers.set", [false, to ? "pointerAccelerationProfileAdaptive" : "pointerAccelerationProfileFlat", true]) } }
        Entry { title: qsTr("Natural scrolling"); Toggle { on: page.mouse?.naturalScroll ?? false; onAsked: to => page.center.act("pointers.set", [false, "naturalScroll", to]) } }
        Entry { title: qsTr("Main button"); Segments { choices: [[false, qsTr("Left")], [true, qsTr("Right")]]; value: page.mouse?.leftHanded ?? false; onChosen: to => page.center.act("pointers.set", [false, "leftHanded", to]) } }
        Entry { title: qsTr("Scrolling speed"); Slide { from: 0.2; to: 3; stepSize: 0.1; at: page.mouse?.scrollFactor ?? 1; onDone: to => page.center.act("pointers.set", [false, "scrollFactor", to]) } }
    }
    Card {
        Entry { go: true; title: qsTr("Mouse buttons"); onClicked: page.center.kcm("kcm_mouse") }
        Entry { go: true; title: qsTr("More touchpad settings"); onClicked: page.center.kcm("kcm_touchpad") }
        Entry { go: true; title: qsTr("Drawing tablet"); onClicked: page.center.kcm("kcm_tablet") }
        Entry { go: true; title: qsTr("Game controller"); onClicked: page.center.kcm("kcm_gamecontroller") }
    }
}
