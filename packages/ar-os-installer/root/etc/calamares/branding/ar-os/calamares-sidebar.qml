// SPDX-License-Identifier: GPL-3.0-or-later
// The list of installer steps.
import QtQuick
import QtQuick.Layouts
import io.calamares.core 1.0
import io.calamares.ui 1.0

Rectangle {
    id: bar
    readonly property color accent: Branding.styleString(Branding.SidebarBackgroundCurrent)
    readonly property color ink: Branding.styleString(Branding.SidebarText)
    readonly property int step: ViewManager.currentStepIndex
    anchors.fill: parent
    color: Branding.styleString(Branding.SidebarBackground)

    Rectangle { anchors { top: parent.top; bottom: parent.bottom; right: parent.right } width: 1; color: bar.ink; opacity: .12 }

    ColumnLayout {
        anchors { fill: parent; margins: 14 }
        spacing: 2
        Image {
            source: "file:" + Branding.imagePath(Branding.ProductLogo)
            sourceSize: Qt.size(128, 128)
            Layout.preferredWidth: 60; Layout.preferredHeight: 60
            Layout.topMargin: 6; Layout.leftMargin: 4; Layout.bottomMargin: 18
            mipmap: true
            Accessible.ignored: true
        }
        Repeater {
            model: ViewManager
            Item {
                id: row
                required property int index
                required property string display
                readonly property bool done: index < bar.step
                readonly property bool current: index === bar.step
                Layout.fillWidth: true
                implicitHeight: 34
                Accessible.role: Accessible.ListItem
                Accessible.name: display
                Rectangle { anchors.fill: parent; radius: 8; color: bar.accent; visible: row.current }
                Rectangle {
                    id: mark
                    x: 10; anchors.verticalCenter: parent.verticalCenter
                    width: 16; height: 16; radius: 8
                    color: row.done ? bar.accent : "transparent"
                    border { width: row.done ? 0 : 1.5; color: row.current ? "white" : Qt.alpha(bar.ink, .35) }
                    Rectangle { anchors.centerIn: parent; width: 6; height: 6; radius: 3; color: "white"; visible: row.current }
                    Text { anchors.centerIn: parent; text: "✓"; color: "white"; font { pixelSize: 11; bold: true } visible: row.done }
                }
                Text {
                    anchors { left: mark.right; leftMargin: 10; right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter }
                    text: row.display
                    elide: Text.ElideRight
                    color: row.current ? "white" : bar.ink
                    opacity: row.current || row.done ? 1 : .7
                    font { family: "Inter"; pixelSize: 13; weight: row.current ? Font.DemiBold : Font.Medium }
                }
            }
        }
        Item { Layout.fillHeight: true }
    }
}
