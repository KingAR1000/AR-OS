// SPDX-License-Identifier: GPL-3.0-or-later
// The network menu of the menu bar: what you are connected to, and the networks around you.
import QtQuick
import QtQuick.Controls.Basic as C
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.networkmanager as NMQt
import org.kde.plasma.networkmanagement as PlasmaNM
import org.kde.plasma.plasma5support as P5Support
import "file:///usr/share/ar-os/kde/bits"
import "file:///usr/share/ar-os/words.js" as Words

Item {
    id: full
    required property PlasmaNM.Handler nmHandler
    required property PlasmaNM.NetworkStatus nmStatus
    property PlasmaNM.NetworkModel connectionModel: null     // main.qml looks at it while a password is typed
    readonly property int tidyWidth: 300                     // the menu bar makes the pop-up this large, see ar-kde-parts
    readonly property int tidyHeight: all.implicitHeight + 8
    property string asking: ""
    property string trying: ""
    property string trouble: ""
    property bool begun: false
    readonly property bool plane: PlasmaNM.Configuration.airplaneModeEnabled
    readonly property bool radio: radios.wirelessEnabled && !plane

    PlasmaNM.EnabledConnections { id: radios }
    PlasmaNM.AvailableDevices { id: devices }
    PlasmaNM.AppletProxyModel { id: shown; sourceModel: full.connectionModel }
    Component { id: maker; PlasmaNM.NetworkModel {} }
    P5Support.DataSource { id: shell; engine: "executable"; onNewData: s => disconnectSource(s) }
    Connections { target: full.nmHandler; function onConnectionActivationFailed(path, message) { full.trouble = message } }
    function open() { nmHandler.requestScan(); trouble = ""; asking = ""; if (!connectionModel) connectionModel = maker.createObject(full) }
    Connections {
        target: mainWindow
        function onExpandedChanged() {
            if (mainWindow.expanded) return full.open()
            if (full.connectionModel) { full.connectionModel.destroy(); full.connectionModel = null }
        }
    }
    Component.onCompleted: if (mainWindow.expanded) open()

    ColumnLayout {
        id: all
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 4 }
        spacing: 2
        Head {
            text: devices.wirelessDeviceAvailable ? "Wi-Fi" : Words.t("Network")
            switchable: devices.wirelessDeviceAvailable
            on: full.radio
            enabled: radios.wirelessHwEnabled && !full.plane
            onAsked: to => full.nmHandler.enableWireless(to)
        }
        Text {
            visible: text !== ""
            Layout.fillWidth: true; Layout.leftMargin: 8; Layout.rightMargin: 8
            text: full.trouble || (full.plane ? Words.t("Airplane mode is on") : devices.wirelessDeviceAvailable && !radios.wirelessHwEnabled ? Words.t("Switched off by a key on the computer") : list.count === 0 ? (full.radio && devices.wirelessDeviceAvailable ? Words.t("Looking for networks…") : Words.t("Not connected")) : "")
            color: full.trouble ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor; opacity: full.trouble ? 1 : .65
            wrapMode: Text.WordWrap; font { family: "Inter"; pixelSize: 12 }
        }
        Line {
            visible: full.nmStatus.connectivity === NMQt.NetworkManager.Portal
            sign: "internet-web-browser-symbolic"; on: true; text: Words.t("Log in to this network…")
            onClicked: { Qt.openUrlExternally(full.nmStatus.networkCheckUrl); mainWindow.expanded = false }
        }
        ListView {
            id: list
            Layout.fillWidth: true; Layout.topMargin: 2
            implicitHeight: Math.min(contentHeight, 340)
            clip: true; spacing: 1
            boundsBehavior: Flickable.StopAtBounds
            C.ScrollBar.vertical: C.ScrollBar { policy: list.contentHeight > list.height ? C.ScrollBar.AsNeeded : C.ScrollBar.AlwaysOff; width: 6 }
            model: shown
            delegate: ColumnLayout {
                id: one
                required property var model
                required property int index
                readonly property string name: model.ItemUniqueName ?? ""
                readonly property bool wireless: model.Type === PlasmaNM.Enums.Wireless
                readonly property bool on: model.ConnectionState === PlasmaNM.Enums.Activated
                readonly property bool busy: model.ConnectionState === PlasmaNM.Enums.Activating
                readonly property bool simple: [PlasmaNM.Enums.StaticWep, PlasmaNM.Enums.WpaPsk, PlasmaNM.Enums.Wpa2Psk, PlasmaNM.Enums.SAE].includes(model.SecurityType)
                readonly property bool asks: wireless && !model.Uuid && simple
                readonly property bool open: full.asking === name && asks
                width: ListView.view.width
                spacing: 2
                onOpenChanged: shown.setData(shown.index(index, 0), open, PlasmaNM.NetworkModel.DelayModelUpdatesRole)     // or the list moves while typing
                // A network that refuses would stay in the list as known and fail again and again. Forget it and ask once more.
                onBusyChanged: if (full.trying === name) { if (busy) full.begun = true; else if (full.begun) settle.restart() }
                onOnChanged: if (on && full.trying === name) full.trying = ""
                Timer {
                    id: settle; interval: 700
                    onTriggered: {
                        if (one.on || one.busy || full.trying !== one.name) return
                        full.trouble = Words.t("Could not connect to %1. Check the password.", one.name)
                        full.trying = ""; full.asking = one.name
                        if (one.model.Uuid) full.nmHandler.removeConnection(one.model.ConnectionPath)
                    }
                }
                function join() {
                    const net = full.nmHandler
                    full.trouble = ""
                    if (on || busy) { full.trying = ""; net.deactivateConnection(model.ConnectionPath, model.DevicePath) }
                    else if (model.Uuid) net.activateConnection(model.ConnectionPath, model.DevicePath, model.SpecificPath)
                    else if (asks && !open) { full.asking = name; secret.forceActiveFocus() }
                    else if (!asks) net.addAndActivateConnection(model.DevicePath, model.SpecificPath)
                    else if (secret.text.length > 4) {
                        full.trying = name; full.begun = false
                        net.addAndActivateConnection(model.DevicePath, model.SpecificPath, secret.text); full.asking = ""; secret.text = ""
                    }
                }
                Line {
                    id: row
                    sign: one.model.ConnectionIcon + "-symbolic"
                    text: one.name; on: one.on
                    more: one.on ? (hovered ? Words.t("Click to disconnect") : Words.t("Connected")) : one.busy ? Words.t("Connecting…") : ""
                    onClicked: one.open ? full.asking = "" : one.join()
                    end: Kirigami.Icon { visible: one.wireless && one.model.SecurityType !== PlasmaNM.Enums.NoneSecurity; source: "object-locked-symbolic"; isMask: true; color: row.ink; opacity: .5; implicitWidth: 13; implicitHeight: 13; roundToIconSize: false }
                }
                RowLayout {
                    visible: one.open; spacing: 6
                    Layout.leftMargin: 40; Layout.rightMargin: 8; Layout.bottomMargin: 6
                    C.TextField {
                        id: secret
                        Layout.fillWidth: true; implicitHeight: 30
                        echoMode: TextInput.Password; placeholderText: Words.t("Password"); placeholderTextColor: Qt.alpha(row.ink, .5)
                        inputMethodHints: Qt.ImhHiddenText | Qt.ImhSensitiveData | Qt.ImhNoAutoUppercase | Qt.ImhNoPredictiveText
                        color: row.ink; selectionColor: Kirigami.Theme.highlightColor; leftPadding: 12; font { family: "Inter"; pixelSize: 13 }
                        background: Rectangle { radius: 15; color: Qt.alpha(row.ink, .08); border { width: 1; color: secret.activeFocus ? Kirigami.Theme.highlightColor : Qt.alpha(row.ink, .15) } }
                        onAccepted: one.join()
                        Keys.onEscapePressed: full.asking = ""
                    }
                    C.AbstractButton {
                        id: go
                        enabled: secret.text.length > 4; opacity: enabled ? 1 : .45
                        implicitHeight: 30; implicitWidth: label.implicitWidth + 26
                        text: Words.t("Join"); onClicked: one.join()
                        background: Rectangle { radius: 15; color: Kirigami.Theme.highlightColor }
                        contentItem: Text { id: label; text: go.text; color: "white"; font { family: "Inter"; pixelSize: 13; weight: Font.DemiBold } horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                    }
                }
            }
        }
        Rule {}
        Line { text: Words.t("Network settings…"); onClicked: { shell.connectSource("setsid -f ar-center --page wifi >/dev/null 2>&1"); mainWindow.expanded = false } }
    }
}
