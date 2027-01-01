// SPDX-License-Identifier: GPL-3.0-only
// A notification: the picture of the app on the left, the message beside it. The buttons show under the pointer.
// The logic around it is KDE's (Kai Uwe Broulik and others), this file is only its face.
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami
import org.kde.kquickcontrolsaddons as KQuickControlsAddons
import org.kde.notificationmanager as NotificationManager
import org.kde.plasma.components as PlasmaComponents3
import "../components" as Components
import "file:///usr/share/ar-os/words.js" as Words

BaseDelegate {
    id: note
    body: words
    icon: picture
    footer: more.item
    columns: 2
    columnSpacing: 12; rowSpacing: 0
    Layout.preferredWidth: more.item?.implicitWidth ?? -1
    Accessible.role: Accessible.Notification

    readonly property var job: modelInterface.jobDetails
    readonly property string rest: {        // how long a copy still takes
        if (modelInterface.jobState !== NotificationManager.Notifications.JobStateRunning || !job || !job.speed) return ""
        const s = (job.totalBytes - job.processedBytes) / job.speed
        return s < 1 ? "" : s < 60 ? Words.t("%1 s left", Math.round(s)) : s < 3600 ? Words.t("%1 min left", Math.round(s / 60)) : Words.t("%1 h left", Math.round(s / 3600))
    }
    HoverHandler { id: hover }

    component Tiny: T.Button {
        id: tiny
        property string sign
        implicitWidth: 22; implicitHeight: 22
        hoverEnabled: true
        opacity: hover.hovered || visualFocus ? 1 : 0
        Accessible.name: text
        background: Rectangle { radius: 11; color: Qt.alpha(Kirigami.Theme.textColor, tiny.down ? .24 : tiny.hovered ? .18 : .1) }
        contentItem: Item { Kirigami.Icon { anchors.centerIn: parent; width: 12; height: 12; source: tiny.sign } }
        PlasmaComponents3.ToolTip { text: tiny.text }
    }

    Components.Icon {
        id: picture
        modelInterface: note.modelInterface
        Layout.rowSpan: 3; Layout.topMargin: 2; Layout.bottomMargin: 2
        implicitWidth: 40; implicitHeight: 40
        source: modelInterface.icon || modelInterface.applicationIconSource
    }
    RowLayout {
        Layout.fillWidth: true; Layout.minimumHeight: 22
        spacing: 4
        Components.Summary {
            modelInterface: note.modelInterface
            visible: true
            readonly property string title: modelInterface.summary || modelInterface.applicationName
            text: modelInterface.jobState === NotificationManager.Notifications.JobStateStopped && modelInterface.notificationType === NotificationManager.Notifications.JobType
                ? Words.t(modelInterface.jobError ? "%1: failed" : "%1: done", title) : title
            level: 5
            maximumLineCount: 2
            font { family: "Inter"; pixelSize: 13; weight: Font.DemiBold }
        }
        Text { visible: text !== "" && !hover.hovered; text: note.rest; color: Kirigami.Theme.textColor; opacity: .6; font { family: "Inter"; pixelSize: 11 } }
        Tiny { visible: note.modelInterface.configurable; sign: "configure-symbolic"; text: Words.t("Settings"); onClicked: note.modelInterface.configureClicked() }
        Tiny { visible: note.modelInterface.dismissable; sign: "window-minimize-symbolic"; text: Words.t("Hide"); onClicked: note.modelInterface.dismissClicked() }
        Tiny { visible: note.modelInterface.closable; sign: "window-close-symbolic"; text: Words.t("Close"); onClicked: note.modelInterface.closeClicked() }
    }
    KQuickControlsAddons.MouseEventListener {
        Layout.fillWidth: true; Layout.row: 1; Layout.column: 1
        Layout.maximumHeight: Kirigami.Units.gridUnit * note.modelInterface.maximumLineCount
        implicitWidth: -1                   // the text must not decide the width, that would go in circles
        implicitHeight: scroll.implicitHeight
        visible: note.hasBodyText
        onClicked: if (note.modelInterface.hasDefaultAction) note.modelInterface.defaultActionInvoked()
        PlasmaComponents3.ScrollView {
            id: scroll
            anchors.fill: parent
            contentWidth: words.width
            PlasmaComponents3.ScrollBar.vertical.visible: words.implicitHeight > parent.Layout.maximumHeight
            PlasmaComponents3.ScrollBar.horizontal.visible: false
            Components.Body { id: words; width: scroll.contentItem.width; modelInterface: note.modelInterface; Accessible.ignored: true; opacity: .85 }
        }
    }
    Components.FooterLoader {
        id: more
        Layout.fillWidth: true; Layout.row: 2; Layout.column: 1; Layout.topMargin: visible ? 8 : 0
        modelInterface: note.modelInterface
        iconContainerItem: picture
    }
}
