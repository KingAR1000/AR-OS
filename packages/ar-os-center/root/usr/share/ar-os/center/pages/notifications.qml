// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

import org.kde.notificationmanager as Notify

Page {
    id: page
    title: qsTr("Notifications")
    Notify.Settings { id: n }
    readonly property bool quiet: !isNaN(n.notificationsInhibitedUntil.getTime()) && n.notificationsInhibitedUntil > new Date()
    Card {
        Entry {
            title: qsTr("Do Not Disturb"); text: page.quiet ? qsTr("On. Messages wait quietly in the list.") : ""; strong: true; icon: "preferences-desktop-notification-bell"
            Pick {
                visible: !page.quiet; choices: [[0, qsTr("Off")], [1, qsTr("For 1 hour")], [4, qsTr("For 4 hours")], [12, qsTr("Until tomorrow")], [9999, qsTr("Until I turn it off")]]; value: 0
                onChosen: to => { const d = new Date(); if (to === 12) { d.setDate(d.getDate() + 1); d.setHours(8, 0, 0) } else d.setHours(d.getHours() + to); n.notificationsInhibitedUntil = d; n.save() }
            }
            Push { visible: page.quiet; text: qsTr("Turn off"); onClicked: { n.notificationsInhibitedUntil = new Date(NaN); n.revokeApplicationInhibitions(); n.save() } }
        }
        Entry { title: qsTr("Quiet while I share my screen"); Toggle { on: n.inhibitNotificationsWhenScreenSharing; onAsked: to => { n.inhibitNotificationsWhenScreenSharing = to; n.save() } } }
        Entry { title: qsTr("Quiet while the screen is copied to a projector"); Toggle { on: n.inhibitNotificationsWhenScreensMirrored; onAsked: to => { n.inhibitNotificationsWhenScreensMirrored = to; n.save() } } }
    }
    Card {
        Entry { title: qsTr("Where they appear"); Pick { choices: [[3, qsTr("Top right")], [2, qsTr("Top middle")], [1, qsTr("Top left")], [6, qsTr("Bottom right")], [5, qsTr("Bottom middle")], [4, qsTr("Bottom left")], [0, qsTr("Near the bell")]]; value: n.popupPosition; onChosen: to => { n.popupPosition = to; n.save() } } }
        Entry { title: qsTr("How long they stay"); Pick { choices: [[3000, qsTr("3 seconds")], [5000, qsTr("5 seconds")], [8000, qsTr("8 seconds")], [15000, qsTr("15 seconds")]]; value: n.popupTimeout; onChosen: to => { n.popupTimeout = to; n.save() } } }
        Entry { title: qsTr("Show progress of copying and downloading"); Toggle { on: n.jobsInNotifications; onAsked: to => { n.jobsInNotifications = to; n.save() } } }
    }
    Card { Entry { go: true; title: qsTr("Choose for each app"); onClicked: page.center.kcm("kcm_notifications") } }
}
