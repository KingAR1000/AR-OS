// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

T.TextField {
    id: field
    property bool secret: false
    property string hint: ""
    implicitWidth: 200; implicitHeight: 28
    leftPadding: 9; rightPadding: secret ? 30 : 9
    verticalAlignment: TextInput.AlignVCenter
    echoMode: secret && !eye.checked ? TextInput.Password : TextInput.Normal
    inputMethodHints: secret ? Qt.ImhSensitiveData | Qt.ImhNoPredictiveText : Qt.ImhNone
    color: Kirigami.Theme.textColor; selectionColor: Kirigami.Theme.highlightColor; selectedTextColor: "white"
    font: Kirigami.Theme.defaultFont
    selectByMouse: true
    Accessible.name: hint
    background: Rectangle {
        radius: 7; color: Kirigami.Theme.backgroundColor.hslLightness < 0.5 ? Qt.rgba(1, 1, 1, 0.07) : "white"
        border { width: field.activeFocus ? 2 : 1; color: field.activeFocus ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, 0.16) }
    }
    Text { x: 9; anchors.verticalCenter: parent.verticalCenter; visible: field.text === "" && field.preeditText === ""; text: field.hint; color: Qt.alpha(Kirigami.Theme.textColor, 0.45); font: field.font }
    T.AbstractButton {
        id: eye
        visible: field.secret; checkable: true; width: 26; height: parent.height; anchors.right: parent.right
        Accessible.name: qsTr("Show the password")
        contentItem: Item { Kirigami.Icon { anchors.centerIn: parent; width: 16; height: 16; source: eye.checked ? "password-show-off-symbolic" : "password-show-on-symbolic"; isMask: true; color: Qt.alpha(Kirigami.Theme.textColor, 0.6) } }
    }
}
