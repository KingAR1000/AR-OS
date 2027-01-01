// SPDX-License-Identifier: GPL-3.0-or-later
// The clock of the lock screen, the same as on the login screen: always hours and minutes, never AM or PM.
import QtQuick
import QtQuick.Layouts

ColumnLayout {
    id: root
    property real u: 1
    property color ink: "#FFFFFF"
    spacing: 0
    Behavior on ink { ColorAnimation { duration: 200 } }
    Timer {
        interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: { const n = new Date(); time.text = Qt.formatTime(n, "HH:mm"); date.text = n.toLocaleDateString(Qt.locale(), "dddd, d MMMM") }
    }
    Text { id: date; color: root.ink; opacity: .92; textFormat: Text.PlainText; font { family: "Inter"; pixelSize: 21 * root.u; weight: Font.DemiBold } Layout.alignment: Qt.AlignHCenter }
    Text { id: time; color: root.ink; opacity: .96; textFormat: Text.PlainText; font { family: "Inter"; pixelSize: 96 * root.u; weight: Font.Bold; letterSpacing: -3 * root.u } Layout.alignment: Qt.AlignHCenter }
}
