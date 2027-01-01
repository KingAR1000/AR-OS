// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    color: look.kind === "image" && !plain ? "#161719" : Kirigami.Theme.backgroundColor
    readonly property bool plain: pic.item && pic.item.small
    readonly property color dim: Qt.alpha(Kirigami.Theme.textColor, 0.62)
    readonly property string openWord: ({ nl: "Openen", de: "Öffnen", es: "Abrir", fr: "Ouvrir" })[look.language] ?? "Open"

    Loader { id: pic; anchors.fill: parent; active: look.kind === "image"; sourceComponent: look.moving ? moving : still }
    Component {
        id: still
        Image {
            readonly property bool small: implicitWidth > 0 && implicitWidth < width && implicitHeight < height
            source: look.url; asynchronous: true; autoTransform: true; mipmap: true; cache: false
            fillMode: small ? Image.Pad : Image.PreserveAspectFit
            sourceSize: Qt.size(2 * root.width, 2 * root.height)
            opacity: status === Image.Ready ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 90 } }
        }
    }
    Component { id: moving; AnimatedImage { readonly property bool small: false; source: look.url; fillMode: Image.PreserveAspectFit } }

    Loader {
        anchors.fill: parent; active: look.kind === "pdf"
        sourceComponent: ListView {
            id: pages
            model: look.pages; spacing: 12; topMargin: 12; bottomMargin: 12; clip: true; cacheBuffer: height; boundsBehavior: Flickable.StopAtBounds
            QQC.ScrollBar.vertical: QQC.ScrollBar {}
            delegate: Rectangle {
                required property int index
                x: 12; width: pages.width - 24; height: Math.round(width * look.ratio); color: "white"
                border { width: 1; color: Qt.rgba(0, 0, 0, 0.12) }
                Image { anchors.fill: parent; anchors.margins: 1; fillMode: Image.PreserveAspectFit; asynchronous: true; source: "image://pdf/" + (parent.index + 1) + "/" + look.hex; sourceSize.width: Math.round(parent.width * Screen.devicePixelRatio) }
            }
        }
    }
    Loader {
        anchors.fill: parent; active: look.kind === "text"
        sourceComponent: QQC.ScrollView {
            QQC.ScrollBar.horizontal.policy: QQC.ScrollBar.AlwaysOff
            TextEdit {
                width: root.width; padding: 18; readOnly: true; selectByMouse: true; wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText
                text: look.text; color: Kirigami.Theme.textColor; selectionColor: Kirigami.Theme.highlightColor; font { family: "JetBrains Mono"; pointSize: 10 }
            }
        }
    }
    Loader { anchors.fill: parent; active: look.kind === "video" || look.kind === "audio"; source: "Media.qml" }
    Loader {
        anchors.centerIn: parent; active: look.kind === "other"
        sourceComponent: Row {
            spacing: 26
            Kirigami.Icon { source: look.icon; width: 128; height: 128; roundToIconSize: false }
            Column {
                anchors.verticalCenter: parent.verticalCenter; spacing: 6; width: root.width - 220
                Text { width: parent.width; text: look.name; textFormat: Text.PlainText; wrapMode: Text.WrapAnywhere; maximumLineCount: 3; elide: Text.ElideRight; color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 19; weight: Font.DemiBold } }
                Text { width: parent.width; text: look.facts.split(" · ").join("\n"); textFormat: Text.PlainText; wrapMode: Text.Wrap; lineHeight: 1.25; color: root.dim; font: Kirigami.Theme.defaultFont }
                Item { width: 1; height: 4 }
                QQC.Button { text: root.openWord; onClicked: look.open() }
            }
        }
    }
}
