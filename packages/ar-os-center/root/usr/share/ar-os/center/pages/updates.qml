// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Updates")
    topics: ["news", "updates"]
    readonly property var s: center.data.updates
    readonly property bool working: center.busy === "update"
    property real percent: -1
    property string doing: ""
    function day(t) { const d = new Date(t), now = new Date(), days = Math.round((new Date(now.toDateString()) - new Date(d.toDateString())) / 864e5); return (days === 0 ? qsTr("today") : days === 1 ? qsTr("yesterday") : d.toLocaleDateString(Qt.locale(), "d MMMM yyyy")) + ", " + d.toLocaleTimeString(Qt.locale(), "HH:mm") }
    function what(h) { const more = h.count - h.names.length; return h.names.length === 0 ? (h.count === 1 ? qsTr("1 part") : qsTr("%1 parts").arg(h.count)) : h.names.join(", ") + (more > 0 ? " " + qsTr("and %1 more").arg(more) : "") }
    Connections {
        target: page.center
        function onProgress(p, text) { page.percent = p; page.doing = text }
        function onFinished() { page.center.load("updates") }
    }
    Card {
        Entry {
            icon: "ar-os-logo"; iconSize: 48; strong: true; implicitHeight: 84
            title: page.working ? qsTr("Updating…") : page.s.restart ? qsTr("Restart to finish updating") : page.s.waiting === undefined ? qsTr("Looking…") : page.s.waiting > 0 ? (page.s.waiting === 1 ? qsTr("1 update is waiting") : qsTr("%1 updates are waiting").arg(page.s.waiting)) : qsTr("AR OS is up to date")
            text: page.working ? page.doing : (page.s.waiting > 0 && page.s.waitingNames.length ? page.s.waitingNames.join(", ") + "\n" : "") + (page.s.checked ? qsTr("Last checked: %1").arg(page.day(page.s.checked)) : "")
            Push { visible: !page.working; main: !page.s.restart; text: qsTr("Update now"); enabled: page.center.busy === ""; onClicked: page.center.updateNow() }
            Push { visible: (page.s.restart ?? false) && !page.working; main: true; text: qsTr("Restart…"); onClicked: page.center.restart() }
        }
        Item {
            visible: page.working; Layout.fillWidth: true; Layout.leftMargin: 14; Layout.rightMargin: 14; Layout.bottomMargin: 14; implicitHeight: 6
            Rectangle { anchors.fill: parent; radius: 3; color: Qt.alpha(Kirigami.Theme.textColor, 0.12) }
            Rectangle { height: 6; radius: 3; color: Kirigami.Theme.highlightColor; width: Math.max(6, parent.width * Math.max(0, page.percent) / 100); Behavior on width { NumberAnimation { duration: 250 } } }
        }
    }
    Hint { text: qsTr("Updates also install by themselves in the background. You never have to do this by hand.") }
    Repeater {
        model: page.center.data.news.all ?? []
        ColumnLayout {
            id: news
            required property var modelData
            required property int index
            property bool open: index === 0
            spacing: 10
            Group { text: news.index === 0 ? qsTr("What's new in %1").arg("AR OS " + news.modelData.version) : "AR OS " + news.modelData.version }
            Card {
                ColumnLayout {
                    spacing: 8; Layout.margins: 14; Layout.fillWidth: true
                    Repeater {
                        model: news.modelData.points
                        RowLayout {
                            required property string modelData
                            spacing: 9
                            Rectangle { implicitWidth: 6; implicitHeight: 6; radius: 3; color: Kirigami.Theme.highlightColor; Layout.alignment: Qt.AlignTop; Layout.topMargin: 6 }
                            Text { text: parent.modelData; textFormat: Text.PlainText; wrapMode: Text.Wrap; Layout.fillWidth: true; color: Kirigami.Theme.textColor; font: Kirigami.Theme.defaultFont }
                        }
                    }
                }
            }
        }
    }
    Group { text: qsTr("Installed lately"); visible: (page.s.history ?? []).length > 0 }
    Card {
        visible: (page.s.history ?? []).length > 0
        Repeater { model: page.s.history ?? []; Entry { required property var modelData; title: page.day(modelData.when); value: page.what(modelData) } }
    }
    Card { Entry { go: true; title: qsTr("See every update in Software"); onClicked: page.center.open("updates") } }
}
