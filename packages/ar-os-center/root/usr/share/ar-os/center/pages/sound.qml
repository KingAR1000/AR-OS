// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

import org.kde.plasma.private.volume as Volume

Page {
    id: page
    title: qsTr("Sound")
    readonly property real full: Volume.PulseAudio.NormalVolume
    Volume.SinkModel { id: sinks }
    Volume.SourceModel { id: sources }
    Volume.SinkInputModel { id: streams }
    component Level: RowLayout {
        property var what
        property string off
        property string loud
        spacing: 8
        Kirigami.Icon { source: what && what.muted ? off : loud; isMask: true; color: page.dim; implicitWidth: 18; implicitHeight: 18; TapHandler { onTapped: what.muted = !what.muted } }
        Slide { from: 0; to: 1; stepSize: 0.01; implicitWidth: 230; at: what ? Math.min(1, what.volume / page.full) : 0; onMoved: { what.volume = Math.round(value * page.full); what.muted = value <= 0 } }
        Text { text: what ? Math.round(what.volume / page.full * 100) + " %" : ""; color: page.dim; font: Kirigami.Theme.defaultFont; Layout.preferredWidth: 42; horizontalAlignment: Text.AlignRight }
    }
    component Devices: Card {
        property alias model: rep.model
        Repeater {
            id: rep
            Entry {
                required property var model
                readonly property var it: model.PulseObject
                readonly property bool virtual_: (it?.name ?? "").includes("auto_null") || (it?.name ?? "").endsWith(".monitor")
                visible: !virtual_
                go: !(it?.default ?? false)
                title: it?.description ?? ""; strong: it?.default ?? false
                onClicked: it.default = true
                Kirigami.Icon { visible: parent.parent.parent.it?.default ?? false; source: "checkmark-symbolic"; isMask: true; color: Kirigami.Theme.highlightColor; implicitWidth: 18; implicitHeight: 18 }
            }
        }
    }
    readonly property var sink: Volume.PreferredDevice.sink
    readonly property bool dummy: !sink || sink.name === "auto_null"
    Group { text: qsTr("Output") }
    Card {
        visible: page.dummy
        Entry { title: qsTr("No speakers or headphones found"); Push { text: qsTr("Check my computer"); onClicked: page.app.page = "check" } }
    }
    Card {
        visible: !page.dummy
        Entry { title: qsTr("Volume"); Level { what: page.sink; off: "audio-volume-muted-symbolic"; loud: "audio-volume-high-symbolic" } }
        Entry { title: qsTr("Test"); Push { text: qsTr("Play a sound"); onClicked: page.center.open("testsound") } }
    }
    Devices { visible: !page.dummy; model: sinks }
    Group { text: qsTr("Microphone"); visible: page.mic }
    readonly property bool mic: Volume.PreferredDevice.source !== null && !(Volume.PreferredDevice.source?.name ?? ".monitor").endsWith(".monitor")
    Card { visible: page.mic; Entry { title: qsTr("Input level"); Level { what: Volume.PreferredDevice.source; off: "microphone-sensitivity-muted-symbolic"; loud: "microphone-sensitivity-high-symbolic" } } }
    Devices { visible: page.mic; model: sources }
    Group { text: qsTr("Apps playing now"); visible: playing.count > 0 }
    Card {
        visible: playing.count > 0
        Repeater { id: playing; model: streams; Entry { required property var model; title: model.Client?.name ?? model.Name ?? ""; icon: model.IconName ?? ""; iconSize: 22; Level { what: parent.parent.parent.model.PulseObject; off: "audio-volume-muted-symbolic"; loud: "audio-volume-high-symbolic" } } }
    }
    Card { Entry { go: true; title: qsTr("Speaker setup and system sounds"); onClicked: page.center.kcm("kcm_pulseaudio") } }
}
