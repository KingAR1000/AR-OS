// SPDX-License-Identifier: GPL-3.0-or-later
// The window frame of AR OS: a quiet title bar with three round buttons on the left.
import QtQuick
import org.kde.kwin.decoration
import org.kde.ksvg as KSvg
import "file:///usr/share/ar-os/words.js" as Words

Decoration {
    id: root
    readonly property bool max: decoration.client.maximized
    readonly property bool active: decoration.client.active
    readonly property string look: "file:///usr/share/ar-os/frame/" + (tone.dark ? "dark/" : "light/")
    readonly property string art: look + (tone.glass ? "glass.svg" : "frame.svg")
    readonly property int barHeight: 34
    property alias decorationMask: shape.mask
    property alias supportsMask: shape.ready
    alpha: true

    Component.onCompleted: {
        borders.left = borders.right = borders.bottom = Qt.binding(() => 1);
        borders.top = Qt.binding(() => barHeight + 1);
        maximizedBorders.left = maximizedBorders.right = maximizedBorders.bottom = 0;
        maximizedBorders.top = Qt.binding(() => barHeight - 2);
        padding.left = padding.right = 46;
        padding.top = 37;
        padding.bottom = 55;
        decoration.installTitleItem(bar);
    }
    DecorationOptions { id: options; deco: decoration }
    Tone { id: tone }                                      // written by gen/shell.py, one for each look

    KSvg.FrameSvgItem {                                    // shadow, bar and hairline
        anchors.fill: parent
        visible: !root.max
        imagePath: root.art
        prefix: root.active ? "decoration" : "decoration-inactive"
    }
    KSvg.FrameSvgItem {
        id: shape
        property bool ready: true
        anchors { fill: parent; margins: 1 }
        opacity: 0
        imagePath: root.look + "frame.svg"
        prefix: "decoration"
    }
    Item {
        id: bar
        x: root.max ? 0 : root.padding.left
        y: root.max ? 0 : root.padding.top
        width: root.width - 2 * x
        height: root.max ? root.maximizedBorders.top : root.borders.top
        Rectangle {                                        // maximized, and below the curve of a glass bar
            anchors { fill: parent; topMargin: root.max ? 0 : 20; leftMargin: root.max ? 0 : 1; rightMargin: anchors.leftMargin }
            visible: root.max || tone.glass
            color: root.active ? tone.bar : tone.barInactive
        }
        Row {
            id: left
            anchors { left: parent.left; leftMargin: 9; verticalCenter: parent.verticalCenter }
            Repeater { model: options.titleButtonsLeft; delegate: button }
        }
        Row {
            id: right
            anchors { right: parent.right; rightMargin: 9; verticalCenter: parent.verticalCenter }
            Repeater { model: options.titleButtonsRight; delegate: button }
        }
        Text {
            readonly property int side: Math.max(left.width, right.width) + 20
            anchors { left: parent.left; right: parent.right; leftMargin: side; rightMargin: side; verticalCenter: parent.verticalCenter }
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideMiddle
            textFormat: Text.PlainText
            renderType: Text.NativeRendering
            font: options.titleFont
            color: root.active ? tone.ink : tone.inkInactive
            // "Home — Files" becomes "Home": the menu bar already names the program
            // and nothing open gives "Okular", which is the name people do not see anywhere else
            readonly property var plain: ({ "Okular": "Documents", "Haruna": "Player", "Ark": "Archives", "Dolphin": "Files", "Gwenview": "Photos", "KWrite": "Text Editor", "Discover": "Software" })
            // Files says where you are below this line already.
            readonly property string said: /\s[—–]\sDolphin$/.test(decoration.client.caption) ? "" : decoration.client.caption.replace(/^(.+\S)\s+[—–]\s+[^—–]{1,40}$/, "$1")
            // Photos names a folder by its whole path. Its own name says enough.
            text: plain[said] ? Words.t(plain[said]) : /^\/.*[^\/]$/.test(said) ? said.split("/").pop() : said
        }
    }
    Component {
        id: button
        DecorationButton {
            required property int modelData
            readonly property var art: ({[DecorationOptions.DecorationButtonClose]: "close", [DecorationOptions.DecorationButtonMinimize]: "minimize",
                                         [DecorationOptions.DecorationButtonMaximizeRestore]: root.max ? "restore" : "maximize"})[modelData]
            buttonType: modelData
            visible: art !== undefined && enabled
            width: visible ? 21 : 0
            height: 22
            Image {
                anchors.centerIn: parent
                width: 20; height: 20
                sourceSize { width: 20 * Screen.devicePixelRatio; height: 20 * Screen.devicePixelRatio }
                smooth: true
                source: parent.art ? root.look + parent.art + "-" + (parent.pressed ? "active" : pointers.containsMouse ? "hover" : root.active ? "normal" : "off") + ".svg" : ""
            }
        }
    }
    MouseArea {
        id: pointers
        x: bar.x; y: bar.y
        width: left.width + 18; height: bar.height
        hoverEnabled: true
        acceptedButtons: Qt.NoButton
    }
}
