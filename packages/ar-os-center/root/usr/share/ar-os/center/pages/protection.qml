// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    readonly property var sec: center.security
    title: qsTr("Privacy and protection")
    lead: qsTr("These safeguards are on from the start. AR OS collects no usage data.")
    component Status: RowLayout {
        property bool good: true
        property string no: qsTr("Off")
        spacing: 6
        Rectangle { implicitWidth: 8; implicitHeight: 8; radius: 4; color: parent.good ? "#2FB350" : page.dim; opacity: parent.good ? 1 : 0.55 }
        Text { text: parent.good ? qsTr("On") : parent.no; color: parent.good ? Kirigami.Theme.textColor : page.dim; font: Kirigami.Theme.defaultFont }
    }
    Card {
        Entry { icon: "ar-shield"; title: qsTr("Firewall"); text: qsTr("Blocks uninvited connections from other devices"); Status { good: page.sec.firewall } Push { text: qsTr("Rules…"); onClicked: page.center.kcm("kcm_firewall") } }
        Entry { icon: "ar-update"; title: qsTr("Automatic updates"); text: qsTr("AR OS, security fixes and apps update in the background; nothing restarts by itself"); Status { good: page.sec.updates } Push { text: qsTr("Updates…"); onClicked: page.app.page = "updates" } }
        Entry { icon: "ar-confine"; title: qsTr("App confinement"); text: qsTr("AppArmor limits the damage a hacked app can do"); Status { good: page.sec.apparmor } }
        Entry { icon: "ar-lock"; title: qsTr("Disk encryption"); text: page.sec.encrypted ? qsTr("A thief cannot read your files") : qsTr("Can only be chosen while installing AR OS"); Status { good: page.sec.encrypted } }
        Entry { icon: "ar-chip"; title: "Secure Boot"; text: page.sec.secureboot === "unavailable" ? qsTr("This computer does not offer it") : page.sec.secureboot === "on" ? qsTr("Only trusted systems can start") : qsTr("You can switch it on in your computer's firmware settings"); Status { good: page.sec.secureboot === "on"; no: page.sec.secureboot === "unavailable" ? qsTr("Not available") : qsTr("Off") } }
    }
    Card {
        Entry { icon: "kdeconnect"; title: qsTr("Phone connection"); text: qsTr("Share files and notifications with your phone on home networks"); Toggle { on: page.sec.phone; enabled: page.center.busy === ""; onAsked: to => page.center.setPhone(to) } Push { text: qsTr("Pair…"); enabled: page.sec.phone; onClicked: page.center.open("phone") } }
        Entry { icon: "timeshift"; title: qsTr("Backups"); text: qsTr("Go back to yesterday if an update misbehaves"); Push { text: qsTr("Set up…"); onClicked: page.center.open("backup") } }
    }
    Card {
        Entry { go: true; title: qsTr("Recently opened files"); text: qsTr("How long they are remembered, and forget them now"); onClicked: page.center.kcm("kcm_recentFiles") }
        Entry { go: true; title: qsTr("What apps from Flathub may do"); onClicked: page.center.kcm("kcm_flatpak") }
    }
}
