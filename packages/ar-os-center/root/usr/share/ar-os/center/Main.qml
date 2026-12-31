// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

QQC.ApplicationWindow {
    id: root
    required property var center
    property string startPage: "welcome"
    property string page: startPage
    property string note: ""
    property bool noteOk: true

    width: 980; height: 660
    minimumWidth: 720; minimumHeight: 520
    visible: true
    title: "AR Center"
    color: Kirigami.Theme.backgroundColor

    readonly property var pages: [
        { id: "welcome", name: "Welcome", icon: "ar-os-logo" },
        { id: "look", name: "Look and layout", icon: "ar-look" },
        { id: "extras", name: "Apps and extras", icon: "plasmadiscover" },
        { id: "performance", name: "Performance", icon: "utilities-system-monitor" },
        { id: "protection", name: "Protection", icon: "ar-shield" },
        { id: "tips", name: "Tips", icon: "ar-tips" },
        { id: "about", name: "About", icon: "ar-about" }
    ]
    readonly property color faint: Qt.alpha(Kirigami.Theme.textColor, 0.09)
    readonly property color dim: Qt.alpha(Kirigami.Theme.textColor, 0.72)

    Connections {
        target: root.center
        function onFinished(ok, text) { root.note = text; root.noteOk = ok; noteTimer.restart() }
        function onProgress(pct, text) { if (pct >= 0) bar.value = pct; bar.indeterminate = pct < 0; barText.text = text }
    }
    Timer { id: noteTimer; interval: 7000; onTriggered: root.note = "" }

    // ---- building blocks ----------------------------------------------------
    component Heading: QQC.Label { font.pixelSize: 28; font.weight: Font.Bold; Layout.fillWidth: true; wrapMode: Text.Wrap }
    component Lead: QQC.Label { color: root.dim; font.pixelSize: 15; Layout.fillWidth: true; wrapMode: Text.Wrap; lineHeight: 1.25; Layout.bottomMargin: 10 }
    component Group: QQC.Label { font.weight: Font.DemiBold; font.pixelSize: 15; Layout.topMargin: 12; Layout.fillWidth: true }
    component Card: Rectangle {
        default property alias content: inner.data
        property alias spacing: inner.spacing
        Layout.fillWidth: true
        implicitHeight: inner.implicitHeight + 2
        radius: 12
        Kirigami.Theme.colorSet: Kirigami.Theme.View
        Kirigami.Theme.inherit: false
        color: Kirigami.Theme.backgroundColor
        border { width: 1; color: root.faint }
        ColumnLayout { id: inner; anchors { fill: parent; margins: 1 } spacing: 0 }
    }
    component Line: Rectangle { Layout.fillWidth: true; Layout.leftMargin: 16; implicitHeight: 1; color: root.faint }
    component Entry: RowLayout {
        id: entry
        property string icon: ""
        property string title: ""
        property string text: ""
        property string badge: ""
        default property alias trailing: tail.data
        spacing: 14
        Layout.fillWidth: true
        Layout.margins: 14
        Kirigami.Icon { source: entry.icon; visible: entry.icon !== ""; implicitWidth: 40; implicitHeight: 40 }
        ColumnLayout {
            spacing: 2
            Layout.fillWidth: true
            RowLayout {
                spacing: 8
                QQC.Label { text: entry.title; font.weight: Font.DemiBold; elide: Text.ElideRight; Layout.maximumWidth: implicitWidth + 1; Layout.fillWidth: true }
                Rectangle {
                    visible: entry.badge !== ""
                    implicitWidth: badgeLabel.implicitWidth + 14; implicitHeight: badgeLabel.implicitHeight + 4; radius: height / 2
                    color: Qt.alpha(Kirigami.Theme.neutralTextColor, 0.16)
                    QQC.Label { id: badgeLabel; anchors.centerIn: parent; text: entry.badge; font.pixelSize: 11; font.weight: Font.DemiBold; color: Kirigami.Theme.neutralTextColor }
                }
                Item { Layout.fillWidth: true }
            }
            QQC.Label { text: entry.text; visible: text !== ""; color: root.dim; wrapMode: Text.Wrap; Layout.fillWidth: true }
        }
        RowLayout { id: tail; spacing: 8 }
    }
    component Choice: QQC.AbstractButton {
        id: choice
        property string caption: ""
        property bool chosen: false
        checkable: false
        Layout.fillWidth: true
        implicitHeight: column.implicitHeight + 20
        hoverEnabled: true
        Accessible.name: text + (chosen ? ", selected" : "")
        default property alias picture: pic.data
        background: Rectangle {
            radius: 14
            Kirigami.Theme.colorSet: Kirigami.Theme.View
            Kirigami.Theme.inherit: false
            color: choice.hovered ? Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.highlightColor, 0.07)) : Kirigami.Theme.backgroundColor
            border { width: choice.chosen || choice.visualFocus ? 2 : 1; color: choice.chosen || choice.visualFocus ? Kirigami.Theme.highlightColor : root.faint }
        }
        padding: 10
        contentItem: ColumnLayout {
            id: column
            spacing: 8
            Item { id: pic; Layout.fillWidth: true; implicitHeight: childrenRect.height }
            RowLayout {
                Layout.leftMargin: 4
                ColumnLayout {
                    spacing: 1
                    QQC.Label { text: choice.text; font.weight: Font.DemiBold }
                    QQC.Label { text: choice.caption; color: root.dim; font.pixelSize: 12; Layout.fillWidth: true; wrapMode: Text.Wrap }
                }
                Kirigami.Icon { source: "checkmark"; visible: choice.chosen; color: Kirigami.Theme.highlightColor; implicitWidth: 20; implicitHeight: 20 }
            }
        }
    }
    // A miniature desktop, drawn rather than photographed, so it is always accurate.
    component Mini: Rectangle {
        property bool dark: false
        property bool classic: false
        width: parent.width; height: Math.round(width * 0.5); radius: 9; clip: true
        color: "#212224"
        Image { anchors.fill: parent; source: "file:///usr/share/wallpapers/Shoreline/contents/images" + (parent.dark ? "_dark" : "") + "/1920x1080.jpg"; sourceSize.width: 480; fillMode: Image.PreserveAspectCrop; asynchronous: true }
        Rectangle { visible: !parent.classic; width: parent.width; height: 8; color: parent.dark ? "#D9212224" : "#D9F3F3F4" }
        Rectangle {
            readonly property color ink: parent.dark ? "#F2F2F4" : "#1C1D20"
            anchors.centerIn: parent; anchors.verticalCenterOffset: -4; width: parent.width * 0.44; height: parent.height * 0.48; radius: 5; color: parent.dark ? "#212224" : "#FFFFFF"
            Row {
                spacing: 3; y: 5
                x: parent.parent.classic ? parent.width - width - 6 : 6
                layoutDirection: parent.parent.classic ? Qt.RightToLeft : Qt.LeftToRight
                Repeater { model: ["#FF5F57", "#FEBC2E", "#28C840"]; Rectangle { required property string modelData; width: 5; height: 5; radius: 2.5; color: modelData } }
            }
            Column { x: 8; y: 18; spacing: 5; Repeater { model: [0.8, 0.6, 0.7]; Rectangle { required property real modelData; width: parent.parent.width * modelData * 0.9; height: 3; radius: 1.5; color: parent.parent.ink; opacity: 0.18 } } }
        }
        Rectangle {
            readonly property bool wide: parent.classic
            anchors { bottom: parent.bottom; bottomMargin: wide ? 0 : 5; horizontalCenter: parent.horizontalCenter }
            width: wide ? parent.width : 92; height: 17; radius: wide ? 0 : 5; color: parent.dark ? "#D9212224" : "#D9F3F3F4"
            Row {
                spacing: 3; anchors.verticalCenter: parent.verticalCenter; x: parent.wide ? 5 : 7
                Repeater { model: ["org.kde.dolphin", "firefox-esr", "plasmadiscover", "elisa", "preferences-system"]; Kirigami.Icon { required property string modelData; source: modelData; width: 13; height: 13; roundToIconSize: false } }
            }
        }
    }
    component Tile: QQC.AbstractButton {
        id: tileBtn
        property string iconName: ""
        property string caption: ""
        Layout.fillWidth: true
        Layout.preferredWidth: 1
        implicitHeight: 136
        hoverEnabled: true
        background: Rectangle {
            radius: 14
            Kirigami.Theme.colorSet: Kirigami.Theme.View
            Kirigami.Theme.inherit: false
            color: tileBtn.hovered ? Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.highlightColor, 0.07)) : Kirigami.Theme.backgroundColor
            border { width: tileBtn.visualFocus ? 2 : 1; color: tileBtn.visualFocus ? Kirigami.Theme.highlightColor : root.faint }
        }
        padding: 14
        contentItem: ColumnLayout {
            spacing: 3
            Kirigami.Icon { source: tileBtn.iconName; implicitWidth: 56; implicitHeight: 56; roundToIconSize: false; Layout.leftMargin: -4; Layout.topMargin: -4 }
            Item { Layout.fillHeight: true }
            QQC.Label { text: tileBtn.text; font.weight: Font.DemiBold; Layout.fillWidth: true; elide: Text.ElideRight }
            QQC.Label { text: tileBtn.caption; color: root.dim; font.pixelSize: 12; Layout.fillWidth: true; elide: Text.ElideRight }
        }
    }

    // ---- pages ----------------------------------------------------------------
    Component {
        id: welcomePage
        ColumnLayout {
            spacing: 14
            Heading { text: root.center.system.live ? "Try AR OS" : "Welcome to AR OS" }
            Lead { text: root.center.system.live ? "You are running AR OS from the USB stick. Nothing on this computer changes until you choose Install." : "Your computer is ready. Here are a few things people like to do first." }
            GridLayout {
                columns: 3; columnSpacing: 12; rowSpacing: 12; Layout.fillWidth: true
                Tile { iconName: "ar-look"; text: "Choose your look"; caption: "Light, dark, dock or taskbar"; onClicked: root.page = "look" }
                Tile { iconName: "ar-windows-apps"; text: "Windows apps and games"; caption: "Run .exe files, get Steam"; onClicked: root.page = "extras" }
                Tile { iconName: "plasmadiscover"; text: "Get apps"; caption: "Browse thousands in Software"; onClicked: root.center.open("software") }
                Tile { iconName: "timeshift"; text: "Set up backups"; caption: "Undo a bad update in minutes"; onClicked: root.center.open("backup") }
                Tile { iconName: "kdeconnect"; text: "Connect your phone"; caption: "Share files and notifications"; onClicked: root.page = "protection" }
                Tile { iconName: "ar-tips"; text: "Learn the basics"; caption: "From Windows or a Mac"; onClicked: root.page = "tips" }
            }
        }
    }
    Component {
        id: lookPage
        ColumnLayout {
            spacing: 12
            Heading { text: "Look and layout" }
            Group { text: "Appearance" }
            RowLayout {
                spacing: 12; Layout.fillWidth: true; uniformCellSizes: true
                Choice { text: "Light"; caption: "Bright and clear"; chosen: root.center.look.mode === "light"; onClicked: root.center.setMode("light"); Mini { classic: root.center.look.layout === "classic" } }
                Choice { text: "Dark"; caption: "Easy on the eyes at night"; chosen: root.center.look.mode === "dark"; onClicked: root.center.setMode("dark"); Mini { dark: true; classic: root.center.look.layout === "classic" } }
            }
            Group { text: "Desktop layout" }
            RowLayout {
                spacing: 12; Layout.fillWidth: true; uniformCellSizes: true
                Choice { text: "AR"; caption: "Menu bar on top, dock below. Familiar from a Mac."; chosen: root.center.look.layout === "ar"; onClicked: root.center.setLayout("ar"); Mini { dark: root.center.look.mode === "dark" } }
                Choice { text: "Classic"; caption: "One taskbar with a start menu. Familiar from Windows."; chosen: root.center.look.layout === "classic"; onClicked: root.center.setLayout("classic"); Mini { classic: true; dark: root.center.look.mode === "dark" } }
            }
            Card {
                Layout.topMargin: 6
                Entry { icon: "org.kde.gwenview"; title: "Wallpaper"; QQC.Button { text: "Choose…"; onClicked: root.center.open("wallpaper") } }
                Line {}
                Entry { icon: "ar-access"; title: "Accessibility"; text: "Screen reader, larger text and keyboard help"; QQC.Button { text: "Open…"; onClicked: root.center.open("accessibility") } }
            }
        }
    }
    Component {
        id: extrasPage
        ColumnLayout {
            spacing: 12
            Heading { text: "Apps and extras" }
            Lead { text: "Add what you need, remove what you don't. AR OS itself is free software; the few items that are not are marked." }
            Card {
                Repeater {
                    model: root.center.features
                    ColumnLayout {
                        required property var modelData
                        required property int index
                        spacing: 0
                        Line { visible: parent.index > 0 }
                        Entry {
                            icon: modelData.icon; title: modelData.name; text: modelData.summary + (modelData.details ? " " + modelData.details : "")
                            badge: modelData.free ? "" : "Proprietary"
                            QQC.Label { visible: !modelData.installed && modelData.download_mb > 0; text: modelData.download_mb >= 1000 ? (modelData.download_mb / 1000).toFixed(1) + " GB" : modelData.download_mb + " MB"; color: root.dim; font.pixelSize: 12 }
                            QQC.BusyIndicator { visible: root.center.busy === modelData.id; running: visible; implicitWidth: 28; implicitHeight: 28 }
                            QQC.Button {
                                visible: root.center.busy !== modelData.id
                                enabled: root.center.busy === "" && !(modelData.installed && modelData.release)
                                text: modelData.installed ? (modelData.release ? "Installed" : "Remove") : "Install"
                                Accessible.name: text + " " + modelData.name
                                onClicked: root.center.setFeature(modelData.id, !modelData.installed)
                            }
                        }
                    }
                }
            }
        }
    }
    Component {
        id: performancePage
        ColumnLayout {
            spacing: 12
            Heading { text: "Performance" }
            Lead { text: "AR OS measured this computer (" + root.center.system.cpu + ", " + root.center.system.ram + " of memory) and picked a profile for it. You can choose another one." }
            QQC.ButtonGroup { id: tiers }
            Card {
                Repeater {
                    model: [
                        { id: "auto", name: "Automatic", text: "Recommended. Currently using " + ({ eco: "Light", balanced: "Balanced", max: "Full effects" })[root.center.system.tier] + "." },
                        { id: "eco", name: "Light", text: "For older computers: no blur, shorter animations, smallest memory use." },
                        { id: "balanced", name: "Balanced", text: "All the polish, tuned for everyday computers." },
                        { id: "max", name: "Full effects", text: "For powerful computers with plenty of memory." }
                    ]
                    ColumnLayout {
                        required property var modelData
                        required property int index
                        spacing: 0
                        Line { visible: parent.index > 0 }
                        Entry {
                            title: modelData.name; text: modelData.text
                            QQC.RadioButton { QQC.ButtonGroup.group: tiers; checked: root.center.system.chosen === modelData.id; enabled: root.center.busy === ""; Accessible.name: modelData.name; onClicked: root.center.setTier(modelData.id) }
                        }
                    }
                }
            }
            QQC.Label { text: "Visual effects change the next time you log in."; color: root.dim; Layout.fillWidth: true; wrapMode: Text.Wrap }
            Card {
                Entry { icon: "utilities-system-monitor"; title: "What is using my computer?"; text: "See running apps, memory and disk activity"; QQC.Button { text: "Open…"; onClicked: root.center.open("monitor") } }
                Line {}
                Entry { icon: "ar-look"; title: "Fine-tune effects"; QQC.Button { text: "Open…"; onClicked: root.center.open("effects") } }
            }
        }
    }
    component Status: RowLayout {
        property bool good: true
        property string yes: "On"
        property string no: "Off"
        spacing: 6
        Rectangle { implicitWidth: 8; implicitHeight: 8; radius: 4; color: parent.good ? "#28C840" : root.dim; opacity: parent.good ? 1 : .55 }
        QQC.Label { text: parent.good ? parent.yes : parent.no; font.weight: Font.Medium; color: parent.good ? Kirigami.Theme.positiveTextColor : root.dim }
    }
    Component {
        id: protectionPage
        ColumnLayout {
            spacing: 12
            readonly property var sec: root.center.security
            Heading { text: "Protection" }
            Lead { text: "These safeguards are on from the start. AR OS collects no usage data." }
            Card {
                Entry { icon: "ar-shield"; title: "Firewall"; text: "Blocks uninvited connections from other devices"; Status { good: sec.firewall } QQC.Button { text: "Rules…"; onClicked: root.center.open("firewall") } }
                Line {}
                Entry { icon: "ar-update"; title: "Automatic updates"; text: "AR OS, security fixes and apps update in the background; nothing restarts by itself"; Status { good: sec.updates } QQC.Button { text: "Updates…"; onClicked: root.center.open("updates") } }
                Line {}
                Entry { icon: "ar-confine"; title: "App confinement"; text: "AppArmor limits the damage a hacked app can do"; Status { good: sec.apparmor } }
                Line {}
                Entry { icon: "ar-lock"; title: "Disk encryption"; text: sec.encrypted ? "A thief cannot read your files" : "Can only be chosen while installing AR OS"; Status { good: sec.encrypted } }
                Line {}
                Entry { icon: "ar-chip"; title: "Secure Boot"; text: sec.secureboot === "unavailable" ? "This computer does not offer it" : sec.secureboot === "on" ? "Only trusted systems can start" : "You can switch it on in your computer's firmware settings"; Status { good: sec.secureboot === "on"; no: sec.secureboot === "unavailable" ? "Not available" : "Off" } }
            }
            Card {
                Entry { icon: "kdeconnect"; title: "Phone connection"; text: "Let KDE Connect reach this computer on home networks"; QQC.Switch { checked: sec.phone; enabled: root.center.busy === ""; Accessible.name: "Phone connection"; onToggled: root.center.setPhone(checked) } QQC.Button { text: "Pair…"; enabled: sec.phone; onClicked: root.center.open("phone") } }
                Line {}
                Entry { icon: "timeshift"; title: "System snapshots"; text: "Go back to yesterday if an update misbehaves"; QQC.Button { text: "Set up…"; onClicked: root.center.open("backup") } }
            }
        }
    }
    Component {
        id: tipsPage
        ColumnLayout {
            spacing: 12
            Heading { text: "Tips" }
            Group { text: "Keyboard" }
            Card {
                Repeater {
                    model: [["Super + Space", "Search for apps, files, settings and sums"], ["Super (Windows or Command key)", "All apps"], ["Ctrl + Up", "See all windows"],
                            ["Super + W, Super + M", "Close or minimise a window"], ["Super + Tab", "Switch between windows"], ["Super + arrow keys", "Snap a window to one side"],
                            ["Super + Shift + 3, 4 or 5", "Picture of the screen, of a part, or more choices"], ["Super + L", "Lock the screen"], ["Super + V", "Clipboard history"],
                            ["Super + .", "Emoji"], ["Ctrl + Alt + T", "Terminal, if you like one. You never have to."]]
                    ColumnLayout {
                        required property var modelData
                        required property int index
                        spacing: 0
                        Line { visible: parent.index > 0 }
                        RowLayout {
                            Layout.margins: 11; Layout.leftMargin: 16; spacing: 16
                            QQC.Label { text: modelData[0]; font.weight: Font.DemiBold; Layout.preferredWidth: 190 }
                            QQC.Label { text: modelData[1]; color: root.dim; Layout.fillWidth: true; wrapMode: Text.Wrap }
                        }
                    }
                }
            }
            Group { text: "Where things are now" }
            Card {
                Repeater {
                    model: [["Start menu or Launchpad", "Apps, the grid in the dock"], ["Shut down, sleep or log out", "The logo at the top left"], ["Action Center or Control Center", "The two switches at the top right"], ["Control Panel or System Settings", "Settings, in the dock"], ["Microsoft Store or App Store", "Discover, the blue bag in the dock"],
                            ["Explorer or Finder", "Dolphin, the folder in the dock"], ["Task Manager or Activity Monitor", "System Monitor"], ["Downloading a setup.exe", "First look in Discover: apps from there update themselves and are checked. A downloaded .deb file opens with a double click"],
                            ["Word, Excel, PowerPoint", "LibreOffice Writer, Calc and Impress open the same files"]]
                    ColumnLayout {
                        required property var modelData
                        required property int index
                        spacing: 0
                        Line { visible: parent.index > 0 }
                        RowLayout {
                            Layout.margins: 11; Layout.leftMargin: 16; spacing: 16
                            QQC.Label { text: modelData[0]; font.weight: Font.DemiBold; Layout.preferredWidth: 190; wrapMode: Text.Wrap }
                            QQC.Label { text: modelData[1]; color: root.dim; Layout.fillWidth: true; wrapMode: Text.Wrap }
                        }
                    }
                }
            }
        }
    }
    Component {
        id: aboutPage
        ColumnLayout {
            spacing: 12
            RowLayout {
                spacing: 18; Layout.bottomMargin: 8
                Kirigami.Icon { source: "ar-os-logo"; implicitWidth: 84; implicitHeight: 84 }
                ColumnLayout { spacing: 2; Heading { text: root.center.system.os } QQC.Label { text: "Made by AR. Based on Debian 13 “Trixie”."; color: root.dim; font.pixelSize: 15 } }
            }
            Card {
                Repeater {
                    model: [["Processor", root.center.system.cpu], ["Memory", root.center.system.ram], ["Storage", root.center.system.disk], ["Kernel", root.center.system.kernel]]
                    ColumnLayout {
                        required property var modelData
                        required property int index
                        spacing: 0
                        Line { visible: parent.index > 0 }
                        RowLayout { Layout.margins: 12; Layout.leftMargin: 16; QQC.Label { text: modelData[0]; font.weight: Font.DemiBold; Layout.preferredWidth: 130 } QQC.Label { text: modelData[1]; color: root.dim; Layout.fillWidth: true; elide: Text.ElideRight } }
                    }
                }
            }
            Lead { Layout.topMargin: 6; text: "AR OS is free software under the GNU GPL, version 3 or later. It stands on the work of Debian, KDE, GNU, the Linux kernel and thousands of volunteers. AR OS is an independent project and is not endorsed by Debian or KDE." }
            RowLayout {
                spacing: 8
                QQC.Button { text: "About the maker"; onClicked: root.center.open("maker") }
                QQC.Button { text: "Website"; onClicked: root.center.open("website") }
                QQC.Button { text: "Credits and licences"; onClicked: root.center.open("credits") }
                QQC.Button { text: "Source code"; onClicked: root.center.open("source") }
                QQC.Button { text: "Get help"; onClicked: root.center.open("help") }
            }
        }
    }

    // ---- frame ------------------------------------------------------------------
    RowLayout {
        anchors.fill: parent
        spacing: 0
        Rectangle {
            Layout.fillHeight: true
            implicitWidth: 216
            color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.textColor, 0.03))
            ListView {
                id: nav
                anchors { fill: parent; margins: 10 }
                model: root.pages
                spacing: 3
                interactive: contentHeight > height
                keyNavigationEnabled: true
                activeFocusOnTab: true
                currentIndex: root.pages.findIndex(p => p.id === root.page)
                onCurrentIndexChanged: if (activeFocus && currentIndex >= 0) root.page = root.pages[currentIndex].id
                delegate: QQC.AbstractButton {
                    id: item
                    required property var modelData
                    readonly property bool here: root.page === modelData.id
                    width: ListView.view.width
                    implicitHeight: 40
                    hoverEnabled: true
                    text: modelData.name
                    onClicked: root.page = modelData.id
                    background: Rectangle { radius: 9; color: item.here ? Kirigami.Theme.highlightColor : item.hovered ? root.faint : "transparent"; border { width: item.visualFocus ? 2 : 0; color: Kirigami.Theme.focusColor } }
                    leftPadding: 10; rightPadding: 10
                    contentItem: RowLayout {
                        spacing: 10
                        Kirigami.Icon { source: item.modelData.icon; implicitWidth: 22; implicitHeight: 22 }
                        QQC.Label { text: item.text; Layout.fillWidth: true; elide: Text.ElideRight; font.weight: item.here ? Font.DemiBold : Font.Normal; color: item.here ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor }
                    }
                }
            }
        }
        Rectangle { Layout.fillHeight: true; implicitWidth: 1; color: root.faint }
        ColumnLayout {
            spacing: 0
            QQC.ScrollView {
                id: scroll
                Layout.fillWidth: true; Layout.fillHeight: true
                contentWidth: availableWidth
                Loader {
                    id: loader
                    x: 28; y: 24
                    width: scroll.availableWidth - 56
                    sourceComponent: ({ welcome: welcomePage, look: lookPage, extras: extrasPage, performance: performancePage, protection: protectionPage, tips: tipsPage, about: aboutPage })[root.page] || welcomePage
                    onLoaded: { scroll.QQC.ScrollBar.vertical.position = 0; appear.restart() }
                    NumberAnimation { id: appear; target: loader; property: "opacity"; from: 0; to: 1; duration: Kirigami.Units.shortDuration; easing.type: Easing.OutCubic }
                }
                contentHeight: loader.height + 48
            }
            Rectangle {
                Layout.fillWidth: true
                visible: root.center.busy !== "" || root.note !== ""
                implicitHeight: 52
                color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.textColor, 0.04))
                Rectangle { width: parent.width; height: 1; color: root.faint }
                RowLayout {
                    anchors { fill: parent; leftMargin: 28; rightMargin: 28 }
                    spacing: 14
                    Kirigami.Icon { visible: root.center.busy === ""; source: root.noteOk ? "emblem-success" : "emblem-warning"; implicitWidth: 20; implicitHeight: 20 }
                    QQC.ProgressBar { id: bar; visible: root.center.busy !== ""; from: 0; to: 100; indeterminate: true; Layout.preferredWidth: 200 }
                    QQC.Label { id: barText; visible: root.center.busy !== ""; text: "Working…"; elide: Text.ElideRight; Layout.fillWidth: true }
                    QQC.Label { visible: root.center.busy === ""; text: root.note; elide: Text.ElideRight; Layout.fillWidth: true }
                }
            }
        }
    }
}
