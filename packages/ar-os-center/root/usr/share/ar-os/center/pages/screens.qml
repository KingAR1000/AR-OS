// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

import org.kde.plasma.private.brightnesscontrolplugin as Light

Page {
    id: page
    title: qsTr("Displays")
    topics: ["screens"]
    readonly property var s: center.data.screens
    property var undo: null
    property int seconds: 0
    function change(o, what, to, from) { undo = [o.id, what, from]; seconds = 15; center.act("screens.set", [o.id, what, to]) }
    Timer { interval: 1000; repeat: true; running: page.undo !== null; onTriggered: if (--page.seconds <= 0) page.back() }
    function back() { if (undo) { center.act("screens.set", undo); undo = null } }
    Light.ScreenBrightnessControl { id: bright; isSilent: true }
    Card {
        visible: page.undo !== null
        Entry { title: qsTr("Does the picture look right?"); text: qsTr("It goes back by itself in %1 seconds").arg(page.seconds); strong: true; Push { text: qsTr("Go back"); onClicked: page.back() } Push { main: true; text: qsTr("Keep"); onClicked: page.undo = null } }
    }
    Repeater {
        model: page.s.all ?? []
        ColumnLayout {
            id: one
            required property var modelData
            readonly property var o: modelData
            spacing: 10
            Group { text: one.o.inside ? qsTr("Built-in screen") : one.o.name }
            Card {
                Entry { visible: page.s.all.length > 1; title: qsTr("Use this screen"); Toggle { on: one.o.on; onAsked: to => page.center.act("screens.set", [one.o.id, "on", to]) } }
                Entry { visible: page.s.all.length > 1 && one.o.on; title: qsTr("Main screen"); text: qsTr("The dock and new windows appear here"); Toggle { on: one.o.first; enabled: !one.o.first; onAsked: page.center.act("screens.set", [one.o.id, "first", true]) } }
                Entry { visible: one.o.on; title: qsTr("Size of everything"); text: qsTr("Bigger is easier to read, smaller fits more"); Pick { choices: [100, 125, 150, 175, 200, 225, 250, 300].concat([100, 125, 150, 175, 200, 225, 250, 300].includes(one.o.scale) ? [] : [one.o.scale]).sort((a, b) => a - b).map(n => [n, n + " %"]); value: one.o.scale; onChosen: to => page.change(one.o, "scale", to, one.o.scale) } }
                Entry { visible: one.o.on; title: qsTr("Resolution"); Pick { choices: one.o.sizes.map((t, i) => [t, i === 0 ? t + " (" + qsTr("sharpest") + ")" : t]); value: one.o.size; onChosen: to => page.change(one.o, "size", to, one.o.size) } }
                Entry { visible: one.o.on && one.o.rates.length > 1; title: qsTr("Refresh rate"); text: qsTr("Higher looks smoother and uses more power"); Pick { choices: one.o.rates.map(r => [r, r + " Hz"]); value: one.o.rate; onChosen: to => page.change(one.o, "rate", to, one.o.rate) } }
                Entry { visible: one.o.on; title: qsTr("Turned"); Pick { choices: [[1, qsTr("Not turned")], [2, qsTr("Left")], [8, qsTr("Right")], [4, qsTr("Upside down")]]; value: one.o.turn; onChosen: to => page.change(one.o, "turn", to, one.o.turn) } }
            }
        }
    }
    Group { text: qsTr("Brightness"); visible: bright.isBrightnessAvailable }
    Card {
        visible: bright.isBrightnessAvailable
        Repeater { model: bright.displays; Entry { required property var model; title: model.label; Slide { from: 0.02; to: 1; at: model.maxBrightness > 0 ? model.brightness / model.maxBrightness : 0; onMoved: bright.setBrightness(model.displayName, Math.round(value * model.maxBrightness)) } } }
    }
    Group { text: qsTr("Night Light") }
    Card {
        Entry { title: qsTr("Night Light"); text: qsTr("Warmer colours in the evening, easier on your eyes"); Toggle { on: page.s.night ?? false; onAsked: to => page.center.act("screens.night", ["on", to]) } }
        Entry { visible: page.s.night ?? false; title: qsTr("When"); Pick { choices: [["Automatic", qsTr("Sunset to sunrise")], ["Times", qsTr("At fixed times")], ["Constant", qsTr("Always")]]; value: page.s.always ? "Constant" : page.s.timed ? "Times" : "Automatic"; onChosen: to => page.center.act("screens.night", ["mode", to]) } }
        Entry {
            visible: (page.s.night && page.s.timed) ?? false; title: qsTr("From and until")
            Repeater {
                model: ["from", "until"]
                Pick { required property string modelData; Layout.minimumWidth: 84; choices: Array.from({length: 48}, (_, i) => { const t = ("0" + Math.floor(i / 2)).slice(-2) + (i % 2 ? "30" : "00"); return [t, t.slice(0, 2) + ":" + t.slice(2)] }); value: page.s[modelData]; onChosen: to => page.center.act("screens.night", [modelData, to]) }
            }
        }
        Entry { visible: page.s.night ?? false; title: qsTr("Warmth"); Slide { from: -6000; to: -2000; stepSize: 100; at: -(page.s.warm ?? 4500); onDone: to => page.center.act("screens.night", ["warm", -to]) } }
    }
    Hint { visible: page.s.all !== undefined && page.s.all.length === 0; text: qsTr("The screens can be set up once you are logged in to the normal desktop.") }
    Card { Entry { go: true; title: qsTr("Arrange several screens, HDR and colour profiles"); onClicked: page.center.kcm("kcm_kscreen") } }
}
