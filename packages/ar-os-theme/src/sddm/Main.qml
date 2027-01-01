// SPDX-License-Identifier: GPL-3.0-or-later
// AR OS login screen.
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import SddmComponents as Sddm
import "file:///usr/share/ar-os/words.js" as Words

Rectangle {
    id: root
    width: 1280; height: 800
    color: "#101113"

    readonly property real u: Math.max(0.8, Math.min(width / 1440, height / 900))
    readonly property color ink: "#FFFFFF"
    property int userIndex: Math.max(0, userModel.lastIndex)
    property string userName: ""
    property string realName: ""
    property string face: ""
    property int sessionIndex: sessionModel.lastIndex
    property bool busy: false
    property bool typedName: userModel.count === 0

    function login() {
        if (busy) return
        message.text = ""
        busy = true
        sddm.login(typedName ? nameField.text : userName, password.text, sessionIndex)
    }

    Sddm.TextConstants { id: strings }
    Connections {
        target: sddm
        function onLoginFailed() {
            root.busy = false
            password.text = ""
            password.forceActiveFocus()
            message.text = Words.t("That password didn't match. Please try again.")
            shake.restart()
        }
    }

    // Copies the selected user's details out of the model.
    Repeater {
        model: userModel
        Item {
            readonly property bool current: index === root.userIndex
            onCurrentChanged: sync()
            Component.onCompleted: sync()
            function sync() {
                if (!current) return
                root.userName = name
                root.realName = realName !== "" ? realName : name
                root.face = icon
            }
        }
    }

    Image { anchors.fill: parent; source: config.background; fillMode: Image.PreserveAspectCrop; asynchronous: false }
    Rectangle { anchors.fill: parent; color: "#101113"; opacity: 0.18 }

    ColumnLayout {
        anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: root.height * 0.10 }
        spacing: 0
        Timer { interval: 1000; running: true; repeat: true; triggeredOnStart: true
            onTriggered: { const n = new Date(); time.text = Qt.formatTime(n, "HH:mm"); date.text = n.toLocaleDateString(Qt.locale(), "dddd, d MMMM") } }
        Text { id: date; color: root.ink; opacity: 0.92; font { family: "Inter"; pixelSize: 21 * root.u; weight: Font.DemiBold } Layout.alignment: Qt.AlignHCenter }
        Text { id: time; color: root.ink; opacity: 0.96; font { family: "Inter"; pixelSize: 96 * root.u; weight: Font.Bold; letterSpacing: -3 * root.u } Layout.alignment: Qt.AlignHCenter }
    }

    ColumnLayout {
        id: panel
        anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: root.height * 0.15 }
        spacing: 14 * root.u

        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            implicitWidth: 92 * root.u; implicitHeight: implicitWidth; radius: width / 2
            color: "#33FFFFFF"; border { width: 1; color: "#40FFFFFF" }
            Text {
                anchors.centerIn: parent; color: root.ink
                text: (root.realName || "?").charAt(0).toUpperCase()
                font { family: "Inter"; pixelSize: 40 * root.u; weight: Font.DemiBold }
            }
            Canvas {
                id: faceCanvas
                anchors.fill: parent; anchors.margins: 1
                property string src: root.face.indexOf(".face.icon") >= 0 && root.face.indexOf("/usr/share/sddm/faces") < 0 ? root.face : ""
                onSrcChanged: if (src) loadImage(src)
                onImageLoaded: requestPaint()
                onPaint: {
                    const c = getContext("2d"); c.reset()
                    if (!src || !isImageLoaded(src)) return
                    c.beginPath(); c.arc(width / 2, height / 2, width / 2, 0, 2 * Math.PI); c.clip()
                    c.drawImage(src, 0, 0, width, height)
                }
            }
        }

        Button {
            id: who
            visible: !root.typedName
            Layout.alignment: Qt.AlignHCenter
            hoverEnabled: true
            contentItem: Text { text: root.realName + (userModel.count > 1 ? "  \u2304" : ""); color: root.ink; font { family: "Inter"; pixelSize: 20 * root.u; weight: Font.DemiBold } }
            background: Rectangle { radius: 9; color: who.hovered && userModel.count > 1 ? "#22FFFFFF" : "transparent"; border { width: who.visualFocus ? 2 : 0; color: root.ink } }
            Accessible.name: Words.t("User: %1", root.realName)
            onClicked: if (userModel.count > 1) userMenu.popup(who, 0, who.height + 4)
            Menu {
                id: userMenu
                Repeater { model: userModel; MenuItem { text: realName !== "" ? realName : name; onTriggered: { root.userIndex = index; password.forceActiveFocus() } } }
            }
        }

        component Pill: TextField {
            implicitWidth: 270 * root.u; implicitHeight: 42 * root.u
            Layout.alignment: Qt.AlignHCenter
            color: root.ink; placeholderTextColor: "#C8FFFFFF"; selectionColor: "#2C7BEA"
            leftPadding: 18 * root.u; rightPadding: 46 * root.u
            font { family: "Inter"; pixelSize: 15 * root.u; weight: Font.Normal }
            background: Rectangle { radius: height / 2; color: "#3AFFFFFF"; border { width: 1; color: parent.activeFocus ? "#A0FFFFFF" : "#38FFFFFF" } }
        }
        Pill { id: nameField; visible: root.typedName; placeholderText: Words.t("User name"); onAccepted: password.forceActiveFocus() }
        Pill {
            id: password
            echoMode: TextInput.Password
            placeholderText: Words.t("Enter password")
            enabled: !root.busy
            focus: true
            onAccepted: root.login()
            Component.onCompleted: forceActiveFocus()
            Accessible.name: Words.t("Password")
            transform: Translate { id: shift }
            SequentialAnimation {
                id: shake
                NumberAnimation { target: shift; property: "x"; to: -12; duration: 50 }
                NumberAnimation { target: shift; property: "x"; to: 10; duration: 70 }
                NumberAnimation { target: shift; property: "x"; to: -6; duration: 70 }
                NumberAnimation { target: shift; property: "x"; to: 0; duration: 60 }
            }
            RoundButton {
                anchors { right: parent.right; rightMargin: 5 * root.u; verticalCenter: parent.verticalCenter }
                implicitWidth: 32 * root.u; implicitHeight: implicitWidth
                visible: password.text.length > 0 || root.busy
                Accessible.name: Words.t("Log in")
                contentItem: Text { text: "\u2192"; color: "#1C1D20"; font { family: "Inter"; pixelSize: 17 * root.u; weight: Font.Bold } horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                background: Rectangle { radius: width / 2; color: "#F2FFFFFF" }
                onClicked: root.login()
            }
        }
        Text {
            id: message
            Layout.alignment: Qt.AlignHCenter; Layout.preferredHeight: 20 * root.u
            color: root.ink; font { family: "Inter"; pixelSize: 14 * root.u; weight: Font.Medium }
            Binding on text { when: keyboard.capsLock && message.text === ""; value: Words.t("Caps Lock is on") }
        }
    }

    component Quiet: Button {
        id: q
        hoverEnabled: true
        padding: 9 * root.u; leftPadding: 14 * root.u; rightPadding: leftPadding
        contentItem: Text { text: q.text; color: root.ink; opacity: 0.94; font { family: "Inter"; pixelSize: 14 * root.u; weight: Font.Medium } }
        background: Rectangle { radius: height / 2; color: q.down ? "#40FFFFFF" : q.hovered ? "#2CFFFFFF" : "transparent"; border { width: q.visualFocus ? 2 : 0; color: root.ink } }
    }
    RowLayout {
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 18 * root.u }
        Quiet {
            text: Words.t("Desktop: %1").arg(sessionNames.itemAt(root.sessionIndex) ? sessionNames.itemAt(root.sessionIndex).label : "Plasma")
            visible: sessionModel.rowCount() > 1
            onClicked: sessionMenu.popup()
            Menu { id: sessionMenu; Repeater { model: sessionModel; MenuItem { text: name; onTriggered: root.sessionIndex = index } } }
        }
        Quiet {
            visible: keyboard.layouts.length > 1
            text: visible ? keyboard.layouts[keyboard.currentLayout].longName : ""
            onClicked: keyboard.currentLayout = (keyboard.currentLayout + 1) % keyboard.layouts.length
        }
        Item { Layout.fillWidth: true }
        Quiet { text: Words.t("Sleep"); visible: sddm.canSuspend; onClicked: sddm.suspend() }
        Quiet { text: Words.t("Restart"); visible: sddm.canReboot; onClicked: sddm.reboot() }
        Quiet { text: Words.t("Shut down"); visible: sddm.canPowerOff; onClicked: sddm.powerOff() }
    }
    Repeater { id: sessionNames; model: sessionModel; Item { readonly property string label: name } }
}
