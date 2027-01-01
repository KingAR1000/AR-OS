// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: page
    property var center
    property var app
    property string title: ""
    property string lead: ""
    property var topics: []          // what this page shows, read again when it opens
    readonly property color dim: Qt.alpha(Kirigami.Theme.textColor, 0.66)
    spacing: 10
    Component.onCompleted: topics.forEach(t => center.load(t))
    Text {
        visible: page.title !== ""; text: page.title; textFormat: Text.PlainText; Layout.fillWidth: true; wrapMode: Text.Wrap
        color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 24; weight: Font.Bold; letterSpacing: -0.3 }
        Layout.bottomMargin: page.lead === "" ? 4 : 0
    }
    Text {
        visible: page.lead !== ""; text: page.lead; textFormat: Text.PlainText; Layout.fillWidth: true; wrapMode: Text.Wrap; lineHeight: 1.2
        color: page.dim; font: Kirigami.Theme.defaultFont
        Layout.bottomMargin: 6
    }
}
