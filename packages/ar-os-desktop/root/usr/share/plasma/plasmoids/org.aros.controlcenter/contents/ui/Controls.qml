// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.bluezqt as BluezQt
import org.kde.kirigami as Kirigami
import org.kde.notificationmanager as Notify
import org.kde.plasma.networkmanagement as PlasmaNM
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.private.brightnesscontrolplugin as Light
import org.kde.plasma.private.mpris as Mpris
import org.kde.plasma.private.volume as Volume
import "file:///usr/share/ar-os/kde/bits"
import "file:///usr/share/ar-os/words.js" as Words

Item {
    id: root
    signal leave
    implicitHeight: all.implicitHeight
    readonly property color ink: Kirigami.Theme.textColor
    readonly property color card: Qt.alpha(ink, 0.07)
    readonly property color dim: Qt.alpha(ink, 0.68)
    readonly property bool dark: Kirigami.ColorUtils.brightnessForColor(Kirigami.Theme.backgroundColor) === Kirigami.ColorUtils.Dark
    function settings(what) { shell.connectSource("setsid -f ar-center --page " + what + " >/dev/null 2>&1"); leave() }

    // --- what the switches act on ---
    PlasmaNM.EnabledConnections { id: radios }
    PlasmaNM.AvailableDevices { id: devices }
    PlasmaNM.NetworkStatus { id: network }
    PlasmaNM.Handler { id: net }
    PlasmaNM.NetworkModel { id: connections }
    Light.ScreenBrightnessControl { id: screen; isSilent: true }
    Light.NightLightControl { id: night }
    Notify.Settings { id: notify }
    Mpris.Mpris2Model { id: players }
    P5Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: source => disconnectSource(source)
    }
    readonly property bool plane: PlasmaNM.Configuration.airplaneModeEnabled
    readonly property bool wifi: radios.wirelessEnabled && !plane
    readonly property bool wired: devices.wiredDeviceAvailable
    property string wifiName: ""
    Instantiator {      // the name of the network in use
        model: PlasmaNM.AppletProxyModel { sourceModel: connections }
        delegate: QtObject {
            required property var model
            readonly property string label: model.ItemUniqueName ?? ""
            readonly property bool here: model.ConnectionState === PlasmaNM.Enums.Activated && model.Type === PlasmaNM.Enums.Wireless
            onHereChanged: root.wifiName = here ? label : root.wifiName === label ? "" : root.wifiName
            Component.onCompleted: if (here) root.wifiName = label
        }
    }
    readonly property bool blue: BluezQt.Manager.bluetoothOperational
    readonly property bool hasBlue: BluezQt.Manager.adapters.length > 0 || BluezQt.Manager.bluetoothBlocked
    readonly property bool quiet: !isNaN(notify.notificationsInhibitedUntil.getTime()) && notify.notificationsInhibitedUntil > new Date()
    readonly property var sink: Volume.PreferredDevice.sink
    readonly property var player: players.currentPlayer
    readonly property bool playing: player ? player.playbackStatus === Mpris.PlaybackStatus.Playing : false

    // --- pieces ---
    component Card: Rectangle { radius: 14; color: root.card; Layout.fillWidth: true }
    component Round: Rectangle {
        property string icon: ""
        property bool on: false
        implicitWidth: 34; implicitHeight: 34; radius: 17
        color: on ? Kirigami.Theme.highlightColor : Qt.alpha(root.ink, 0.12)
        Kirigami.Icon { anchors.centerIn: parent; width: 18; height: 18; source: parent.icon; isMask: true; color: parent.on ? "white" : root.ink }
    }
    component Words: Column {
        property string title: ""
        property string text: ""
        spacing: 0
        Text { width: parent.width; text: parent.title; textFormat: Text.PlainText; color: root.ink; elide: Text.ElideRight; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 13; weight: Font.DemiBold } }
        Text { width: parent.width; visible: text !== ""; text: parent.text; textFormat: Text.PlainText; color: root.dim; elide: Text.ElideRight; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 11 } }
    }
    component Switch: T.AbstractButton {
        id: sw
        property string symbol: ""
        property string state_: ""
        property bool on: false
        property string page: ""        // where a click on the words leads
        Layout.fillWidth: true
        implicitHeight: 42
        opacity: enabled ? 1 : 0.45
        Accessible.role: Accessible.CheckBox
        Accessible.checked: on
        Accessible.name: text
        contentItem: Item {
            Round { id: disc; icon: sw.symbol; on: sw.on; anchors.verticalCenter: parent.verticalCenter; border { width: sw.visualFocus ? 2 : 0; color: Kirigami.Theme.focusColor } scale: sw.down ? 0.93 : 1 }
            Words { anchors { left: disc.right; leftMargin: 9; right: parent.right; verticalCenter: parent.verticalCenter } title: sw.text; text: sw.state_ }
            MouseArea { visible: sw.page !== ""; anchors { left: disc.right; right: parent.right; top: parent.top; bottom: parent.bottom } onClicked: root.settings(sw.page) }
        }
    }
    component Slide: Card {
        id: slide
        property string title: ""
        property string icon: ""
        property real value: 0
        property bool muted: false
        signal moved(real to)
        signal pressedIcon
        implicitHeight: 66
        Text { x: 12; y: 8; text: slide.title; color: root.ink; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 13; weight: Font.DemiBold } }
        T.Slider {
            id: bar
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 10 }
            height: 24
            value: slide.value
            stepSize: 0.02
            onMoved: slide.moved(value)
            Accessible.name: slide.title
            WheelHandler { onWheel: event => slide.moved(Math.max(0, Math.min(1, bar.value + (event.angleDelta.y > 0 ? 0.05 : -0.05)))) }
            background: Rectangle {
                radius: 12; color: Qt.alpha(root.ink, 0.14)
                Rectangle {
                    width: Math.max(24, bar.handle.x + 24); height: 24; radius: 12; color: slide.muted ? Qt.alpha("white", 0.55) : "white"
                    border { width: 1; color: Qt.rgba(0, 0, 0, 0.10) }
                }
            }
            handle: Rectangle { x: bar.visualPosition * (bar.width - 24); width: 24; height: 24; radius: 12; color: "white"; border { width: bar.visualFocus ? 2 : 1; color: bar.visualFocus ? Kirigami.Theme.focusColor : Qt.rgba(0, 0, 0, 0.16) } }
            Kirigami.Icon { x: 5; anchors.verticalCenter: parent.verticalCenter; width: 15; height: 15; source: slide.icon; isMask: true; color: "#55565B"; TapHandler { onTapped: slide.pressedIcon() } }
        }
    }

    ColumnLayout {
        id: all
        anchors { left: parent.left; right: parent.right }
        spacing: 10
        RowLayout {
            spacing: 10
            Card {
                Layout.preferredWidth: 10
                implicitHeight: links.implicitHeight + 18
                ColumnLayout {
                    id: links
                    anchors { left: parent.left; right: parent.right; top: parent.top; margins: 9 }
                    spacing: 5
                    Switch {
                        text: Words.t("Wi-Fi"); symbol: "network-wireless-symbolic"; on: root.wifi; page: "wifi"
                        enabled: devices.wirelessDeviceAvailable && radios.wirelessHwEnabled && !root.plane
                        state_: !devices.wirelessDeviceAvailable ? (root.wired ? Words.t("Using a cable") : Words.t("Not available")) : !root.wifi ? Words.t("Off") : root.wifiName || Words.t("Not connected")
                        onClicked: net.enableWireless(!root.wifi)
                    }
                    Switch {
                        text: "Bluetooth"; symbol: "network-bluetooth-symbolic"; on: root.blue; enabled: root.hasBlue; page: "bluetooth"
                        state_: !root.hasBlue ? Words.t("Not available") : !root.blue ? Words.t("Off") : BluezQt.Manager.connectedDevices.length === 1 ? BluezQt.Manager.connectedDevices[0].name : BluezQt.Manager.connectedDevices.length > 1 ? Words.t("%1 devices", BluezQt.Manager.connectedDevices.length) : Words.t("On")
                        onClicked: {
                            const to = !root.blue
                            BluezQt.Manager.bluetoothBlocked = !to
                            BluezQt.Manager.adapters.forEach(a => { a.powered = to })
                        }
                    }
                    Switch {
                        text: Words.t("Airplane"); symbol: "network-flightmode-on-symbolic"; on: root.plane; state_: root.plane ? Words.t("On") : Words.t("Off")
                        enabled: devices.wirelessDeviceAvailable || devices.modemDeviceAvailable
                        onClicked: { const to = !root.plane; net.enableAirplaneMode(to); PlasmaNM.Configuration.airplaneModeEnabled = to }
                    }
                }
            }
            ColumnLayout {
                Layout.preferredWidth: 10
                Layout.fillWidth: true
                spacing: 10
                Card {
                    implicitHeight: 60; Layout.fillHeight: true
                    Switch {
                        anchors { left: parent.left; right: parent.right; margins: 9; verticalCenter: parent.verticalCenter }
                        text: Words.t("Do Not Disturb"); symbol: "notifications-disabled-symbolic"; on: root.quiet; state_: root.quiet ? Words.t("On") : Words.t("Off")
                        onClicked: {
                            const d = new Date()
                            d.setFullYear(d.getFullYear() + 1)          // until it is switched off
                            notify.notificationsInhibitedUntil = root.quiet ? new Date(NaN) : d
                            if (!root.quiet) notify.revokeApplicationInhibitions()
                            notify.save()
                        }
                    }
                }
                Card {
                    implicitHeight: 60; Layout.fillHeight: true
                    Switch {
                        anchors { left: parent.left; right: parent.right; margins: 9; verticalCenter: parent.verticalCenter }
                        text: Words.t("Dark Mode"); symbol: "redshift-status-on-symbolic"; on: root.dark; state_: root.dark ? Words.t("On") : Words.t("Off")
                        onClicked: { shell.connectSource("setsid -f ar-look " + (root.dark ? "light" : "dark") + " >/dev/null 2>&1"); root.leave() }
                    }
                }
            }
        }
        Card {
            implicitHeight: 60
            Switch {
                anchors { left: parent.left; right: parent.right; margins: 9; verticalCenter: parent.verticalCenter }
                text: Words.t("Night Light"); symbol: "weather-clear-night-symbolic"; on: night.enabled && night.running && !night.inhibited; page: "screens"
                enabled: night.available
                state_: !night.available ? Words.t("Not available") : !night.enabled ? Words.t("Warmer colours in the evening. Click to set up") : night.inhibited ? Words.t("Off") : night.daylight ? Words.t("On, starts in the evening") : Words.t("On")
                onClicked: night.enabled ? night.toggleInhibition() : root.settings("screens")
            }
        }
        Repeater {
            model: screen.isBrightnessAvailable ? screen.displays : null
            Slide {
                required property string displayName
                required property string label
                required property int brightness
                required property int maxBrightness
                required property int index
                title: index === 0 ? Words.t("Display") : label
                icon: "brightness-high-symbolic"
                value: maxBrightness > 0 ? brightness / maxBrightness : 0
                onMoved: to => screen.setBrightness(displayName, Math.max(maxBrightness * 0.02, Math.round(to * maxBrightness)))
            }
        }
        Slide {
            visible: root.sink !== null && root.sink !== undefined
            title: Words.t("Sound")
            icon: muted ? "audio-volume-muted-symbolic" : "audio-volume-high-symbolic"
            muted: root.sink ? root.sink.muted : false
            value: root.sink ? Math.min(1, root.sink.volume / Volume.PulseAudio.NormalVolume) : 0
            onMoved: to => { root.sink.volume = Math.round(to * Volume.PulseAudio.NormalVolume); root.sink.muted = to <= 0 }
            onPressedIcon: root.sink.muted = !root.sink.muted
        }
        Card {          // with more than one speaker: which one plays
            visible: speakers.count > 1
            implicitHeight: outs.implicitHeight + 16
            ColumnLayout {
                id: outs
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 8 }
                spacing: 1
                Head { small: true; text: Words.t("Play sound on") }
                Repeater {
                    id: speakers
                    model: Volume.PulseObjectFilterModel { filterOutInactiveDevices: true; sourceModel: Volume.SinkModel {} }
                    Line {
                        required property var model
                        readonly property var out: model.PulseObject
                        sign: /head|ear/i.test(out?.formFactor ?? "") ? "audio-headphones-symbolic" : "audio-speakers-symbolic"
                        text: out?.description ?? ""
                        on: out?.default ?? false
                        onClicked: out.default = true
                    }
                }
            }
        }
        Card {
            visible: root.player !== null && root.player !== undefined && (root.player.track ?? "") !== ""
            implicitHeight: 62
            Rectangle {
                id: cover
                x: 9; anchors.verticalCenter: parent.verticalCenter; width: 44; height: 44; radius: 8; color: Qt.alpha(root.ink, 0.10); clip: true
                Kirigami.Icon { anchors.centerIn: parent; width: 24; height: 24; source: "folder-music-symbolic"; visible: art.status !== Image.Ready; isMask: true; color: root.ink }
                Image { id: art; anchors.fill: parent; source: root.player?.artUrl ?? ""; sourceSize: Qt.size(88, 88); asynchronous: true; fillMode: Image.PreserveAspectCrop }
            }
            Words { anchors { left: cover.right; leftMargin: 10; right: keys.left; rightMargin: 6; verticalCenter: parent.verticalCenter } title: root.player?.track ?? ""; text: root.player?.artist || root.player?.identity || "" }
            Row {
                id: keys
                anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter }
                spacing: 2
                Repeater {
                    model: [["media-skip-backward-symbolic", "Previous"], ["", "PlayPause"], ["media-skip-forward-symbolic", "Next"]]
                    T.AbstractButton {
                        required property var modelData
                        width: 30; height: 30
                        Accessible.name: modelData[1]
                        onClicked: root.player[modelData[1]]()
                        contentItem: Kirigami.Icon { source: modelData[0] || (root.playing ? "media-playback-pause-symbolic" : "media-playback-start-symbolic"); isMask: true; color: root.ink; opacity: parent.down ? 0.5 : 1; scale: 0.72 }
                    }
                }
            }
        }
    }
}
