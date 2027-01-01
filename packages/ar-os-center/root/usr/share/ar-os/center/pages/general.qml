// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("General")
    Card {
        Entry { go: true; icon: "ar-page-about"; title: qsTr("About this computer"); onClicked: page.app.page = "about" }
        Entry { go: true; icon: "ar-page-update"; title: qsTr("Updates"); onClicked: page.app.page = "updates" }
        Entry { go: true; icon: "ar-page-check"; title: qsTr("Check my computer"); onClicked: page.app.page = "check" }
    }
    Card {
        Entry { go: true; icon: "preferences-desktop-locale"; title: qsTr("Language and region"); onClicked: page.center.kcm("kcm_regionandlang") }
        Entry { go: true; icon: "preferences-system-time"; title: qsTr("Date and time"); onClicked: page.center.kcm("kcm_clock") }
        Entry { go: true; icon: "preferences-system-users"; title: qsTr("Users"); onClicked: page.center.kcm("kcm_users") }
        Entry { go: true; icon: "preferences-desktop-peripherals"; title: qsTr("Printers"); onClicked: page.center.kcm("kcm_printer_manager") }
    }
    Card {
        Entry { go: true; icon: "preferences-desktop-default-applications"; title: qsTr("Default apps"); text: qsTr("Your browser, mail and music player"); onClicked: page.center.kcm("kcm_componentchooser") }
        Entry { go: true; icon: "preferences-system-session-services"; title: qsTr("Start with the computer"); text: qsTr("Apps that open when you log in"); onClicked: page.center.kcm("kcm_autostart") }
        Entry { go: true; icon: "preferences-desktop-search"; title: qsTr("File search"); onClicked: page.center.kcm("kcm_baloofile") }
        Entry { go: true; icon: "preferences-system-disks"; title: qsTr("Disks"); onClicked: page.center.open("disks") }
        Entry { go: true; icon: "timeshift"; title: qsTr("Backups"); text: qsTr("Go back to yesterday if an update misbehaves"); onClicked: page.center.open("backup") }
    }
    Card {
        Entry { go: true; icon: "ar-page-tips"; title: qsTr("Welcome and first steps"); onClicked: page.app.page = "welcome" }
        Entry { go: true; icon: "preferences-system"; title: qsTr("Advanced settings"); text: qsTr("Everything KDE Plasma can do, for experts"); onClicked: page.center.open("advanced") }
    }
}
