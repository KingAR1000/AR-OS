// SPDX-License-Identifier: GPL-3.0-or-later
// Dark on a light wallpaper, and white in dark mode and while the password is asked, when the wallpaper is darkened.
// The clock of the lock screen, the same as on the login screen: always hours and minutes, never AM or PM.
import QtQuick
import QtQuick.Layouts
import QtQuick.Window

ColumnLayout {
    id: root
    property bool shaded: false
    readonly property bool dark: !shaded && Application.styleHints.colorScheme === Qt.ColorScheme.Light
    readonly property color glow: dark ? "#90FFFFFF" : "#A0000000"
    property color ink: dark ? "#1D1D1F" : "#FFFFFF"
    Behavior on ink { ColorAnimation { duration: 300 } }
    readonly property real u: Math.max(.7, Screen.height / 1080)
    spacing: -4 * u
    Timer {
        interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: { const n = new Date(); time.text = Qt.formatTime(n, "HH:mm"); date.text = n.toLocaleDateString(Qt.locale(), "dddd, d MMMM") }
    }
    Text { id: date; color: root.ink; opacity: .92; textFormat: Text.PlainText; font { family: "Inter"; pixelSize: 21 * root.u; weight: Font.DemiBold } Layout.alignment: Qt.AlignHCenter }
    Text { id: time; color: root.ink; opacity: .96; textFormat: Text.PlainText; font { family: "Inter"; pixelSize: 96 * root.u; weight: Font.Bold; letterSpacing: -3 * root.u } Layout.alignment: Qt.AlignHCenter }
}
