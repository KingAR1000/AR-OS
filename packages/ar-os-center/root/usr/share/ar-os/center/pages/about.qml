// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    topics: ["me"]
    readonly property var sys: center.system
    ColumnLayout {
        Layout.alignment: Qt.AlignHCenter; spacing: 3; Layout.topMargin: 8; Layout.bottomMargin: 10
        Kirigami.Icon { source: "ar-os-logo"; implicitWidth: 96; implicitHeight: 96; roundToIconSize: false; Layout.alignment: Qt.AlignHCenter }
        Text { text: page.sys.os; Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 8; color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 26; weight: Font.Bold; letterSpacing: -0.4 } }
        Text { text: qsTr("Made by AR. Based on Debian 13 “Trixie”."); Layout.alignment: Qt.AlignHCenter; color: page.dim; font: Kirigami.Theme.defaultFont }
    }
    Card {
        Entry { title: qsTr("Name"); value: page.center.data.me.host ?? "" }
        Entry { title: qsTr("Processor"); value: page.sys.cpu }
        Entry { title: qsTr("Memory"); value: page.sys.ram }
        Entry { title: qsTr("Storage"); value: page.sys.disk }
        Entry { title: "Linux"; value: page.sys.kernel }
    }
    Card {
        Entry { go: true; title: qsTr("Website"); onClicked: page.center.open("website") }
        Entry { go: true; title: qsTr("About the maker"); onClicked: page.center.open("maker") }
        Entry { go: true; title: qsTr("Source code"); onClicked: page.center.open("source") }
        Entry { go: true; title: qsTr("Credits and licences"); onClicked: page.center.open("credits") }
        Entry { go: true; title: qsTr("Get help"); onClicked: page.center.open("help") }
    }
    Hint { text: qsTr("AR OS is free software under the GNU GPL, version 3 or later. It stands on the work of Debian, KDE, GNU, the Linux kernel and thousands of volunteers. AR OS is an independent project and is not endorsed by Debian or KDE.") }
}
