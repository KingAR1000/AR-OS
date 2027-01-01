// SPDX-License-Identifier: GPL-3.0-or-later
// The clock of AR OS: always 09:05 and never 9:5, in every language. A click opens the calendar and what you missed.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.plasmoid
import "file:///usr/share/ar-os/words.js" as Words

PlasmoidItem {
    id: root
    readonly property bool seconds: Plasmoid.configuration.showSeconds > 0
    readonly property bool withDate: Plasmoid.configuration.showDate
    readonly property bool upright: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    property date now: new Date()
    readonly property string time: Qt.formatTime(now, seconds ? "HH:mm:ss" : "HH:mm")
    readonly property string day: now.toLocaleDateString(Qt.locale(), "ddd d MMM").replace(/\./g, "")

    Plasmoid.icon: "preferences-system-time"
    toolTipMainText: now.toLocaleDateString(Qt.locale(), Locale.LongFormat)
    toolTipSubText: ""
    hideOnWindowDeactivate: true
    preferredRepresentation: compactRepresentation

    // This source also wakes up after sleep and when the time zone changes.
    P5Support.DataSource {
        engine: "time"
        connectedSources: ["Local"]
        interval: root.seconds ? 1000 : 60000
        intervalAlignment: root.seconds ? P5Support.Types.NoAlignment : P5Support.Types.AlignToMinute
        property string zone
        onDataChanged: {
            const d = data["Local"]
            if (!d) return
            if (zone !== d["Timezone"]) { zone = d["Timezone"]; Date.timeZoneUpdated() }
            root.now = new Date()
        }
    }

    compactRepresentation: MouseArea {
        id: face
        readonly property bool two: root.withDate && (root.upright || height >= 34)
        Layout.minimumWidth: root.upright ? 0 : lines.implicitWidth + 14
        Layout.maximumWidth: root.upright ? Infinity : Layout.minimumWidth
        Layout.minimumHeight: root.upright ? lines.implicitHeight + 12 : 0
        activeFocusOnTab: true
        Accessible.role: Accessible.Button
        Accessible.name: root.time + ", " + root.toolTipMainText
        property bool was: false
        onPressed: was = root.expanded
        onClicked: root.expanded = !was
        Keys.onReturnPressed: root.expanded = !root.expanded
        Keys.onSpacePressed: root.expanded = !root.expanded

        component Words_: Text {
            color: Kirigami.Theme.textColor
            font { family: "Inter"; pointSize: face.two ? 9 : 10; weight: Font.Medium; features: { "tnum": 1 } }
            renderType: Text.NativeRendering
            Layout.alignment: root.upright ? Qt.AlignHCenter : Qt.AlignRight
        }
        GridLayout {
            id: lines
            anchors.centerIn: parent
            columns: face.two ? 1 : 2
            columnSpacing: 9; rowSpacing: 0
            Words_ { text: root.day; visible: root.withDate && !face.two }
            Words_ { text: root.time }
            Words_ { text: root.upright ? root.now.toLocaleDateString(Qt.locale(), "d MMM") : root.day; visible: face.two }
        }
    }
    fullRepresentation: Item {
        Layout.preferredWidth: 320; Layout.minimumWidth: 320; Layout.maximumWidth: 320
        Layout.preferredHeight: month.item ? month.item.implicitHeight : 330
        Layout.minimumHeight: Layout.preferredHeight; Layout.maximumHeight: Layout.preferredHeight
        Loader { id: month; anchors.fill: parent; active: root.expanded; source: "Month.qml"; onLoaded: { item.today = Qt.binding(() => root.now); item.done.connect(() => root.expanded = false); item.forceActiveFocus() } }
    }
    Plasmoid.contextualActions: [
        PlasmaCore.Action { text: Words.t("Date and time settings…"); icon.name: "configure"; onTriggered: Qt.openUrlExternally("systemsettings:kcm_clock") }
    ]
}
