// SPDX-License-Identifier: GPL-3.0-or-later
// A month at a time. Scroll or use the arrows to leaf through it, click the title to come back.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "file:///usr/share/ar-os/words.js" as Words

FocusScope {
    id: page
    property date today: new Date()
    signal done()
    readonly property real cellWidth: Math.floor((width - 24) / 7)
    property int ahead: 0                                          // months from now
    readonly property date first: new Date(today.getFullYear(), today.getMonth() + ahead, 1)
    readonly property int start: Qt.locale().firstDayOfWeek % 7     // Sunday is 0
    readonly property int skip: (first.getDay() - start + 7) % 7
    readonly property int rows: Math.ceil((skip + new Date(first.getFullYear(), first.getMonth() + 1, 0).getDate()) / 7)
    readonly property color ink: Kirigami.Theme.textColor
    implicitHeight: body.implicitHeight + 24
    focus: true
    Keys.onLeftPressed: ahead--
    Keys.onRightPressed: ahead++
    Keys.onUpPressed: ahead -= 12
    Keys.onDownPressed: ahead += 12
    Keys.onPressed: e => { if (e.key === Qt.Key_Home) ahead = 0 }

    function big(s) { return s.charAt(0).toUpperCase() + s.slice(1) }

    component Label: Text {
        color: page.ink
        font { family: "Inter"; pixelSize: 13 }
        renderType: Text.NativeRendering
        horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
    }
    component Arrow: MouseArea {
        property alias icon: sign.source
        implicitWidth: 26; implicitHeight: 26; hoverEnabled: true
        activeFocusOnTab: true
        Accessible.role: Accessible.Button
        Keys.onReturnPressed: clicked(null)
        Rectangle { anchors.fill: parent; radius: 6; color: page.ink; opacity: parent.containsPress ? .16 : parent.containsMouse || parent.activeFocus ? .08 : 0 }
        Kirigami.Icon { id: sign; anchors.centerIn: parent; width: 16; height: 16 }
    }

    WheelHandler {
        property real sum: 0
        acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
        onWheel: e => { sum += e.angleDelta.y; if (Math.abs(sum) >= 120) { page.ahead -= Math.sign(sum); sum = 0 } }
    }
    ColumnLayout {
        id: body
        x: 12; y: 12; width: parent.width - 24
        spacing: 0
        Missed { Layout.fillWidth: true; Layout.bottomMargin: 10; now: page.today; onDone: page.done() }
        Label { text: page.big(page.today.toLocaleDateString(Qt.locale(), "dddd")); font.pixelSize: 12; font.weight: Font.DemiBold; color: Kirigami.Theme.highlightColor; Layout.leftMargin: 8 }
        Label { text: page.today.toLocaleDateString(Qt.locale(), "d MMMM"); font.pixelSize: 22; font.weight: Font.DemiBold; Layout.leftMargin: 8; Layout.bottomMargin: 10 }
        Rectangle { Layout.fillWidth: true; Layout.leftMargin: 8; Layout.rightMargin: 8; implicitHeight: 1; color: page.ink; opacity: .12 }
        RowLayout {
            Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 4; Layout.leftMargin: 8
            spacing: 2
            Label {
                Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft
                text: page.big(page.first.toLocaleDateString(Qt.locale(), "MMMM yyyy")); font.weight: Font.DemiBold
                TapHandler { onTapped: page.ahead = 0 }
            }
            Arrow { icon: "go-previous-symbolic"; Accessible.name: Words.t("Previous month"); onClicked: page.ahead-- }
            Arrow { icon: "go-next-symbolic"; Accessible.name: Words.t("Next month"); onClicked: page.ahead++ }
        }
        Grid {
            columns: 7
            Repeater {
                model: 7
                Label { required property int index; width: page.cellWidth; height: 24; font.pixelSize: 11; opacity: .55; text: Qt.locale().dayName((page.start + index) % 7, Locale.ShortFormat).charAt(0).toUpperCase() }
            }
            Repeater {
                model: page.rows * 7
                Item {
                    id: cell
                    required property int index
                    readonly property date day: new Date(page.first.getFullYear(), page.first.getMonth(), 1 - page.skip + index)
                    readonly property bool mine: day.getMonth() === page.first.getMonth()
                    readonly property bool now: day.toDateString() === page.today.toDateString()
                    width: page.cellWidth; height: 32
                    Rectangle { anchors.centerIn: parent; width: 28; height: 28; radius: 14; color: Kirigami.Theme.highlightColor; visible: cell.now }
                    Label {
                        anchors.fill: parent; text: cell.day.getDate()
                        color: cell.now ? Kirigami.Theme.highlightedTextColor : page.ink; font.weight: cell.now ? Font.DemiBold : Font.Normal
                        opacity: cell.mine ? 1 : .32
                    }
                }
            }
        }
    }
}
