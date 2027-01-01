// SPDX-License-Identifier: GPL-3.0-or-later
// The question before the computer shuts down, restarts or logs out: one small card in the middle of the screen.
import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.sessions
import "file:///usr/share/ar-os/words.js" as Words

Item {
    id: root
    width: screenGeometry.width; height: screenGeometry.height
    Kirigami.Theme.inherit: false
    Kirigami.Theme.colorSet: Kirigami.Theme.Window

    // KDE's session manager listens to these.
    signal logoutRequested()
    signal haltRequested()
    signal haltUpdateRequested()
    signal suspendRequested(int spdMethod)
    signal rebootRequested()
    signal rebootRequested2(int opt)
    signal rebootUpdateRequested()
    signal cancelRequested()
    signal lockScreenRequested()
    signal cancelSoftwareUpdateRequested()
    property alias backgroundColor: shade.color

    readonly property bool choose: sdtype === ShutdownType.ShutdownTypeDefault
    readonly property string kind: sdtype === ShutdownType.ShutdownTypeReboot ? "restart" : sdtype === ShutdownType.ShutdownTypeNone ? "leave" : "off"
    readonly property color ink: Kirigami.Theme.textColor
    readonly property bool dark: Kirigami.Theme.backgroundColor.hslLightness < .5
    property int seconds: 30

    function off() { softwareUpdatePending ? haltUpdateRequested() : haltRequested() }
    function restart() { softwareUpdatePending ? rebootUpdateRequested() : rebootRequested() }
    function go() { kind === "restart" ? restart() : kind === "leave" ? logoutRequested() : off() }

    SessionsModel { id: people; includeUnusedSessions: false }
    Timer { id: count; interval: 1000; repeat: true; running: !root.choose; onTriggered: if (--root.seconds <= 0) { stop(); root.go() } }
    Keys.onEscapePressed: cancelRequested()
    Shortcut { sequence: "Escape"; onActivated: root.cancelRequested() }

    Rectangle { id: shade; anchors.fill: parent; color: "black"; opacity: .38 }
    MouseArea { anchors.fill: parent; onClicked: root.cancelRequested() }

    component Push: T.Button {
        id: push
        property bool main: false
        Layout.fillWidth: true; Layout.preferredWidth: 1
        implicitHeight: 34; implicitWidth: label.implicitWidth + 20
        hoverEnabled: true
        activeFocusOnTab: true
        Keys.onReturnPressed: clicked()
        Keys.onEnterPressed: clicked()
        Keys.onLeftPressed: nextItemInFocusChain(false).forceActiveFocus(Qt.TabFocusReason)
        Keys.onUpPressed: nextItemInFocusChain(false).forceActiveFocus(Qt.TabFocusReason)
        Keys.onRightPressed: nextItemInFocusChain().forceActiveFocus(Qt.TabFocusReason)
        Keys.onDownPressed: nextItemInFocusChain().forceActiveFocus(Qt.TabFocusReason)
        contentItem: Text {
            id: label
            text: push.text; elide: Text.ElideRight
            color: push.main ? "#FFFFFF" : root.ink
            font { family: "Inter"; pixelSize: 13; weight: push.main ? Font.DemiBold : Font.Medium }
            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            radius: 9
            color: push.main ? Kirigami.Theme.highlightColor : Qt.alpha(root.ink, push.hovered ? .15 : .09)
            Rectangle { anchors.fill: parent; radius: parent.radius; color: push.down ? "#26000000" : push.main && push.hovered ? "#14FFFFFF" : "transparent" }
            Rectangle { anchors.fill: parent; anchors.margins: -3; radius: 12; color: "transparent"; border { width: 2; color: Qt.alpha(Kirigami.Theme.highlightColor, .6) } visible: push.visualFocus }
        }
    }
    component Note: Text {
        Layout.fillWidth: true
        visible: text !== ""
        color: root.ink; opacity: .68
        font { family: "Inter"; pixelSize: 12 }
        wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter
    }

    Rectangle {
        id: card
        anchors.centerIn: parent
        width: 312; height: column.implicitHeight + 40
        radius: 20
        color: root.dark ? "#F2242528" : "#F7F6F6F7"
        border { width: 1; color: root.dark ? "#2EFFFFFF" : "#24000000" }
        MouseArea { anchors.fill: parent }          // a click on the card is not a click beside it

        ColumnLayout {
            id: column
            x: 20; y: 22; width: parent.width - 40
            spacing: 8
            Image { source: "../splash/images/logo.svg"; sourceSize: Qt.size(56, 56); Layout.alignment: Qt.AlignHCenter; Layout.bottomMargin: 4 }
            Text {
                Layout.fillWidth: true
                text: Words.t(root.kind === "restart" ? "Restart this computer?" : root.kind === "leave" ? "Log out?" : "Shut down this computer?")
                color: root.ink; font { family: "Inter"; pixelSize: 15; weight: Font.Bold }
                wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter
            }
            Note { text: root.choose ? Words.t("Save your work first. Open apps are closed.") : Words.t("This happens by itself in %1 s.", root.seconds); font.features: ({ "tnum": 1 }) }
            Note { text: softwareUpdatePending && root.kind !== "leave" ? Words.t("Updates are installed first.") : "" }
            Note { text: people.count > 1 && root.kind !== "leave" ? Words.t("Someone else is logged in too and may lose work.") : "" }
            Note { text: rebootToFirmwareSetup ? Words.t("The computer then opens its firmware settings.") : "" }

            Push {
                main: true; focus: true; Layout.topMargin: 10
                text: Words.t(root.kind === "restart" ? "Restart" : root.kind === "leave" ? "Log out" : "Shut down")
                onClicked: root.go()
                Component.onCompleted: forceActiveFocus()
            }
            RowLayout {
                visible: root.choose
                spacing: 8
                Push { text: Words.t("Restart"); visible: maysd; onClicked: root.restart() }
                Push { text: Words.t("Sleep"); visible: spdMethods.SuspendState; onClicked: root.suspendRequested(2) }
                Push { text: Words.t("Log out"); visible: canLogout; onClicked: root.logoutRequested() }
            }
            Push { text: Words.t("Cancel"); onClicked: root.cancelRequested() }
        }
        scale: .96; opacity: 0
        Component.onCompleted: { scale = 1; opacity = 1 }
        Behavior on scale { NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
        Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
    }
}
