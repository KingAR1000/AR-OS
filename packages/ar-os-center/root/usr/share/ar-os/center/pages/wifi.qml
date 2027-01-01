// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

import org.kde.plasma.networkmanagement as PlasmaNM

Page {
    id: page
    title: qsTr("Wi-Fi and network")
    topics: ["net"]
    readonly property var net: center.data.net
    property string asking: ""          // the network whose password is being typed
    property string trouble: ""
    property string trying: ""          // the network that just got a password, until it works or refuses
    property bool begun: false
    PlasmaNM.EnabledConnections { id: radios }
    PlasmaNM.AvailableDevices { id: devices }
    PlasmaNM.NetworkModel { id: source }
    PlasmaNM.AppletProxyModel { id: shown; sourceModel: source }
    PlasmaNM.Handler {
        id: handler
        onConnectionActivationFailed: (path, message) => page.trouble = message
    }
    PlasmaNM.NetworkStatus { id: status; onActiveConnectionsChanged: page.center.load("net") }
    readonly property bool plane: PlasmaNM.Configuration.airplaneModeEnabled
    Timer { interval: 12000; repeat: true; running: page.visible && radios.wirelessEnabled; triggeredOnStart: true; onTriggered: handler.requestScan() }

    Card {
        Entry {
            title: "Wi-Fi"; icon: "preferences-system-network"; strong: true
            text: !devices.wirelessDeviceAvailable ? qsTr("This computer has no Wi-Fi that AR OS can see") : !radios.wirelessHwEnabled ? qsTr("Switched off by a key or switch on the computer itself.") : ""
            Push { visible: !devices.wirelessDeviceAvailable; text: qsTr("Check my computer"); onClicked: page.app.page = "check" }
            Toggle { visible: devices.wirelessDeviceAvailable; enabled: radios.wirelessHwEnabled && !page.plane; on: radios.wirelessEnabled && !page.plane; onAsked: to => handler.enableWireless(to) }
        }
        Entry {
            title: qsTr("Airplane mode"); text: qsTr("Switches off everything that sends or receives")
            visible: devices.wirelessDeviceAvailable || devices.modemDeviceAvailable
            Toggle { on: page.plane; onAsked: to => { handler.enableAirplaneMode(to); PlasmaNM.Configuration.airplaneModeEnabled = to } }
        }
    }
    Hint { text: page.trouble; color: Kirigami.Theme.negativeTextColor }
    Group { text: qsTr("Networks"); visible: list.count > 0 }
    Card {
        visible: list.count > 0
        Repeater {
            id: list
            model: shown
            delegate: ColumnLayout {
                id: one
                required property var model
                required property int index
                onOpenChanged: shown.setData(shown.index(index, 0), open, PlasmaNM.NetworkModel.DelayModelUpdatesRole)     // or the list moves while typing
                readonly property bool wireless: model.Type === PlasmaNM.Enums.Wireless
                readonly property bool on: model.ConnectionState === PlasmaNM.Enums.Activated
                readonly property bool busy: model.ConnectionState === PlasmaNM.Enums.Activating
                readonly property bool simple: [PlasmaNM.Enums.StaticWep, PlasmaNM.Enums.WpaPsk, PlasmaNM.Enums.Wpa2Psk, PlasmaNM.Enums.SAE].includes(model.SecurityType)
                readonly property bool asks: wireless && !model.Uuid && simple
                readonly property bool open: page.asking === model.ItemUniqueName && asks
                spacing: 0
                // A network that refuses would stay in the list as known and fail again and again. Forget it and ask once more.
                onBusyChanged: {
                    if (page.trying !== model.ItemUniqueName) return
                    if (busy) page.begun = true
                    else if (page.begun) settle.restart()
                }
                onOnChanged: if (on && page.trying === model.ItemUniqueName) page.trying = ""
                Timer {
                    id: settle; interval: 700
                    onTriggered: {
                        if (one.on || one.busy || page.trying !== one.model.ItemUniqueName) return
                        page.trouble = qsTr("Could not connect to %1. Check the password and try again.").arg(page.trying)
                        page.asking = page.trying; page.trying = ""
                        if (one.model.Uuid) handler.removeConnection(one.model.ConnectionPath)
                    }
                }
                function join() {
                    page.trouble = ""
                    if (on || busy) { page.trying = ""; handler.deactivateConnection(model.ConnectionPath, model.DevicePath) }
                    else if (model.Uuid) handler.activateConnection(model.ConnectionPath, model.DevicePath, model.SpecificPath)
                    else if (asks && !open) { page.asking = model.ItemUniqueName; secret.forceActiveFocus() }
                    else if (asks) { if (secret.text.length > 4) { page.trying = model.ItemUniqueName; page.begun = false
                        handler.addAndActivateConnection(model.DevicePath, model.SpecificPath, secret.text); page.asking = ""; secret.text = "" } }
                    else handler.addAndActivateConnection(model.DevicePath, model.SpecificPath)
                }
                Entry {
                    icon: one.model.ConnectionIcon; symbol: true; iconSize: 20
                    title: one.model.ItemUniqueName; strong: one.on
                    text: one.on ? qsTr("Connected") : one.busy ? qsTr("Connecting…") : one.model.Uuid ? qsTr("Known network") : ""
                    Kirigami.Icon { visible: one.wireless && one.model.SecurityType !== PlasmaNM.Enums.NoneSecurity; source: "object-locked-symbolic"; isMask: true; color: page.dim; implicitWidth: 14; implicitHeight: 14; roundToIconSize: false }
                    Push { visible: !one.open; text: one.on || one.busy ? qsTr("Disconnect") : qsTr("Connect"); onClicked: one.join() }
                    Push { visible: one.model.Uuid !== "" && !one.on && !one.busy; text: qsTr("Forget"); onClicked: handler.removeConnection(one.model.ConnectionPath) }
                }
                RowLayout {
                    visible: one.open; spacing: 8
                    Layout.leftMargin: 46; Layout.rightMargin: 14; Layout.bottomMargin: 12
                    Field { id: secret; secret: true; hint: qsTr("Password"); Layout.fillWidth: true; onAccepted: one.join(); Keys.onEscapePressed: page.asking = "" }
                    Push { text: qsTr("Cancel"); onClicked: page.asking = "" }
                    Push { main: true; text: qsTr("Connect"); enabled: secret.text.length > 4; onClicked: one.join() }
                }
            }
        }
    }
    Group { text: qsTr("This connection"); visible: (page.net.address ?? "") !== "" }
    Card {
        visible: (page.net.address ?? "") !== ""
        Entry { title: qsTr("Address"); value: page.net.address ?? "" }
        Entry { title: qsTr("Router"); value: page.net.router ?? "" }
        Entry { title: "DNS"; value: page.net.dns ?? "" }
    }
    Card {
        Entry { go: true; title: qsTr("VPN, hotspot and other networks"); onClicked: page.center.kcm("kcm_networkmanagement") }
        Entry { go: true; title: qsTr("Firewall"); onClicked: page.center.kcm("kcm_firewall") }
    }
}
