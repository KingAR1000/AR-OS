// SPDX-License-Identifier: GPL-3.0-or-later
// The clock of the lock screen, the same as on the login screen: always hours and minutes, never AM or PM.
import QtQuick
import QtQuick.Layouts
import QtQuick.Window

ColumnLayout {
    readonly property real u: Math.max(.7, Screen.height / 1080)
    spacing: -4 * u
    Timer {
        interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: { const n = new Date(); time.text = Qt.formatTime(n, "HH:mm"); date.text = n.toLocaleDateString(Qt.locale(), "dddd, d MMMM") }
    }
    Text { id: date; color: "white"; opacity: .92; textFormat: Text.PlainText; font { family: "Inter"; pixelSize: 21 * parent.u; weight: Font.DemiBold } Layout.alignment: Qt.AlignHCenter }
    Text { id: time; color: "white"; opacity: .96; textFormat: Text.PlainText; font { family: "Inter"; pixelSize: 96 * parent.u; weight: Font.Bold; letterSpacing: -3 * parent.u } Layout.alignment: Qt.AlignHCenter }
}
