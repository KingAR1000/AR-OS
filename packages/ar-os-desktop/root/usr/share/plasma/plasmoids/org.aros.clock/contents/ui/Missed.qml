// SPDX-License-Identifier: GPL-3.0-or-later
// What came in while you were busy, newest first. A click opens it, the cross removes it.
import QtQuick
import QtQuick.Controls.Basic as C
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.notificationmanager as NotificationManager
import "file:///usr/share/ar-os/words.js" as Words

ColumnLayout {
    id: missed
    property date now: new Date()
    signal done()
    readonly property color ink: Kirigami.Theme.textColor
    spacing: 8

    NotificationManager.Settings { id: settings }
    NotificationManager.Notifications {
        id: box
        showExpired: true; showDismissed: true; showJobs: false
        sortMode: NotificationManager.Notifications.SortByDate
        groupMode: NotificationManager.Notifications.GroupDisabled
        urgencies: NotificationManager.Notifications.CriticalUrgency | NotificationManager.Notifications.NormalUrgency
        blacklistedDesktopEntries: settings.historyBlacklistedApplications
        blacklistedNotifyRcNames: settings.historyBlacklistedServices
        Component.onDestruction: lastRead = undefined       // everything was seen
    }
    function ago(t) {
        const m = Math.floor((now.getTime() - t.getTime()) / 60000)
        return m < 1 ? Words.t("now") : m < 60 ? Words.t("%1 min", m) : t.toDateString() === now.toDateString() ? Qt.formatTime(t, "HH:mm") : t.toLocaleDateString(Qt.locale(), "d MMM")
    }

    component Label: Text {
        color: missed.ink; textFormat: Text.PlainText; elide: Text.ElideRight
        font { family: "Inter"; pixelSize: 12 }
        renderType: Text.NativeRendering
    }
    RowLayout {
        Layout.fillWidth: true; Layout.leftMargin: 8; Layout.rightMargin: 4
        Label { Layout.fillWidth: true; text: Words.t("Notifications"); font { pixelSize: 13; weight: Font.DemiBold } }
        MouseArea {
            visible: list.count > 0
            implicitWidth: clear.implicitWidth + 16; implicitHeight: 24; hoverEnabled: true
            Accessible.role: Accessible.Button; Accessible.name: clear.text
            Rectangle { anchors.fill: parent; radius: 12; color: Qt.alpha(missed.ink, parent.containsPress ? .18 : parent.containsMouse ? .13 : .07) }
            Label { id: clear; anchors.centerIn: parent; text: Words.t("Clear"); font.weight: Font.Medium }
            onClicked: box.clear(NotificationManager.Notifications.ClearExpired)
        }
    }
    Label { visible: list.count === 0; Layout.leftMargin: 8; Layout.bottomMargin: 4; text: Words.t("Nothing new"); opacity: .6 }
    ListView {
        id: list
        visible: count > 0
        Layout.fillWidth: true
        implicitHeight: Math.min(contentHeight, 292)
        clip: contentHeight > height; spacing: 6
        boundsBehavior: Flickable.StopAtBounds
        C.ScrollBar.vertical: C.ScrollBar { policy: list.contentHeight > list.height ? C.ScrollBar.AsNeeded : C.ScrollBar.AlwaysOff; width: 6 }
        model: box
        delegate: Rectangle {
            id: card
            required property int index
            required property var model
            readonly property string body: (model.body || "").replace(/<br\s*\/?>/gi, " ").replace(/<[^>]*>/g, "").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, "\"").replace(/&amp;/g, "&").trim()
            width: ListView.view.width; height: text.implicitHeight + 20; radius: 11
            color: Qt.alpha(missed.ink, hover.hovered ? .11 : .07)
            HoverHandler { id: hover }
            MouseArea {
                anchors.fill: parent
                onClicked: {
                    const at = box.index(card.index, 0)
                    if (card.model.hasDefaultAction) { box.invokeDefaultAction(at, NotificationManager.Notifications.None); missed.done() }
                    box.close(at)
                }
            }
            Kirigami.Icon { id: pic; x: 10; y: 10; width: 30; height: 30; source: card.model.image || card.model.iconName || card.model.applicationIconName || "preferences-desktop-notification" }
            ColumnLayout {
                id: text
                anchors { left: pic.right; right: parent.right; top: parent.top; leftMargin: 10; rightMargin: 10; topMargin: 10 }
                spacing: 1
                RowLayout {
                    Layout.fillWidth: true
                    Label { Layout.fillWidth: true; text: card.model.summary || card.model.applicationName || ""; font.weight: Font.DemiBold }
                    Label { visible: !hover.hovered; text: missed.ago(card.model.updated && !isNaN(card.model.updated) ? card.model.updated : card.model.created); opacity: .55; font.pixelSize: 11 }
                    Item {
                        visible: hover.hovered; implicitWidth: 16; implicitHeight: 14
                        Kirigami.Icon { anchors.centerIn: parent; width: 14; height: 14; source: "window-close-symbolic" }
                        MouseArea { anchors.fill: parent; anchors.margins: -6; Accessible.role: Accessible.Button; Accessible.name: Words.t("Close"); onClicked: box.close(box.index(card.index, 0)) }
                    }
                }
                Label { Layout.fillWidth: true; visible: text !== ""; text: card.body; wrapMode: Text.Wrap; maximumLineCount: 2; opacity: .8 }
            }
        }
    }
    Rectangle { Layout.fillWidth: true; Layout.leftMargin: 8; Layout.rightMargin: 8; Layout.topMargin: 2; implicitHeight: 1; color: missed.ink; opacity: .12 }
}
