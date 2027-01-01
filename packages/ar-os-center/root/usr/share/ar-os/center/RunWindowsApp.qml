// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: root
    required property var bridge
    property string fileName
    property bool haveWine
    property bool haveProton
    property bool valid
    property bool fromDownloads
    readonly property bool ready: valid && (haveWine || haveProton)
    readonly property color dim: Qt.alpha(Kirigami.Theme.textColor, 0.72)

    title: qsTr("Open Windows app")
    visible: true
    width: 480; height: content.implicitHeight + 48
    minimumWidth: width; maximumWidth: width; minimumHeight: content.implicitHeight + 48; maximumHeight: minimumHeight
    color: Kirigami.Theme.backgroundColor
    Shortcut { sequence: "Escape"; onActivated: root.close() }

    ColumnLayout {
        id: content
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 24 }
        spacing: 14
        RowLayout {
            spacing: 16
            Kirigami.Icon { source: "ar-windows-apps"; implicitWidth: 64; implicitHeight: 64 }
            ColumnLayout {
                spacing: 3
                QQC.Label { text: root.fileName; font.pixelSize: 18; font.weight: Font.Bold; elide: Text.ElideMiddle; Layout.fillWidth: true }
                QQC.Label {
                    Layout.fillWidth: true; wrapMode: Text.Wrap; color: root.dim
                    text: !root.valid ? qsTr("This file is damaged or is not a Windows program, so it cannot be opened.")
                        : !root.ready ? qsTr("This is a Windows program. AR OS can run it once Windows app support is installed.")
                        : root.fromDownloads ? qsTr("Downloaded from the internet. A Windows program can read your personal files, so open it only if you trust where it came from.")
                        : qsTr("A Windows program can read your personal files, so open it only if you trust where it came from.")
                }
            }
        }
        ColumnLayout {
            visible: root.ready
            spacing: 6
            QQC.RadioButton { id: wine; text: qsTr("As an app"); visible: root.haveWine; checked: root.haveWine }
            QQC.Label { visible: root.haveWine; text: qsTr("Best for installers, office and everyday tools. Uses Wine."); color: root.dim; Layout.leftMargin: 28; Layout.fillWidth: true; wrapMode: Text.Wrap }
            QQC.RadioButton { id: game; text: qsTr("As a game"); visible: root.haveProton; checked: !root.haveWine; Layout.topMargin: 6 }
            QQC.Label { visible: root.haveProton; text: qsTr("Best for 3D games. Uses Proton. The first start takes a minute."); color: root.dim; Layout.leftMargin: 28; Layout.fillWidth: true; wrapMode: Text.Wrap }
            QQC.CheckBox { id: keep; text: qsTr("Don't ask again for this file"); checked: true; Layout.topMargin: 8 }
        }
        RowLayout {
            Layout.topMargin: 6
            spacing: 8
            Item { Layout.fillWidth: true }
            QQC.Button { text: root.valid ? qsTr("Cancel") : qsTr("Close"); onClicked: root.close() }
            QQC.Button { visible: root.valid && !root.ready; text: qsTr("Install support…"); highlighted: true; onClicked: root.bridge.extras() }
            QQC.Button { visible: root.ready; text: qsTr("Open"); highlighted: true; focus: true; onClicked: root.bridge.run(game.checked ? "proton" : "wine", keep.checked); Keys.onReturnPressed: clicked() }
        }
    }
}
