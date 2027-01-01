// SPDX-License-Identifier: GPL-3.0-or-later
// Settings: a sidebar with pages. Every page is a file in pages/, made of the pieces in kit/.
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Dialogs as Dialogs
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "kit"

QQC.ApplicationWindow {
    id: root
    required property var center
    property string startPage: "look"
    property string page: startPage
    property string note: ""
    property bool noteOk: true
    property string doing: ""
    property real percent: -1

    width: 900; height: 680
    minimumWidth: 680; minimumHeight: 480
    visible: true
    title: qsTr("Settings")
    color: Kirigami.Theme.backgroundColor

    // An empty id leaves room between groups. The words are what the search finds besides the name.
    readonly property var pages: [
        { id: "wifi", name: qsTr("Wi-Fi and network"), icon: "preferences-system-network", words: [qsTr("Internet"), qsTr("Airplane mode"), "VPN", "DNS", qsTr("Password"), qsTr("Hotspot")] },
        { id: "bluetooth", name: "Bluetooth", icon: "preferences-system-bluetooth", words: [qsTr("Headphones"), qsTr("Controller")] },
        { id: "sound", name: qsTr("Sound"), icon: "preferences-desktop-sound", words: [qsTr("Volume"), qsTr("Microphone"), qsTr("Speakers")] },
        { id: "screens", name: qsTr("Displays"), icon: "preferences-desktop-display", words: [qsTr("Brightness"), qsTr("Resolution"), qsTr("Night Light"), qsTr("Refresh rate"), qsTr("Size of everything")] },
        { id: "" },
        { id: "general", name: qsTr("General"), icon: "preferences-system-session-services", words: [qsTr("Language and region"), qsTr("Date and time"), qsTr("Users"), qsTr("Printers"), qsTr("Default apps"), qsTr("Start with the computer"), qsTr("Backups"), qsTr("Disks"), qsTr("Advanced settings")] },
        { id: "updates", name: qsTr("Updates"), icon: "ar-page-update", words: [qsTr("Version"), qsTr("What's new")] },
        { id: "check", name: qsTr("Check my computer"), icon: "ar-page-check", words: [qsTr("Drivers"), qsTr("Problem"), qsTr("Report"), qsTr("Get help")] },
        { id: "" },
        { id: "look", name: qsTr("Appearance"), icon: "ar-page-look", words: [qsTr("Dark"), qsTr("Light"), qsTr("Glass"), qsTr("Accent colour"), qsTr("Text size"), qsTr("Window buttons"), qsTr("Animations"), qsTr("Desktop layout"), qsTr("Fonts"), qsTr("Icons")] },
        { id: "wallpaper", name: qsTr("Wallpaper"), icon: "preferences-desktop-wallpaper", words: [qsTr("Background"), qsTr("Your own picture")] },
        { id: "dock", name: qsTr("Desktop and dock"), icon: "ar-page-dock", words: [qsTr("Hot corners"), qsTr("Clock"), qsTr("Taskbar"), qsTr("Widgets on the desktop"), qsTr("Show seconds"), qsTr("Spaces (virtual desktops)")] },
        { id: "notifications", name: qsTr("Notifications"), icon: "preferences-desktop-notification-bell", words: [qsTr("Do Not Disturb")] },
        { id: "" },
        { id: "power", name: qsTr("Battery and energy"), icon: "preferences-system-power-management", words: [qsTr("Go to sleep"), qsTr("When I close the lid"), qsTr("Turn the screen off")] },
        { id: "lock", name: qsTr("Lock screen and login"), icon: "preferences-desktop-user-password", words: [qsTr("Password"), qsTr("Fingerprint")] },
        { id: "keyboard", name: qsTr("Keyboard"), icon: "preferences-desktop-keyboard", words: [qsTr("Layouts"), qsTr("All shortcuts"), qsTr("Mac keyboard shortcuts")] },
        { id: "mouse", name: qsTr("Mouse and touchpad"), icon: "preferences-desktop-mouse", words: [qsTr("Natural scrolling"), qsTr("Tap to click"), qsTr("Pointer speed"), qsTr("Scrolling speed")] },
        { id: "access", name: qsTr("Accessibility"), icon: "ar-page-access", words: [qsTr("Zoom"), qsTr("Screen reader"), qsTr("Pointer size")] },
        { id: "" },
        { id: "extras", name: qsTr("Apps and extras"), icon: "ar-page-extras", words: ["Steam", "Wine", "NVIDIA", "Office", "LibreOffice", qsTr("Games"), "Windows", qsTr("Drivers")] },
        { id: "performance", name: qsTr("Performance"), icon: "ar-page-speed", words: [qsTr("Game mode"), qsTr("Light"), qsTr("Full effects")] },
        { id: "protection", name: qsTr("Privacy and protection"), icon: "preferences-security", words: [qsTr("Firewall"), qsTr("Disk encryption"), "Secure Boot", qsTr("Phone connection"), qsTr("Recently opened files")] },
        { id: "" },
        { id: "tips", name: qsTr("Tips"), icon: "ar-page-tips", words: [qsTr("All shortcuts")] },
        { id: "about", name: qsTr("About"), icon: "ar-page-about", words: [qsTr("Version"), qsTr("Processor"), qsTr("Memory"), qsTr("Storage")] }
    ]
    readonly property var extra: ["welcome"]
    readonly property color line: Qt.alpha(Kirigami.Theme.textColor, 0.1)
    readonly property var found: {
        const q = search.text.trim().toLowerCase()
        if (q === "") return pages
        const out = []
        pages.forEach(p => { if (p.id === "") return; const hit = p.name.toLowerCase().includes(q) ? "" : p.words.find(w => w.toLowerCase().includes(q)); if (hit !== undefined) out.push({ id: p.id, name: p.name, icon: p.icon, hit: hit }) })
        return out
    }
    onPageChanged: show()
    Component.onCompleted: { center.load("me"); show() }
    function show() { loader.setSource("pages/" + (pages.some(p => p.id !== "" && p.id === page) || extra.includes(page) ? page : "look") + ".qml", { center: center, app: root, width: Qt.binding(() => loader.width) }) }

    // --- questions the pages ask ---
    property var then: null
    function sure(title, text, act) { ask.title_ = title; ask.text_ = text; then = act; ask.open() }
    function pickPicture(act) { then = act; files.open() }
    function pickColour(now, act) { then = act; colours.selectedColor = (now ?? "").startsWith("#") ? now : Kirigami.Theme.highlightColor; colours.open() }
    Dialogs.FileDialog { id: files; nameFilters: [qsTr("Pictures") + " (*.jpg *.jpeg *.png *.webp *.avif)"]; onAccepted: root.then(decodeURIComponent(selectedFile.toString().replace("file://", ""))) }
    Dialogs.ColorDialog { id: colours; onAccepted: root.then(selectedColor.toString()) }
    QQC.Popup {
        id: ask
        property string title_
        property string text_
        anchors.centerIn: parent; modal: true; width: 380; padding: 20; focus: true
        background: Rectangle { radius: 14; color: Kirigami.Theme.backgroundColor; border { width: 1; color: root.line } }
        contentItem: ColumnLayout {
            spacing: 8
            Text { text: ask.title_; Layout.fillWidth: true; wrapMode: Text.Wrap; color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 16; weight: Font.DemiBold } }
            Text { text: ask.text_; Layout.fillWidth: true; wrapMode: Text.Wrap; color: Qt.alpha(Kirigami.Theme.textColor, 0.7); font: Kirigami.Theme.defaultFont }
            RowLayout { Layout.topMargin: 10; spacing: 8; Item { Layout.fillWidth: true } Push { text: qsTr("Cancel"); onClicked: ask.close() } Push { main: true; text: qsTr("Change"); onClicked: { ask.close(); root.then() } } }
        }
    }

    Connections {
        target: root.center
        function onFinished(ok, text) { root.note = text; root.noteOk = ok; root.percent = -1; root.doing = ""; noteTimer.restart() }
        function onProgress(pct, text) { root.percent = pct; root.doing = text }
    }
    Timer { id: noteTimer; interval: 7000; onTriggered: root.note = "" }
    Shortcut { sequences: [StandardKey.Find]; onActivated: search.forceActiveFocus() }
    Shortcut { sequences: [StandardKey.Close, StandardKey.Quit]; onActivated: root.close() }

    Rectangle {
        id: side
        width: 224; height: parent.height
        color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.textColor, 0.035))
        Rectangle { anchors.right: parent.right; width: 1; height: parent.height; color: root.line }
        Field { id: search; x: 12; y: 10; width: parent.width - 24; leftPadding: 27; hint: qsTr("Search"); Keys.onEscapePressed: clear(); Keys.onDownPressed: nav.forceActiveFocus(); onAccepted: if (root.found.length) root.page = root.found[0].id
            Kirigami.Icon { x: 8; anchors.verticalCenter: parent.verticalCenter; width: 14; height: 14; roundToIconSize: false; source: "edit-find-symbolic"; isMask: true; color: Qt.alpha(Kirigami.Theme.textColor, 0.55) }
            Component.onCompleted: children.forEach(c => { if (c.text === hint) c.x = 27 }) }
        ListView {
            id: nav
            anchors { fill: parent; topMargin: 48; leftMargin: 10; rightMargin: 10; bottomMargin: 6 }
            clip: true; model: root.found; activeFocusOnTab: true; highlightFollowsCurrentItem: false; boundsBehavior: Flickable.StopAtBounds
            currentIndex: root.found.findIndex(p => p.id !== "" && p.id === root.page)
            Component.onCompleted: Qt.callLater(() => { if (currentIndex >= 0) positionViewAtIndex(currentIndex, ListView.Contain); if (currentIndex < 12) positionViewAtBeginning() })
            Keys.onUpPressed: move(-1)
            Keys.onDownPressed: move(1)
            function move(by) { let i = currentIndex + by; while (i >= 0 && i < root.found.length && root.found[i].id === "") i += by; if (i >= 0 && i < root.found.length) { root.page = root.found[i].id; positionViewAtIndex(i, ListView.Contain) } }
            QQC.ScrollBar.vertical: QQC.ScrollBar { policy: nav.contentHeight > nav.height ? QQC.ScrollBar.AsNeeded : QQC.ScrollBar.AlwaysOff }
            header: Entry {
                readonly property var me: root.center.data.me
                visible: search.text === ""; width: nav.width; implicitHeight: visible ? 54 : 0; go: true; strong: true
                title: me.name ?? ""; icon: me.face || "preferences-system-users"; iconSize: 32; pad: 6
                onClicked: root.center.kcm("kcm_users")
            }
            delegate: Item {
                id: item
                required property var modelData
                readonly property bool gap: modelData.id === ""
                readonly property bool here: !gap && root.page === modelData.id
                width: nav.width; height: gap ? 12 : modelData.hit ? 42 : 30
                Accessible.role: Accessible.ListItem; Accessible.name: modelData.name ?? ""; Accessible.selected: here
                Rectangle { anchors.fill: parent; visible: !item.gap; radius: 7; color: item.here ? Kirigami.Theme.highlightColor : over.hovered ? Qt.alpha(Kirigami.Theme.textColor, 0.055) : "transparent" }
                HoverHandler { id: over }
                TapHandler { enabled: !item.gap; onTapped: root.page = item.modelData.id }
                Kirigami.Icon { visible: !item.gap; x: 6; anchors.verticalCenter: parent.verticalCenter; width: 22; height: 22; roundToIconSize: false; source: item.modelData.icon ?? "" }
                Column {
                    visible: !item.gap; anchors { left: parent.left; right: parent.right; leftMargin: 35; rightMargin: 6; verticalCenter: parent.verticalCenter }
                    Text { width: parent.width; elide: Text.ElideRight; text: item.modelData.name ?? ""; color: item.here ? "white" : Kirigami.Theme.textColor; font: Kirigami.Theme.defaultFont }
                    Text { width: parent.width; elide: Text.ElideRight; visible: text !== ""; text: item.modelData.hit ?? ""; color: item.here ? Qt.rgba(1, 1, 1, 0.8) : Qt.alpha(Kirigami.Theme.textColor, 0.55); font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize - 1 } }
                }
            }
        }
    }
    QQC.ScrollView {
        id: scroll
        anchors { left: side.right; right: parent.right; top: parent.top; bottom: foot.top }
        contentWidth: availableWidth
        contentHeight: loader.height + 44
        Loader {
            id: loader
            width: Math.min(660, scroll.availableWidth - 48); x: Math.round((scroll.availableWidth - width) / 2); y: 20
            onLoaded: { scroll.QQC.ScrollBar.vertical.position = 0; if (Kirigami.Units.shortDuration > 0) appear.restart() }
            NumberAnimation { id: appear; target: loader; property: "opacity"; from: 0; to: 1; duration: Kirigami.Units.shortDuration; easing.type: Easing.OutCubic }
        }
    }
    Rectangle {
        id: foot
        readonly property bool busy: root.center.busy !== "" && root.center.busy !== "update"
        anchors { left: side.right; right: parent.right; bottom: parent.bottom }
        height: busy || root.note !== "" ? 46 : 0; visible: height > 0; clip: true
        color: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.textColor, 0.04))
        Rectangle { width: parent.width; height: 1; color: root.line }
        RowLayout {
            anchors { fill: parent; leftMargin: 24; rightMargin: 24 }
            spacing: 12
            Dot { visible: !foot.busy; how: root.noteOk ? "good" : "warn" }
            QQC.BusyIndicator { visible: foot.busy && root.percent < 0; running: visible; implicitWidth: 22; implicitHeight: 22 }
            Rectangle { visible: foot.busy && root.percent >= 0; implicitWidth: 180; implicitHeight: 6; radius: 3; color: root.line; Rectangle { height: 6; radius: 3; color: Kirigami.Theme.highlightColor; width: Math.max(6, parent.width * root.percent / 100) } }
            Text { text: foot.busy ? root.doing || qsTr("Working…") : root.note; textFormat: Text.PlainText; elide: Text.ElideRight; Layout.fillWidth: true; color: Kirigami.Theme.textColor; font: Kirigami.Theme.defaultFont }
        }
    }
}
