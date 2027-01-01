// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

import org.kde.bluezqt as BluezQt

Page {
    id: page
    title: "Bluetooth"
    readonly property var man: BluezQt.Manager
    readonly property bool has: man.adapters.length > 0 || man.bluetoothBlocked
    Card {
        Entry {
            title: "Bluetooth"; icon: "preferences-system-bluetooth"; strong: true
            text: page.has ? (page.man.bluetoothOperational && page.man.usableAdapter ? qsTr("Others see this computer as “%1”").arg(page.man.usableAdapter.name) : "") : qsTr("This computer has no Bluetooth that AR OS can see")
            Toggle { visible: page.has; on: page.man.bluetoothOperational; onAsked: to => { page.man.bluetoothBlocked = !to; page.man.adapters.forEach(a => { a.powered = to }) } }
        }
    }
    Group { text: qsTr("My devices"); visible: page.man.bluetoothOperational }
    Card {
        visible: page.man.bluetoothOperational
        Repeater {
            model: page.man.devices.filter(d => d.paired)
            Entry {
                id: dev
                required property var modelData
                property bool busy: false
                icon: modelData.icon; iconSize: 22; title: modelData.name
                text: busy ? qsTr("Connecting…") : modelData.connected ? (modelData.battery ? qsTr("Connected, battery %1 %").arg(modelData.battery.percentage) : qsTr("Connected")) : qsTr("Not connected")
                Push {
                    text: dev.modelData.connected ? qsTr("Disconnect") : qsTr("Connect"); enabled: !dev.busy
                    onClicked: { dev.busy = true; const call = dev.modelData.connected ? dev.modelData.disconnectFromDevice() : dev.modelData.connectToDevice(); call.finished.connect(() => { dev.busy = false }) }
                }
                Push { visible: !dev.modelData.connected; text: qsTr("Forget"); onClicked: dev.modelData.adapter.removeDevice(dev.modelData) }
            }
        }
        Entry { go: true; icon: "list-add-symbolic"; symbol: true; iconSize: 18; title: qsTr("Add a device…"); text: qsTr("Headphones, a mouse, a controller, a phone"); onClicked: page.center.open("pair") }
    }
}
