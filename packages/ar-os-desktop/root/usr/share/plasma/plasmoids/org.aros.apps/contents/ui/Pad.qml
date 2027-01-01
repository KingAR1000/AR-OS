// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami
import org.kde.kitemmodels as KItemModels
import org.kde.plasma.extras as PlasmaExtras
import org.kde.plasma.private.kicker as Kicker
import "file:///usr/share/ar-os/words.js" as Words

Kicker.DashboardWindow {
    id: pad
    required property var source
    property var model: null
    property var all: []
    readonly property var found: {
        const q = search.text.trim().toLowerCase()
        if (q === "") return all
        const starts = all.filter(a => a.name.toLowerCase().startsWith(q))
        return starts.concat(all.filter(a => !starts.includes(a) && a.words.includes(q)))
    }
    property int current: -1

    // Seven across on a wide screen, as many rows as fit. Names stay readable on small screens.
    readonly property int columns: width > height ? 7 : 5
    readonly property int rows: height < 820 ? 4 : 5
    readonly property real cellWidth: Math.min(width * 0.84 / columns, 230)
    readonly property real cellHeight: (height - 210) / rows
    readonly property int iconSize: Math.max(48, Math.min(cellHeight - 58, cellWidth * 0.62, 112))
    readonly property int perPage: columns * rows
    readonly property int pageCount: Math.max(1, Math.ceil(found.length / perPage))
    readonly property bool still: Kirigami.Units.longDuration <= 1

    keyEventProxy: search
    // The lighter performance profiles shorten animations and switch blur off. Without blur, windows would shine through.
    readonly property bool blurred: Kirigami.Units.longDuration >= 150
    backgroundColor: blurred ? Qt.rgba(0.05, 0.05, 0.07, 0.55) : Qt.rgba(0.14, 0.145, 0.165, 0.98)

    function load() {
        if (!model) {
            for (let i = 0; i < source.count; ++i) {
                const m = source.modelForRow(i)
                if (m && m.description === "KICKER_ALL_MODEL") { model = m; break }
            }
        }
        if (!model) return
        const role = n => model.KItemModels.KRoleNames.role(n), list = []
        const about = role("description"), id = role("favoriteId")
        for (let i = 0; i < model.count; ++i) {
            const at = model.index(i, 0), name = model.data(at, Qt.DisplayRole)
            if (!name) continue
            list.push({ row: i, name: name, icon: model.data(at, Qt.DecorationRole),
                        words: [name, model.data(at, about), model.data(at, id)].join(" ").toLowerCase() })
        }
        all = list
    }
    function open(app) { if (app) { pad.toggle(); model.trigger(app.row, "", null) } }
    function move(by) {
        if (found.length === 0) return
        current = Math.max(0, Math.min(found.length - 1, current < 0 ? 0 : current + by))
        pages.currentIndex = Math.floor(current / perPage)
    }

    onKeyEscapePressed: search.text !== "" ? search.clear() : pad.toggle()
    onVisibleChanged: {
        search.clear(); current = -1
        if (visible) {
            if (source.count === 0) source.refresh()
            load(); pages.positionViewAtBeginning(); pages.currentIndex = 0
            search.forceActiveFocus()
            if (!still) arrive.restart()
        }
    }

    mainItem: Item {
        id: screen
        anchors.fill: parent
        transformOrigin: Item.Center
        Connections { target: pad.source; function onRefreshed() { pad.model = null; if (pad.visible) Qt.callLater(pad.load) } }
        ParallelAnimation {
            id: arrive
            NumberAnimation { target: screen; property: "opacity"; from: 0; to: 1; duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic }
            NumberAnimation { target: screen; property: "scale"; from: 1.06; to: 1; duration: Kirigami.Units.longDuration * 1.3; easing.type: Easing.OutCubic }
        }
        MouseArea {
            anchors.fill: parent
            onClicked: pad.toggle()
            property real wheel: 0
            onWheel: event => {     // one flick turns one page
                wheel += event.angleDelta.x || event.angleDelta.y
                if (Math.abs(wheel) >= 120 && !pause.running) {
                    pages.currentIndex = Math.max(0, Math.min(pad.pageCount - 1, pages.currentIndex + (wheel < 0 ? 1 : -1)))
                    wheel = 0; pause.restart()
                }
            }
            Timer { id: pause; interval: 260; onTriggered: parent.wheel = 0 }
        }
        Rectangle {
            id: field
            anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 44 }
            width: 260; height: 34; radius: 9
            color: Qt.rgba(1, 1, 1, 0.13); border { width: 1; color: Qt.rgba(1, 1, 1, 0.22) }
            Kirigami.Icon { id: glass; x: 9; anchors.verticalCenter: parent.verticalCenter; source: "search"; width: 16; height: 16; color: "white"; isMask: true; opacity: 0.8 }
            TextInput {
                id: search
                anchors { left: glass.right; leftMargin: 7; right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter }
                color: "white"; selectionColor: Kirigami.Theme.highlightColor; clip: true
                font { family: Kirigami.Theme.defaultFont.family; pixelSize: 15 }
                Accessible.role: Accessible.EditableText
                Accessible.name: Words.t("Search apps")
                onTextChanged: { pad.current = text.trim() === "" ? -1 : 0; pages.currentIndex = 0 }
                Text { anchors.fill: parent; visible: parent.text === ""; text: Words.t("Search"); color: "white"; opacity: 0.6; font: parent.font }
                Keys.onPressed: event => {
                    const step = ({ [Qt.Key_Left]: search.text === "" || pad.current >= 0 ? -1 : 0, [Qt.Key_Right]: 1, [Qt.Key_Up]: -pad.columns, [Qt.Key_Down]: pad.current < 0 ? 0 : pad.columns,
                                    [Qt.Key_PageUp]: -pad.perPage, [Qt.Key_PageDown]: pad.perPage, [Qt.Key_Tab]: 1, [Qt.Key_Backtab]: -1 })[event.key]
                    if (step !== undefined) { pad.move(step); event.accepted = true }
                    else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) { pad.open(pad.found[Math.max(0, pad.current)]); event.accepted = true }
                }
            }
        }
        ListView {
            id: pages
            anchors { top: field.bottom; topMargin: 34; left: parent.left; right: parent.right; bottom: dots.top; bottomMargin: 10 }
            orientation: ListView.Horizontal
            snapMode: ListView.SnapOneItem
            highlightRangeMode: ListView.StrictlyEnforceRange
            highlightMoveDuration: Kirigami.Units.longDuration * 1.4
            boundsBehavior: Flickable.StopAtBounds
            cacheBuffer: pad.still ? 0 : width
            model: pad.pageCount
            delegate: Item {
                id: page
                required property int index
                width: pages.width; height: pages.height
                MouseArea { anchors.fill: parent; onClicked: pad.toggle() }
                Grid {
                    anchors.horizontalCenter: parent.horizontalCenter
                    columns: pad.columns
                    Repeater {
                        model: pad.found.slice(page.index * pad.perPage, (page.index + 1) * pad.perPage)
                        QQC.AbstractButton {
                            id: app
                            required property var modelData
                            required property int index
                            readonly property bool chosen: pad.current === page.index * pad.perPage + index
                            width: pad.cellWidth; height: pad.cellHeight
                            text: modelData.name
                            hoverEnabled: false
                            focusPolicy: Qt.NoFocus
                            onClicked: pad.open(modelData)
                            contentItem: Item {
                                Rectangle {
                                    visible: app.chosen
                                    anchors { fill: column; margins: -8 }
                                    radius: 16; color: Qt.rgba(1, 1, 1, 0.16)
                                }
                                Column {
                                    id: column
                                    anchors.centerIn: parent
                                    width: Math.max(pad.iconSize, Math.min(label.implicitWidth, pad.cellWidth - 24))
                                    spacing: 6
                                    Kirigami.Icon { source: app.modelData.icon; width: pad.iconSize; height: width; roundToIconSize: false; anchors.horizontalCenter: parent.horizontalCenter; opacity: app.down ? 0.6 : 1 }
                                    Text {
                                        id: label
                                        text: app.modelData.name; textFormat: Text.PlainText; color: "white"; width: parent.width
                                        horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight
                                        font { family: Kirigami.Theme.defaultFont.family; pixelSize: 14; weight: Font.Medium }
                                    }
                                }
                            }
                            TapHandler { acceptedButtons: Qt.RightButton; onTapped: menu.show(app, app.modelData) }
                        }
                    }
                }
            }
        }
        Text { visible: pad.found.length === 0; anchors.centerIn: parent; text: Words.t("No app found"); color: "white"; opacity: 0.75; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 20 } }
        Row {
            id: dots
            anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 40 }
            height: 20
            visible: pad.pageCount > 1
            Repeater {
                model: pad.pageCount
                MouseArea {
                    required property int index
                    width: 20; height: 20
                    onClicked: pages.currentIndex = index
                    Rectangle { anchors.centerIn: parent; width: 8; height: 8; radius: 4; color: "white"; opacity: parent.index === pages.currentIndex ? 1 : 0.35 }
                }
            }
        }
        PlasmaExtras.Menu {
            id: menu
            property var app: null
            function show(item, which) {
                app = which
                const at = pad.model.index(which.row, 0)
                actions.model = Array.from(pad.model.data(at, pad.model.KItemModels.KRoleNames.role("actionList")) || [])
                visualParent = item
                openRelative()
            }
            placement: PlasmaExtras.Menu.BottomPosedLeftAlignedPopup
        }
        Instantiator {
            id: actions
            model: []
            delegate: PlasmaExtras.MenuItem {
                required property var modelData
                text: modelData.text ?? ""
                icon: modelData.icon ?? null
                separator: modelData.type === "separator"
                section: modelData.type === "title"
                onClicked: if (pad.model.trigger(menu.app.row, modelData.actionId, modelData.actionArgument)) pad.toggle()
            }
            onObjectAdded: (i, o) => menu.addMenuItem(o)
            onObjectRemoved: (i, o) => menu.removeMenuItem(o)
        }
    }
}
