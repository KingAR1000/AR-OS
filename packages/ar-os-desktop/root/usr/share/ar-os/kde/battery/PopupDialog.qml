// SPDX-License-Identifier: GPL-3.0-or-later
// The battery menu of the menu bar: how full it is, for how long, and how the computer uses it.
import QtQuick
import QtQuick.Layouts
import org.kde.coreaddons as KCoreAddons
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.private.battery
import "file:///usr/share/ar-os/kde/bits"
import "file:///usr/share/ar-os/words.js" as Words

Item {
    id: dialog
    // Filled in by KDE's main.qml.
    property var model
    property bool pluggedIn
    property int chargeStopThreshold
    property bool isManuallyInhibited
    property bool isManuallyInhibitedError
    property var remainingTime
    property bool profilesInstalled
    property string activeProfile
    property string activeProfileError
    property var profiles: []
    property bool isTlpInstalled
    property var inhibitions: []
    property var blockedInhibitions: []
    property bool inhibitsLidAction
    property string inhibitionReason
    property string degradationReason
    property var profileHolds: []
    signal inhibitionChangeRequested(bool inhibit)
    signal activateProfileRequested(string profile)

    readonly property int tidyWidth: 280
    readonly property int tidyHeight: all.implicitHeight + 8
    readonly property color ink: Kirigami.Theme.textColor
    readonly property var names: ({ "power-saver": Words.t("Save battery"), "balanced": Words.t("Balanced"), "performance": Words.t("Fast") })
    readonly property var signs: ({ "power-saver": "battery-profile-powersave-symbolic", "balanced": "speedometer-symbolic", "performance": "battery-profile-performance-symbolic" })
    readonly property var apps: inhibitions.filter(i => i.Name).map(i => i.PrettyName || i.Name)
    P5Support.DataSource { id: shell; engine: "executable"; onNewData: s => disconnectSource(s) }

    component Small: Text { Layout.fillWidth: true; Layout.leftMargin: 8; Layout.rightMargin: 8; visible: text !== ""; color: dialog.ink; opacity: .65; wrapMode: Text.WordWrap; textFormat: Text.PlainText; font { family: "Inter"; pixelSize: 12 } }

    ColumnLayout {
        id: all
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 4 }
        spacing: 2
        RowLayout {
            visible: dialog.model?.hasBatteries ?? false
            Layout.fillWidth: true
            Head { text: Words.t("Battery") }
            Text { Layout.rightMargin: 8; text: (dialog.model?.percent ?? 0) + "%"; color: dialog.ink; opacity: .65; font { family: "Inter"; pixelSize: 13; features: { "tnum": 1 } } }
        }
        Small {
            visible: dialog.model?.hasBatteries ?? false
            readonly property string time: dialog.remainingTime > 0 ? KCoreAddons.Format.formatDuration(dialog.remainingTime, KCoreAddons.FormatTypes.HideSeconds) : ""
            text: !dialog.model ? "" : dialog.model.state === BatteryControlModel.FullyCharged ? Words.t("Full")
                : dialog.model.state === BatteryControlModel.Charging ? (time ? Words.t("Charging, full in %1", time) : Words.t("Charging"))
                : dialog.pluggedIn ? Words.t("Plugged in, not charging") : time ? Words.t("%1 left", time) : Words.t("On battery")
        }
        Repeater {          // mouse, keyboard, headphones
            model: dialog.model
            Small { required property var model; visible: !model.IsPowerSupply; text: visible ? (model.PrettyName || Words.t("Device")) + "  " + model.Percent + "%" : "" }
        }
        Rule { visible: power.visible && (dialog.model?.hasBatteries ?? false) }
        Head { id: power; visible: dialog.profiles.length > 1; small: true; text: Words.t("Power use") }
        Repeater {
            model: dialog.profiles.length > 1 ? dialog.profiles : []
            Line {
                required property string modelData
                sign: dialog.signs[modelData] ?? "speedometer-symbolic"
                text: dialog.names[modelData] ?? modelData
                on: dialog.activeProfile === modelData
                onClicked: dialog.activateProfileRequested(modelData)
            }
        }
        Small { text: dialog.activeProfileError || (dialog.degradationReason ? Words.t("Slower for now, because the computer is warm or on your lap.") : ""); Layout.topMargin: 2 }
        Rule {}
        Head { text: Words.t("Keep the screen on"); switchable: true; on: dialog.isManuallyInhibited; onAsked: to => dialog.inhibitionChangeRequested(to) }
        Small { text: dialog.apps.length ? Words.t("Kept awake by %1", [...new Set(dialog.apps)].join(", ")) : "" }
        Rule {}
        Line { text: Words.t("Battery settings…"); onClicked: { shell.connectSource("setsid -f ar-center --page power >/dev/null 2>&1"); batterymonitor.expanded = false } }
    }
}
