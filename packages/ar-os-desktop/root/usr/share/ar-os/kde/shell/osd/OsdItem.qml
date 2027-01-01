// SPDX-License-Identifier: GPL-3.0-or-later
// The pop-up for volume, brightness and the like: a small picture and a slim bar.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

RowLayout {
    id: root
    // Plasma fills these in.
    property int timeout: 1400
    property var osdValue
    property int osdMaxValue: 100
    property string osdAdditionalText: ""
    property string icon
    property bool showingProgress: false

    readonly property real part: Math.max(0, Math.min(1, Number(osdValue) / Math.max(1, osdMaxValue)))
    readonly property string words: (showingProgress ? osdAdditionalText : osdValue) ?? ""

    spacing: 12
    Layout.minimumWidth: showingProgress ? 244 : Math.min(420, implicitWidth + 12)
    Layout.maximumWidth: Layout.minimumWidth; Layout.preferredWidth: Layout.minimumWidth
    Layout.minimumHeight: 34; Layout.maximumHeight: 34; Layout.preferredHeight: 34
    width: Layout.minimumWidth; height: 34

    Kirigami.Icon {
        readonly property string plain: root.icon.endsWith("-symbolic") ? root.icon : root.icon + "-symbolic"
        source: plain; fallback: root.icon
        visible: root.icon !== ""
        implicitWidth: 22; implicitHeight: 22
        Layout.leftMargin: 6
    }
    Rectangle {
        visible: root.showingProgress
        Layout.fillWidth: true; Layout.rightMargin: 8
        implicitHeight: 6; radius: 3
        color: Qt.alpha(Kirigami.Theme.textColor, .18)
        Rectangle {
            width: root.part > 0 ? Math.max(6, parent.width * root.part) : 0; height: 6; radius: 3
            color: Number(root.osdValue) > 100 ? Kirigami.Theme.neutralTextColor : Kirigami.Theme.textColor
            Behavior on width { NumberAnimation { duration: 90; easing.type: Easing.OutCubic } }
        }
    }
    Text {
        visible: !root.showingProgress
        Layout.fillWidth: true; Layout.rightMargin: 8; Layout.maximumWidth: 360
        text: root.words
        textFormat: Text.PlainText; elide: Text.ElideRight
        color: Kirigami.Theme.textColor; font { family: "Inter"; pixelSize: 14; weight: Font.Medium }
    }
}
