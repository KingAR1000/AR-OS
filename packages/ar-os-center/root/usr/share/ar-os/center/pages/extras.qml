// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Apps and extras")
    lead: qsTr("Add what you need, remove what you don't. AR OS itself is free software; the few items that are not are marked.")
    Card {
        Repeater {
            model: page.center.features.filter(f => f.id !== "mac-keys")
            Entry {
                id: one
                required property var modelData
                icon: modelData.icon; iconSize: 36; strong: true; title: qsTr(modelData.name); text: qsTr(modelData.summary) + (modelData.details ? " " + qsTr(modelData.details) : "")
                badge: modelData.free ? "" : qsTr("Not free software")
                Text { visible: !one.modelData.installed && one.modelData.download_mb > 0; text: one.modelData.download_mb >= 1000 ? (one.modelData.download_mb / 1000).toFixed(1) + " GB" : one.modelData.download_mb + " MB"; color: page.dim; font: Kirigami.Theme.defaultFont }
                QQC.BusyIndicator { visible: page.center.busy === one.modelData.id; running: visible; implicitWidth: 26; implicitHeight: 26 }
                Push {
                    visible: page.center.busy !== one.modelData.id
                    enabled: page.center.busy === "" && !(one.modelData.installed && one.modelData.release)
                    text: one.modelData.installed ? (one.modelData.release ? qsTr("Installed") : qsTr("Remove")) : qsTr("Get")
                    Accessible.name: text + " " + one.title
                    onClicked: page.center.setFeature(one.modelData.id, !one.modelData.installed)
                }
            }
        }
    }
    Card { Entry { go: true; icon: "plasmadiscover"; title: qsTr("Thousands of other apps"); text: qsTr("In Software, checked and updated for you"); onClicked: page.center.open("software") } }
}
