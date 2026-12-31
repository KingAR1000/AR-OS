// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: root
    required property var sheet
    readonly property var view: sheet.view
    readonly property color dim: Qt.alpha(Kirigami.Theme.textColor, 0.72)

    visible: true
    readonly property int need: Math.ceil(content.implicitHeight) + 48
    width: 480; height: need
    minimumWidth: 480; maximumWidth: 480; minimumHeight: need; maximumHeight: need
    // On Wayland the window manager can answer with the size from before the text changed. Ask again until it fits.
    onNeedChanged: fit.restart()
    onHeightChanged: if (height !== need) fit.restart()
    Timer { id: fit; interval: 60; onTriggered: { root.height = root.need; if (root.contentItem.height < root.need - 1 && tries++ < 20) restart() } property int tries: 0 }
    color: Kirigami.Theme.backgroundColor
    // Closing during an installation would leave the person guessing, so it waits.
    onClosing: close => { close.accepted = !(view.busy && view.percent >= 0) }
    Shortcut { sequence: "Escape"; onActivated: root.close() }

    ColumnLayout {
        id: content
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 24 }
        spacing: 14
        RowLayout {
            spacing: 18
            Kirigami.Icon { source: root.view.icon; implicitWidth: 72; implicitHeight: 72; roundToIconSize: false; Layout.alignment: Qt.AlignTop }
            ColumnLayout {
                spacing: 3
                QQC.Label { text: root.view.heading; textFormat: Text.PlainText; font.pixelSize: 19; font.weight: Font.Bold; elide: Text.ElideMiddle; Layout.fillWidth: true }
                QQC.Label { visible: text !== ""; text: root.view.facts; textFormat: Text.PlainText; color: root.dim; font.pixelSize: 12; elide: Text.ElideRight; Layout.fillWidth: true }
                RowLayout {
                    visible: root.view.text !== ""
                    Layout.topMargin: 4
                    spacing: 8
                    Kirigami.Icon {
                        visible: root.view.good || root.view.bad
                        source: root.view.good ? "checkmark" : "dialog-warning"; color: root.view.good ? Kirigami.Theme.positiveTextColor : "transparent"
                        implicitWidth: 20; implicitHeight: 20; Layout.alignment: Qt.AlignTop
                    }
                    QQC.Label { text: root.view.text; textFormat: Text.PlainText; wrapMode: Text.Wrap; Layout.fillWidth: true }
                }
                QQC.Label { visible: text !== ""; text: root.view.note; textFormat: Text.PlainText; color: root.dim; font.pixelSize: 12; wrapMode: Text.Wrap; Layout.fillWidth: true; Layout.topMargin: 6 }
            }
        }
        QQC.ProgressBar {
            visible: root.view.busy
            Layout.fillWidth: true
            indeterminate: root.view.percent < 0
            to: 100; value: Math.max(0, root.view.percent)
        }
        RowLayout {
            visible: root.view.primary !== "" || root.view.secondary !== ""
            Layout.topMargin: 4
            spacing: 8
            Item { Layout.fillWidth: true }
            QQC.Button { visible: text !== ""; text: root.view.secondary; onClicked: root.sheet.quit() }
            MainButton { visible: text !== ""; text: root.view.primary; focus: true; onClicked: root.sheet.press(root.view.act) }
        }
    }
}
