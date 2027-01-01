// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Lock screen and login")
    topics: ["power"]
    readonly property var s: center.data.power
    Card {
        Entry { title: qsTr("Lock the screen by itself"); Pick { choices: [[0, qsTr("Never")], [1, qsTr("After 1 minute")], [5, qsTr("After %1 minutes").arg(5)], [10, qsTr("After %1 minutes").arg(10)], [15, qsTr("After %1 minutes").arg(15)], [30, qsTr("After %1 minutes").arg(30)], [60, qsTr("After 1 hour")]]; value: page.s.lock; onChosen: to => page.center.act("lock.set", ["after", to]) } }
        Entry { title: qsTr("Ask for the password after sleep"); Toggle { on: page.s.wake ?? true; onAsked: to => page.center.act("lock.set", ["wake", to]) } }
        Entry { title: qsTr("Password needed"); text: qsTr("Time to move the mouse before the password is asked"); Pick { choices: [[0, qsTr("At once")], [5, qsTr("After %1 seconds").arg(5)], [30, qsTr("After %1 seconds").arg(30)], [60, qsTr("After 1 minute")], [300, qsTr("After %1 minutes").arg(5)]]; value: page.s.grace; onChosen: to => page.center.act("lock.set", ["grace", to]) } }
    }
    Card {
        Entry { go: true; title: qsTr("Password, picture and fingerprint"); onClicked: page.center.kcm("kcm_users") }
        Entry { go: true; title: qsTr("Login screen"); text: qsTr("Log in without a password, and who is shown"); onClicked: page.center.kcm("kcm_sddm") }
        Entry { go: true; title: qsTr("Look of the lock screen"); onClicked: page.center.kcm("kcm_screenlocker") }
    }
}
