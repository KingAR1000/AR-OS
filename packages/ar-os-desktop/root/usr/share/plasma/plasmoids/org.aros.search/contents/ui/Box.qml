// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Window
import org.kde.kirigami as Kirigami
import org.kde.kwindowsystem as KWin
import org.kde.milou as Milou
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import "file:///usr/share/ar-os/words.js" as Words

PlasmaCore.Dialog {
    id: box
    location: PlasmaCore.Types.Floating
    type: PlasmaCore.Dialog.PopupMenu
    flags: Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint
    hideOnWindowDeactivate: true
    visible: false

    function toggle() {
        if (visible) { visible = false; return }
        input.clear()
        place()
        visible = true
        place()
        raise(); requestActivate()
        if (KWin.KWindowSystem.isPlatformX11) KWin.KX11Extras.forceActiveWindow(box)   // X11 keeps the keyboard at the window in use
        input.forceActiveFocus()
    }
    function place() {
        x = Screen.virtualX + Math.round((Screen.width - width) / 2)
        y = Screen.virtualY + Math.round(Screen.height * 0.22)
    }
    onWidthChanged: place()
    onVisibleChanged: if (!visible) input.clear()

    mainItem: Item {
        id: body
        readonly property int wide: Math.min(640, Screen.width - 80)
        readonly property bool open: input.text.trim() !== ""
        readonly property color ink: Kirigami.Theme.textColor
        width: wide
        height: 46 + (open ? 7 + (list.count > 0 ? Math.min(list.contentHeight, Screen.height * 0.5) : 48) : 0)
        Keys.onEscapePressed: input.text !== "" ? input.clear() : box.visible = false

        Kirigami.Icon { id: glass; x: 8; y: 11; width: 24; height: 24; source: "search-symbolic"; isMask: true; color: body.ink; opacity: 0.6 }
        TextInput {
            id: input
            anchors { left: glass.right; leftMargin: 11; right: parent.right; rightMargin: 12 }
            y: Math.round((46 - height) / 2)
            color: body.ink; selectionColor: Kirigami.Theme.highlightColor; selectedTextColor: Kirigami.Theme.highlightedTextColor
            clip: true; focus: true
            font { family: Kirigami.Theme.defaultFont.family; pixelSize: 23 }
            Accessible.role: Accessible.EditableText
            Accessible.name: Words.t("Search")
            Text { visible: parent.text === ""; text: Words.t("Search"); color: body.ink; opacity: 0.4; font: parent.font }
            Keys.onDownPressed: list.step(1)
            Keys.onUpPressed: list.step(-1)
            Keys.onTabPressed: list.step(1)
            Keys.onBacktabPressed: list.step(-1)
            Keys.onReturnPressed: list.start(list.currentIndex)
            Keys.onEnterPressed: list.start(list.currentIndex)
        }
        Rectangle { visible: body.open; y: 47; width: parent.width; height: 1; color: body.ink; opacity: 0.12 }
        ListView {
            id: list
            visible: body.open
            anchors { left: parent.left; right: parent.right; top: parent.top; topMargin: 53; bottom: parent.bottom }
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            highlightMoveDuration: 0
            keyNavigationWraps: true
            property bool chosen: false         // the person moved the selection; until then the best result stays selected
            onCurrentIndexChanged: if (!chosen && currentIndex !== 0) Qt.callLater(() => { if (!list.chosen) list.currentIndex = 0 })
            function step(by) { chosen = true; if (by > 0) incrementCurrentIndex(); else decrementCurrentIndex() }
            property bool waiting: false        // Enter was pressed before the first result came
            function start(row) {
                if (count === 0) { if (found.querying) waiting = true; else software.look(); return }
                waiting = false
                if (found.run(found.index(Math.max(0, row), 0))) box.visible = false
            }
            model: Milou.ResultsModel {
                id: found
                limit: 12
                queryString: body.open ? input.text.trim() : ""
                onQueryStringChanged: { list.waiting = false; list.chosen = false; list.currentIndex = 0 }
                onModelReset: list.currentIndex = 0
                onRowsInserted: if (list.waiting) Qt.callLater(() => { if (list.waiting) list.start(0) })
                onQueryStringChangeRequested: (text, at) => { input.text = text; input.cursorPosition = at }
            }
            section { property: "category"; delegate: Text { required property string section; leftPadding: 10; topPadding: 6; bottomPadding: 3; text: section; textFormat: Text.PlainText; color: body.ink; opacity: 0.55; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 11; weight: Font.DemiBold } } }
            delegate: MouseArea {
                id: row
                required property var model
                required property int index
                readonly property bool here: ListView.isCurrentItem
                readonly property color text: here ? Kirigami.Theme.highlightedTextColor : body.ink
                width: ListView.view.width; height: 40
                hoverEnabled: true
                property point last: Qt.point(-1, -1)
                onPositionChanged: mouse => {   // only when the mouse moves, not when results appear under it
                    const at = mapToGlobal(mouse.x, mouse.y)
                    if (last.x >= 0 && (at.x !== last.x || at.y !== last.y)) { list.chosen = true; list.currentIndex = index }
                    last = at
                }
                onClicked: list.start(index)
                Accessible.role: Accessible.ListItem
                Accessible.name: title.text
                Rectangle { anchors.fill: parent; radius: 8; visible: row.here; color: Kirigami.Theme.highlightColor }
                Kirigami.Icon { id: icon; x: 9; anchors.verticalCenter: parent.verticalCenter; width: 28; height: 28; source: row.model.decoration; animated: false }
                Text { id: title; anchors { left: icon.right; leftMargin: 10; verticalCenter: parent.verticalCenter } width: Math.min(implicitWidth, row.width - 60); text: row.model.display ?? ""; textFormat: Text.PlainText; elide: Text.ElideRight; color: row.text; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 15 } }
                Text { anchors { left: title.right; leftMargin: 10; right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } text: (row.model.subtext ?? "").replace(/<[^>]*>/g, ""); textFormat: Text.PlainText; elide: Text.ElideMiddle; color: row.text; opacity: 0.65; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 12 } }
            }
        }
        MouseArea {
            id: software
            visible: body.open && list.count === 0 && !found.querying
            anchors { left: parent.left; right: parent.right; top: parent.top; topMargin: 55 }
            height: 40
            function look() { shell.connectSource("setsid -f plasma-discover --search '" + input.text.trim().replace(/[^\p{L}\p{N} ._+-]/gu, "") + "' >/dev/null 2>&1"); box.visible = false }
            onClicked: look()
            Rectangle { anchors.fill: parent; radius: 8; color: Kirigami.Theme.highlightColor }
            Kirigami.Icon { id: bag; x: 9; anchors.verticalCenter: parent.verticalCenter; width: 28; height: 28; source: "plasmadiscover" }
            Text { anchors { left: bag.right; leftMargin: 10; right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } text: Words.t("Nothing here. Look for “%1” in Software", input.text.trim()); textFormat: Text.PlainText; elide: Text.ElideRight; color: Kirigami.Theme.highlightedTextColor; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 15 } }
        }
        P5Support.DataSource { id: shell; engine: "executable"; onNewData: source => disconnectSource(source) }
    }
}
