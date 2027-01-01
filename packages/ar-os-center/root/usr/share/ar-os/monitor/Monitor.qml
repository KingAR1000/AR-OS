// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import QtQuick.Window
import org.kde.kirigami as Kirigami
import "../center/kit"

Window {
    id: win
    required property var monitor
    property string picked: ""
    property string asked: ""           // was told to quit, so the next time it is forced
    readonly property var row: monitor.rows.find(r => r.key === picked) ?? null
    readonly property color ink: Kirigami.Theme.textColor
    width: 720; height: 560; minimumWidth: 560; minimumHeight: 380
    visible: true; title: qsTr("System Monitor"); color: Kirigami.Theme.backgroundColor
    onVisibilityChanged: () => monitor.watch(win.visibility !== Window.Minimized && win.visibility !== Window.Hidden)
    Shortcut { sequences: [StandardKey.Quit, StandardKey.Close]; onActivated: win.close() }
    Shortcut { sequence: StandardKey.Find; onActivated: find.forceActiveFocus() }

    component Say: Text { color: win.ink; textFormat: Text.PlainText; elide: Text.ElideRight; font: Kirigami.Theme.defaultFont }
    component Sort: Say {
        id: head
        property string by
        readonly property bool here: win.monitor.sort === by
        opacity: here ? 1 : .6
        font.weight: here ? Font.DemiBold : Font.Normal
        MouseArea { anchors.fill: parent; anchors.margins: -6; onClicked: win.monitor.sort = head.by; Accessible.role: Accessible.Button; Accessible.name: head.text }
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 0
        RowLayout {
            Layout.margins: 16; Layout.bottomMargin: 12; spacing: 12
            Segments { choices: [[false, qsTr("Apps")], [true, qsTr("Everything")]]; value: win.monitor.everything; onChosen: to => { win.picked = ""; win.monitor.everything = to; list.positionViewAtBeginning() } }
            Item { Layout.fillWidth: true }
            Field { id: find; hint: qsTr("Search"); onTextChanged: win.monitor.search = text; Keys.onEscapePressed: text = "" }
        }
        RowLayout {
            Layout.leftMargin: 28; Layout.rightMargin: 28; Layout.bottomMargin: 6
            Sort { by: "name"; text: qsTr("Name"); Layout.fillWidth: true }
            Sort { by: "cpu"; text: qsTr("Processor"); Layout.preferredWidth: 90; horizontalAlignment: Text.AlignRight }
            Sort { by: "mem"; text: qsTr("Memory"); Layout.preferredWidth: 100; horizontalAlignment: Text.AlignRight }
        }
        Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: win.ink; opacity: .1 }
        ListView {
            id: list
            Layout.fillWidth: true; Layout.fillHeight: true; Layout.leftMargin: 12; Layout.rightMargin: 12
            clip: true; topMargin: 6; bottomMargin: 6
            boundsBehavior: Flickable.StopAtBounds
            reuseItems: true
            model: win.monitor.rows.length          // only the words change, the lines stay
            QQC.ScrollBar.vertical: QQC.ScrollBar {}
            delegate: Rectangle {
                id: line
                required property int index
                readonly property var d: win.monitor.rows[index] ?? null
                readonly property bool on: d !== null && d.key === win.picked
                readonly property color tone: on ? "white" : win.ink
                width: ListView.view.width; height: 32; radius: 7
                color: on ? Kirigami.Theme.highlightColor : hover.hovered ? Qt.alpha(win.ink, .06) : "transparent"
                Accessible.role: Accessible.ListItem; Accessible.name: d?.name ?? ""
                HoverHandler { id: hover }
                TapHandler { onTapped: { win.picked = line.d?.key ?? ""; win.asked = win.asked === win.picked ? win.asked : "" } }
                RowLayout {
                    anchors { fill: parent; leftMargin: 10; rightMargin: 16 }
                    spacing: 10
                    Kirigami.Icon { source: line.d?.icon || "application-x-executable"; implicitWidth: 20; implicitHeight: 20 }
                    Say { Layout.fillWidth: true; text: line.d?.name ?? ""; color: line.tone }
                    Say { Layout.preferredWidth: 90; horizontalAlignment: Text.AlignRight; text: line.d?.cpuText ?? ""; color: line.tone; font.features: ({ "tnum": 1 }) }
                    Say { Layout.preferredWidth: 100; horizontalAlignment: Text.AlignRight; text: line.d?.memText ?? ""; color: line.tone; font.features: ({ "tnum": 1 }) }
                }
            }
            Say { anchors.centerIn: parent; visible: list.count === 0; opacity: .6; text: find.text ? qsTr("Nothing found") : qsTr("No apps are open") }
        }
        Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: win.ink; opacity: .1 }
        RowLayout {
            Layout.margins: 16; spacing: 22
            RowLayout {
                spacing: 10
                Canvas {
                    id: graph
                    implicitWidth: 120; implicitHeight: 34
                    readonly property var points: win.monitor.trend
                    readonly property color pen: Kirigami.Theme.highlightColor
                    onPointsChanged: requestPaint()
                    onPenChanged: requestPaint()
                    onPaint: {
                        const c = getContext("2d"), n = points.length - 1, y = v => height - 2 - v / 100 * (height - 4)
                        c.reset(); c.beginPath()
                        points.forEach((v, i) => i ? c.lineTo(i * width / n, y(v)) : c.moveTo(0, y(v)))
                        c.lineWidth = 1.5; c.strokeStyle = pen; c.stroke()
                        c.lineTo(width, height); c.lineTo(0, height); c.closePath()
                        c.globalAlpha = .16; c.fillStyle = pen; c.fill()
                    }
                }
                ColumnLayout {
                    spacing: 0
                    Say { text: qsTr("Processor"); opacity: .6 }
                    Say { text: Math.round(win.monitor.cpu) + "%"; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
                }
            }
            RowLayout {
                spacing: 10
                Rectangle {
                    implicitWidth: 120; implicitHeight: 8; radius: 4; color: Qt.alpha(win.ink, .12)
                    Rectangle { height: 8; radius: 4; width: Math.max(8, parent.width * win.monitor.used); color: win.monitor.used > .9 ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.highlightColor }
                }
                ColumnLayout {
                    spacing: 0
                    Say { text: qsTr("Memory"); opacity: .6 }
                    Say { text: win.monitor.memText; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
                }
            }
            Item { Layout.fillWidth: true }
            Push {
                text: win.row && win.asked === win.picked ? qsTr("Force quit") : qsTr("Quit")
                enabled: win.row !== null && win.row.mine
                onClicked: { win.monitor.stop(win.row.ids, win.asked === win.picked); win.asked = win.picked }
            }
        }
    }
}
