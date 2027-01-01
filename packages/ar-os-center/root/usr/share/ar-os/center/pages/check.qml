// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "../kit"

Page {
    id: page
    title: qsTr("Check my computer")
    lead: qsTr("AR OS looks at every part of this computer and tells you what to do when something is missing.")
    topics: ["check"]
    readonly property var s: center.data.check
    readonly property bool done: s.rows !== undefined
    property bool copied: false
    Connections { target: page.center; function onReportReady(text) { report.text = text; sheet.visible = true } }
    Card {
        Entry {
            strong: true; icon: "ar-page-check"; iconSize: 44; implicitHeight: 76
            title: !page.done ? qsTr("Checking…") : page.s.bad > 0 ? qsTr("Something needs your attention") : page.s.warn > 0 ? qsTr("Everything important works") : qsTr("Everything works")
            text: page.done && page.s.bad + page.s.warn > 0 ? qsTr("Look at the marked rows below.") : ""
            QQC.BusyIndicator { visible: !page.done; running: visible; implicitWidth: 28; implicitHeight: 28 }
            Push { visible: page.done; text: qsTr("Check again"); onClicked: page.center.load("check") }
        }
    }
    Card {
        visible: page.done
        Repeater {
            model: page.s.rows ?? []
            Entry {
                id: one
                required property var modelData
                icon: modelData.icon; title: modelData.title; text: modelData.text
                Push {
                    visible: one.modelData.fix !== ""; text: one.modelData.fixName; main: one.modelData.state === "bad"
                    onClicked: page.app.pages.some(p => p.id === one.modelData.fix) ? page.app.page = one.modelData.fix : page.center.open(one.modelData.fix)
                }
                Dot { how: one.modelData.state }
            }
        }
    }
    Group { text: qsTr("Still a problem?"); visible: page.done }
    Card {
        visible: page.done
        Entry { title: qsTr("Report it"); text: qsTr("Makes a text with the facts that help to solve it. Your name, files and addresses are taken out, and nothing is sent: you read it first."); Push { text: qsTr("Make a report…"); onClicked: page.center.makeReport() } }
    }
    Card {
        id: sheet
        visible: false
        ColumnLayout {
            Layout.margins: 12; spacing: 10
            QQC.ScrollView { Layout.fillWidth: true; implicitHeight: 220; QQC.TextArea { id: report; readOnly: true; wrapMode: TextEdit.Wrap; font { family: "JetBrains Mono"; pointSize: 9 } Accessible.name: qsTr("Report") } }
            RowLayout {
                spacing: 8
                Hint { text: page.copied ? qsTr("Copied. Paste it in the web page with Ctrl + V.") : qsTr("You need a free GitHub account to send it.") }
                Push { text: qsTr("Copy"); onClicked: { page.center.copy(report.text); page.copied = true } }
                Push { main: true; text: qsTr("Copy and open GitHub"); onClicked: { page.center.copy(report.text); page.copied = true; page.center.open("issue") } }
            }
        }
    }
}
