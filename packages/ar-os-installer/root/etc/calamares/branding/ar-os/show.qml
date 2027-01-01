// SPDX-License-Identifier: GPL-3.0-or-later
// Shown while AR OS copies itself to the disk.
import QtQuick
import "file:///usr/share/ar-os/words.js" as Words

Item {
    id: show
    property int index: 0
    property bool activatedInCalamares: false
    function onActivate() { activatedInCalamares = true }
    function onLeave() { activatedInCalamares = false }
    readonly property string art: "file:///usr/share/ar-os/installer-art/"
    readonly property var slides: [
        { icon: "logo.png", title: Words.t("Make yourself at home"), text: Words.t("The dock at the bottom holds your apps. Press the Windows key and Space to find anything else.") },
        { icon: "ar-windows-apps.png", title: Words.t("Bring your Windows apps"), text: Words.t("With Windows app support installed, double-click an .exe file and AR OS offers to run it.") },
        { icon: "plasmadiscover.png", title: Words.t("Thousands of apps, one place"), text: Words.t("Software installs and updates everything. And a .deb file from a website opens with a double click.") },
        { icon: "ar-shield.png", title: Words.t("Always up to date"), text: Words.t("Updates and security fixes install by themselves in the background. You only restart when it suits you.") },
        { icon: "ar-os-logo.png", title: Words.t("Everything in Settings"), text: Words.t("Looks, extras, performance and protection. It opens by itself the first time you log in.") }
    ]
    Timer { interval: 7000; running: show.activatedInCalamares; repeat: true; onTriggered: fade.restart() }
    SequentialAnimation {
        id: fade
        NumberAnimation { target: slide; property: "opacity"; to: 0; duration: 260; easing.type: Easing.InCubic }
        ScriptAction { script: show.index = (show.index + 1) % show.slides.length }
        NumberAnimation { target: slide; property: "opacity"; to: 1; duration: 380; easing.type: Easing.OutCubic }
    }
    Image { anchors.fill: parent; source: show.art + "backdrop.jpg"; fillMode: Image.PreserveAspectCrop }
    Rectangle { anchors.fill: parent; color: "#101113"; opacity: 0.62 }
    Column {
        id: slide
        anchors.centerIn: parent
        width: Math.min(parent.width - 80, 520)
        spacing: 16
        Image { source: show.art + show.slides[show.index].icon; width: 104; height: 104; sourceSize: Qt.size(208, 208); anchors.horizontalCenter: parent.horizontalCenter }
        Text { text: show.slides[show.index].title; color: "white"; font { family: "Inter"; pixelSize: 28; bold: true } width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap }
        Text { text: show.slides[show.index].text; color: "#E3E4E8"; font { family: "Inter"; pixelSize: 16 } lineHeight: 1.3; width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap }
    }
    Row {
        anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 26 }
        spacing: 8
        Repeater { model: show.slides.length; Rectangle { required property int index; width: index === show.index ? 22 : 7; height: 7; radius: 3.5; color: "white"; opacity: index === show.index ? 0.95 : 0.4; Behavior on width { NumberAnimation { duration: 260 } } } }
    }
}
