// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    readonly property var sys: center.system
    title: qsTr("Performance")
    lead: qsTr("AR OS measured this computer (%1, %2 of memory) and picked a profile for it. You can choose another one.").arg(sys.cpu).arg(sys.ram)
    readonly property var names: ({ eco: qsTr("Lightweight"), balanced: qsTr("Balanced"), max: qsTr("Full effects") })
    Card {
        Repeater {
            model: [["auto", qsTr("Automatic"), qsTr("Recommended. Now using: %1").arg(page.names[page.sys.tier])], ["eco", page.names.eco, qsTr("For older computers: no blur, shorter animations, smallest memory use")],
                    ["balanced", page.names.balanced, qsTr("All the polish, tuned for everyday computers")], ["max", page.names.max, qsTr("For powerful computers with plenty of memory")]]
            Entry {
                required property var modelData
                readonly property bool here: page.sys.chosen === modelData[0]
                title: modelData[1]; text: modelData[2]; strong: here; go: !here && page.center.busy === ""
                onClicked: page.center.setTier(modelData[0])
                Kirigami.Icon { visible: parent.parent.parent.here; source: "checkmark-symbolic"; isMask: true; color: Kirigami.Theme.highlightColor; implicitWidth: 18; implicitHeight: 18 }
            }
        }
    }
    Hint { text: qsTr("Effects change the next time you log in.") }
    Group { text: qsTr("Games") }
    Card {
        Entry {
            readonly property var game: page.center.features.find(f => f.id === "gaming")
            icon: "preferences-desktop-gaming"; title: qsTr("Game mode")
            text: game?.installed ? qsTr("On by itself while you play: full speed, no notifications, no sleeping screen") : qsTr("Comes with the extra “Gaming”: full speed while you play, Lutris and Proton")
            Push { visible: !(parent.parent.parent.game?.installed ?? true); text: qsTr("Get"); onClicked: page.app.page = "extras" }
        }
    }
    Card {
        Entry { go: true; icon: "utilities-system-monitor"; title: qsTr("What is using my computer?"); text: qsTr("Open apps, memory and disk activity"); onClicked: page.center.open("monitor") }
        Entry { go: true; icon: "ar-page-look"; title: qsTr("Effects one by one"); onClicked: page.app.page = "look" }
    }
}
