// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    readonly property bool live: center.system.live
    title: live ? qsTr("Try AR OS") : qsTr("Welcome to AR OS")
    lead: live ? qsTr("You are running AR OS from the USB stick. Nothing on this computer changes until you choose Install.") : qsTr("Your computer is ready. Here are a few things people like to do first.")
    Card {
        Entry { go: true; iconSize: 40; icon: "ar-look"; strong: true; title: qsTr("Choose your look"); text: qsTr("Light, dark or automatic, classic or glass, and your colour"); onClicked: page.app.page = "look" }
        Entry { go: true; iconSize: 40; icon: "ar-page-check"; strong: true; title: qsTr("Check my computer"); text: qsTr("See whether every part works"); onClicked: page.app.page = "check" }
        Entry { go: true; iconSize: 40; icon: "ar-windows-apps"; strong: true; title: qsTr("Windows apps, games and Office"); text: qsTr("Run .exe files, get Steam or LibreOffice"); onClicked: page.app.page = "extras" }
        Entry { go: true; iconSize: 40; icon: "plasmadiscover"; strong: true; title: qsTr("Get apps"); text: qsTr("Browse thousands in Software"); onClicked: page.center.open("software") }
        Entry { go: true; iconSize: 40; icon: "timeshift"; strong: true; title: qsTr("Set up backups"); text: qsTr("Undo a bad update in minutes"); onClicked: page.center.open("backup") }
        Entry { go: true; iconSize: 40; icon: "kdeconnect"; strong: true; title: qsTr("Connect your phone"); text: qsTr("Share files and notifications"); onClicked: page.app.page = "protection" }
        Entry { go: true; iconSize: 40; icon: "ar-tips"; strong: true; title: qsTr("Learn the basics"); text: qsTr("From Windows or a Mac"); onClicked: page.app.page = "tips" }
    }
}
