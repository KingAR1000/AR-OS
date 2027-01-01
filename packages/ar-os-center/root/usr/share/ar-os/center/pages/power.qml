// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

import org.kde.plasma.private.battery as Battery
import org.kde.plasma.private.batterymonitor as Monitor

Page {
    id: page
    title: s.laptop ? qsTr("Battery and energy") : qsTr("Energy")
    topics: ["power"]
    readonly property var s: center.data.power
    Battery.BatteryControlModel { id: battery }
    Monitor.PowerProfilesControl { id: profile; isSilent: true }
    readonly property var never: [[0, qsTr("Never")]].concat([1, 2, 5, 10, 15, 20, 30, 45, 60, 120].map(n => [n, n === 1 ? qsTr("After 1 minute") : n < 60 ? qsTr("After %1 minutes").arg(n) : n === 60 ? qsTr("After 1 hour") : qsTr("After 2 hours")]))
    function timed(n) { return never.some(c => c[0] === n) ? never : never.concat([[n, qsTr("After %1 minutes").arg(n)]]) }
    Card {
        visible: battery.hasInternalBatteries
        Entry {
            strong: true; icon: "preferences-system-power-management"; title: battery.percent + " %"
            text: battery.pluggedIn ? (battery.percent >= 99 ? qsTr("Full") : qsTr("Charging")) : battery.smoothedRemainingMsec > 0 ? qsTr("About %1 h %2 min left").arg(Math.floor(battery.smoothedRemainingMsec / 3600000)).arg(Math.floor(battery.smoothedRemainingMsec / 60000) % 60) : qsTr("On battery")
            Rectangle { implicitWidth: 150; implicitHeight: 8; radius: 4; color: Qt.alpha(Kirigami.Theme.textColor, 0.12); Rectangle { height: 8; radius: 4; width: Math.max(8, parent.width * battery.percent / 100); color: battery.percent <= 15 && !battery.pluggedIn ? "#E5484D" : "#2FB350" } }
        }
    }
    Card {
        visible: profile.isPowerProfileDaemonInstalled && profile.profiles.length > 0
        Entry {
            title: qsTr("Energy use"); text: profile.activeProfile === "performance" ? qsTr("Fast, and uses more power") : profile.activeProfile === "power-saver" ? qsTr("Slower, and lasts longer") : qsTr("A good mix for every day")
            Segments { choices: [["power-saver", qsTr("Save")], ["balanced", qsTr("Balanced")], ["performance", qsTr("Fast")]].filter(c => profile.profiles.includes(c[0])); value: profile.activeProfile; onChosen: to => profile.setProfile(to) }
        }
    }
    Repeater {
        model: page.s.laptop ? [["Battery", qsTr("On battery")], ["AC", qsTr("Plugged in")]] : page.s.plug ? [["AC", ""]] : []
        ColumnLayout {
            id: one
            required property var modelData
            readonly property var v: (page.s.plug ?? {})[modelData[0]] ?? {}
            spacing: 10
            Group { visible: text !== ""; text: one.modelData[1] }
            Card {
                Entry { title: qsTr("Turn the screen off"); Pick { choices: page.timed(one.v.screen); value: one.v.screen; onChosen: to => page.center.act("power.set", [one.modelData[0], "screen", to]) } }
                Entry { title: qsTr("Go to sleep"); Pick { choices: page.timed(one.v.sleep); value: one.v.sleep; onChosen: to => page.center.act("power.set", [one.modelData[0], "sleep", to]) } }
                Entry { visible: page.s.laptop ?? false; title: qsTr("When I close the lid"); Pick { choices: [[1, qsTr("Sleep")], [32, qsTr("Lock the screen")], [64, qsTr("Turn the screen off")], [0, qsTr("Do nothing")]]; value: one.v.lid; onChosen: to => page.center.act("power.set", [one.modelData[0], "lid", to]) } }
            }
        }
    }
    Card { Entry { title: qsTr("When I press the power button"); Pick { choices: [[16, qsTr("Ask me")], [1, qsTr("Sleep")], [8, qsTr("Shut down")], [0, qsTr("Do nothing")]]; value: page.s.button; onChosen: to => page.center.act("power.set", ["all", "button", to]) } } }
    Card { Entry { go: true; title: qsTr("More energy settings"); onClicked: page.center.kcm("kcm_powerdevilprofilesconfig") } }
}
