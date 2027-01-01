// SPDX-License-Identifier: GPL-3.0-or-later
// The lock screen, the same as the login screen: the time on top, and your name and password below.
// kscreenlocker provides root, authenticator, wallpaper, config and kscreenlocker_userName.
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import QtQuick.Window
import org.kde.breeze.components as Breeze
import org.kde.kirigami as Kirigami
import org.kde.kscreenlocker as ScreenLocker
import org.kde.plasma.private.battery
import org.kde.plasma.private.keyboardindicator as KeyboardIndicator
import org.kde.plasma.private.sessions
import org.kde.plasma.workspace.components as PW
import "file:///usr/share/ar-os/words.js" as Words

Item {
    id: lock
    readonly property real u: Math.max(.8, Math.min(width / 1440, height / 900))
    property bool awake: false          // the password field shows
    property bool free: false           // no password is needed
    // Dark letters where the picture is light, and the other way around.
    property bool darkTop: Application.styleHints.colorScheme === Qt.ColorScheme.Light
    property bool darkLow: darkTop
    property string note: ""
    readonly property color low: darkLow ? "#1D1D1F" : "#FFFFFF"
    readonly property color veil: darkLow ? "#000000" : "#FFFFFF"

    function wake() { awake = true; rest.restart(); authenticator.startAuthenticating() }
    function forget() { password.text = ""; note = "" }

    Connections {
        target: authenticator
        function onFailed(kind) {
            if (kind != 0) return;       // a finger that was not recognised is not a wrong password
            lock.note = Words.t("That password didn't match. Please try again.")
            shake.restart()
            again.restart()
        }
        function onSucceeded() {
            if (authenticator.hadPrompt) Qt.quit()
            else { lock.free = true; lock.awake = true; open.forceActiveFocus() }
        }
        function onInfoMessageChanged() { if (authenticator.infoMessage) lock.note = authenticator.infoMessage }
        function onErrorMessageChanged() { if (authenticator.errorMessage) lock.note = authenticator.errorMessage }
        function onPromptForSecretChanged() { password.forceActiveFocus() }
    }
    Connections { target: root; function onClearPassword() { lock.forget(); password.text = Qt.binding(() => PasswordSync.password); password.forceActiveFocus() } }
    SessionManagement { id: session; onAboutToSuspend: root.clearPassword() }
    KeyboardIndicator.KeyState { id: caps; key: Qt.Key_CapsLock }
    BatteryControlModel { id: battery }
    Timer { id: rest; interval: 12000; onTriggered: if (password.text === "" && !keys.keyboardActive && !lock.free) lock.awake = false }
    // The same wait after a wrong password as KDE has.
    Timer { id: again; interval: 3000; onTriggered: { root.clearPassword(); authenticator.startAuthenticating() } }

    // How light is the picture behind the letters? A tiny copy of it tells.
    Canvas {
        id: probe
        width: 16; height: 10; opacity: 0
        property url shot
        onImageLoaded: requestPaint()
        onPaint: {
            if (!isImageLoaded(shot)) return
            const c = getContext("2d")
            c.drawImage(shot, 0, 0, width, height)
            const light = (x, y, w, h) => {
                const d = c.getImageData(x, y, w, h).data
                let sum = 0
                for (let i = 0; i < d.length; i += 4) sum += .299 * d[i] + .587 * d[i + 1] + .114 * d[i + 2]
                return sum / (d.length / 4) > 150
            }
            lock.darkTop = light(5, 1, 6, 2)
            lock.darkLow = light(5, 6, 6, 3)
        }
        property var held
        function look() { wallpaper.grabToImage(r => { held = r; shot = r.url; loadImage(r.url) }, Qt.size(64, 40)) }
    }
    Timer { interval: 400; running: true; onTriggered: probe.look() }
    Connections { target: wallpaper; function onWidthChanged() { probe.look() } }

    MouseArea {
        id: area
        property int moves: 0
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: lock.awake ? Qt.ArrowCursor : Qt.BlankCursor
        onPressed: { lock.wake(); password.forceActiveFocus() }
        onPositionChanged: if (++moves > 2) lock.wake()
    }

    ArClock {
        visible: config.alwaysShowClock
        anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: parent.height * .10 }
        ink: lock.darkTop ? "#1D1D1F" : "#FFFFFF"
        u: lock.u
    }

    component Quiet: Button {
        id: quiet
        hoverEnabled: true
        padding: 9 * lock.u; leftPadding: 14 * lock.u; rightPadding: leftPadding
        contentItem: Text { text: quiet.text; color: lock.low; opacity: .94; font { family: "Inter"; pixelSize: 14 * lock.u; weight: Font.Medium } }
        background: Rectangle { radius: height / 2; color: Qt.alpha(lock.veil, quiet.down ? .22 : quiet.hovered ? .14 : 0); border { width: quiet.visualFocus ? 2 : 0; color: lock.low } }
    }

    // The on-screen keyboard moves the stack up. It is made for KDE's lock screen, hence the names.
    StackView {
        id: stack
        width: parent.width; height: parent.height
        focus: true
        opacity: lock.awake ? 1 : 0
        visible: opacity > 0 || !lock.awake
        Behavior on opacity { NumberAnimation { duration: Kirigami.Units.longDuration } }
        Keys.onEscapePressed: { lock.awake = false; if (keys.keyboardActive) keys.showHide(); root.clearPassword() }
        Keys.onPressed: e => { lock.wake(); e.accepted = false }

        initialItem: FocusScope {
            id: block
            readonly property int visibleBoundary: column.y + column.height
            focus: true
            ColumnLayout {
                id: column
                anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: parent.height * .13 }
                spacing: 14 * lock.u
                transform: Translate { id: shift }
                SequentialAnimation {
                    id: shake
                    NumberAnimation { target: shift; property: "x"; to: -12; duration: 50 }
                    NumberAnimation { target: shift; property: "x"; to: 10; duration: 70 }
                    NumberAnimation { target: shift; property: "x"; to: -6; duration: 70 }
                    NumberAnimation { target: shift; property: "x"; to: 0; duration: 60 }
                }

                Loader {
                    active: config.showMediaControls
                    source: "MediaControls.qml"
                    visible: item && item.visible
                    Layout.alignment: Qt.AlignHCenter; Layout.preferredWidth: 320 * lock.u; Layout.bottomMargin: 14 * lock.u
                    Kirigami.Theme.inherit: false
                    Kirigami.Theme.textColor: lock.low
                }
                Rectangle {
                    Layout.alignment: Qt.AlignHCenter
                    implicitWidth: 92 * lock.u; implicitHeight: implicitWidth; radius: width / 2
                    color: Qt.alpha(lock.veil, lock.darkLow ? .12 : .2); border { width: 1; color: Qt.alpha(lock.veil, .2) }
                    Text {
                        anchors.centerIn: parent; color: lock.low
                        text: (kscreenlocker_userName || "?").charAt(0).toUpperCase()
                        font { family: "Inter"; pixelSize: 40 * lock.u; weight: Font.DemiBold }
                    }
                    Canvas {
                        id: face
                        anchors.fill: parent; anchors.margins: 1
                        readonly property string src: kscreenlocker_userImage !== "" ? "file://" + kscreenlocker_userImage.split("/").map(encodeURIComponent).join("/") : ""
                        Component.onCompleted: if (src) loadImage(src)
                        onImageLoaded: requestPaint()
                        onPaint: {
                            const c = getContext("2d"); c.reset()
                            if (!src || !isImageLoaded(src)) return
                            c.beginPath(); c.arc(width / 2, height / 2, width / 2, 0, 2 * Math.PI); c.clip()
                            c.drawImage(src, 0, 0, width, height)
                        }
                    }
                }
                Text {
                    Layout.alignment: Qt.AlignHCenter
                    text: kscreenlocker_userName; textFormat: Text.PlainText
                    color: lock.low; font { family: "Inter"; pixelSize: 20 * lock.u; weight: Font.DemiBold }
                }
                TextField {
                    id: password
                    visible: !lock.free
                    implicitWidth: 270 * lock.u; implicitHeight: 42 * lock.u
                    Layout.alignment: Qt.AlignHCenter
                    focus: true
                    enabled: !authenticator.graceLocked
                    readOnly: again.running
                    echoMode: TextInput.Password
                    inputMethodHints: Qt.ImhHiddenText | Qt.ImhSensitiveData | Qt.ImhNoAutoUppercase | Qt.ImhNoPredictiveText
                    text: PasswordSync.password
                    Binding { target: PasswordSync; property: "password"; value: password.text }
                    placeholderText: Words.t("Enter password")
                    placeholderTextColor: Qt.alpha(lock.low, .72); color: lock.low; selectionColor: Kirigami.Theme.highlightColor
                    leftPadding: 18 * lock.u; rightPadding: 46 * lock.u
                    font { family: "Inter"; pixelSize: 15 * lock.u }
                    background: Rectangle { radius: height / 2; color: Qt.alpha(lock.veil, lock.darkLow ? .10 : .23); border { width: 1; color: Qt.alpha(lock.veil, password.activeFocus ? .5 : .22) } }
                    cursorVisible: lock.awake && activeFocus        // a hidden blinking cursor would keep the computer busy
                    Accessible.name: Words.t("Password")
                    onTextEdited: rest.restart()
                    // The first key only wakes the screen, and Return on an empty field does nothing.
                    onAccepted: if (lock.awake && text !== "" && !again.running) authenticator.respond(text)
                    RoundButton {
                        anchors { right: parent.right; rightMargin: 5 * lock.u; verticalCenter: parent.verticalCenter }
                        implicitWidth: 32 * lock.u; implicitHeight: implicitWidth
                        visible: password.text !== ""
                        Accessible.name: Words.t("Unlock")
                        contentItem: Text { text: "\u2192"; color: lock.darkLow ? "#FFFFFF" : "#1C1D20"; font { family: "Inter"; pixelSize: 17 * lock.u; weight: Font.Bold } horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                        background: Rectangle { radius: width / 2; color: lock.darkLow ? "#E61D1D1F" : "#F2FFFFFF" }
                        onClicked: password.accepted()
                    }
                }
                Quiet {
                    id: open
                    visible: lock.free
                    Layout.alignment: Qt.AlignHCenter
                    text: Words.t("Unlock")
                    Keys.onReturnPressed: Qt.quit()
                    Keys.onEnterPressed: Qt.quit()
                    onClicked: Qt.quit()
                    background: Rectangle { radius: height / 2; color: Qt.alpha(lock.veil, open.hovered ? .24 : .16) }
                }
                Text {
                    Layout.alignment: Qt.AlignHCenter; Layout.preferredHeight: 20 * lock.u
                    textFormat: Text.PlainText
                    text: lock.note !== "" ? lock.note : caps.locked ? Words.t("Caps Lock is on")
                        : !lock.free && authenticator.authenticatorTypes & ScreenLocker.Authenticator.Fingerprint && finger.done ? Words.t("Or use your fingerprint") : ""
                    color: lock.low; font { family: "Inter"; pixelSize: 14 * lock.u; weight: Font.Medium }
                    // The sign for a fingerprint reader is there for a moment on every computer, until KDE has looked.
                    Timer { id: finger; property bool done: false; interval: 2500; running: lock.awake; onTriggered: done = true }
                }
            }
        }
    }

    RowLayout {
        id: foot
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 18 * lock.u }
        opacity: stack.opacity; visible: opacity > 0
        Quiet { text: Words.t("On-screen keyboard"); visible: keys.status === Loader.Ready; focusPolicy: Qt.TabFocus; onClicked: { password.forceActiveFocus(); keys.showHide() } }
        Quiet {
            visible: layouts.hasMultipleKeyboardLayouts
            text: layouts.layoutNames.longName
            focusPolicy: Qt.TabFocus
            onClicked: layouts.keyboardLayout.switchToNextLayout()
            PW.KeyboardLayoutSwitcher { id: layouts; anchors.fill: parent; acceptedButtons: Qt.NoButton }
        }
        Item { Layout.fillWidth: true }
        Text {
            visible: battery.hasInternalBatteries
            text: Words.t("Battery %1%", battery.percent)
            color: lock.low; opacity: .94; font { family: "Inter"; pixelSize: 14 * lock.u; weight: Font.Medium; features: { "tnum": 1 } }
            Layout.rightMargin: 10 * lock.u
        }
        Quiet { text: Words.t("Switch user"); visible: session.canSwitchUser; onClicked: session.switchUser() }
        Quiet { text: Words.t("Sleep"); visible: root.suspendToRamSupported; onClicked: root.suspendToRam() }
    }
    Breeze.VirtualKeyboardLoader { id: keys; z: 1; screenRoot: lock; mainStack: stack; mainBlock: block; passwordField: password }
    Loader {
        z: 2; active: root.viewVisible; source: "LockOsd.qml"
        anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 18 * lock.u }
    }

    opacity: 0
    Component.onCompleted: { opacity = 1; password.forceActiveFocus(); authenticator.startAuthenticating() }
    Behavior on opacity { NumberAnimation { duration: Kirigami.Units.longDuration } }
}
