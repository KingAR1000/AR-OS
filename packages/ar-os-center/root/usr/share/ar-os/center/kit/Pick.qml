// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts

// A menu of choices. choices: [[value, text], ...]
QQC.ComboBox {
    id: box
    property var choices: []
    property var value
    signal chosen(var to)
    function find_() { currentIndex = choices.findIndex(c => c[0] === value) }
    model: choices.map(c => c[1])
    onValueChanged: find_()
    onChoicesChanged: Qt.callLater(find_)
    Component.onCompleted: find_()
    onActivated: i => chosen(choices[i][0])
    Layout.minimumWidth: 130
    Layout.maximumWidth: 300
    WheelHandler { }     // scrolling the page must not change a setting
}
