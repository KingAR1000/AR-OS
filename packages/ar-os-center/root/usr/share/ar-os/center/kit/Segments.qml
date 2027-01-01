// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

// A few choices next to each other. choices: [[value, text], ...]
Rectangle {
    id: seg
    property var choices: []
    property var value
    property var shown: value
    signal chosen(var to)
    onValueChanged: shown = value
    implicitWidth: row.implicitWidth + 4; implicitHeight: 28; radius: 8
    color: Qt.alpha(Kirigami.Theme.textColor, 0.08)
    opacity: enabled ? 1 : 0.45
    Row {
        id: row
        x: 2; y: 2
        Repeater {
            model: seg.choices
            T.AbstractButton {
                id: one
                required property var modelData
                readonly property bool here: seg.shown === modelData[0]
                text: modelData[1]
                implicitWidth: Math.max(44, label.implicitWidth + 22); implicitHeight: 24
                Accessible.role: Accessible.RadioButton
                Accessible.checked: here
                onClicked: { seg.shown = modelData[0]; seg.chosen(modelData[0]) }
                background: Rectangle { radius: 6; color: one.here ? (seg.enabled ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, 0.14)) : one.hovered ? Qt.alpha(Kirigami.Theme.textColor, 0.06) : "transparent"; border { width: one.visualFocus ? 2 : 0; color: Kirigami.Theme.focusColor } }
                hoverEnabled: true
                contentItem: Text { id: label; text: one.text; textFormat: Text.PlainText; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; color: one.here && seg.enabled ? "white" : Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize; weight: one.here ? Font.Medium : Font.Normal } }
            }
        }
    }
}
