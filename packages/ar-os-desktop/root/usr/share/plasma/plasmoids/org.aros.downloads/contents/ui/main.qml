// SPDX-License-Identifier: GPL-3.0-or-later
// The Downloads folder in the dock. The folder is read only while it is open.
import QtCore
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import "file:///usr/share/ar-os/words.js" as Words

PlasmoidItem {
    id: root
    Plasmoid.icon: "folder-download"
    toolTipMainText: Words.t("Downloads")
    toolTipSubText: ""
    switchWidth: Kirigami.Units.gridUnit * 10
    switchHeight: Kirigami.Units.gridUnit * 10
    readonly property url folder: StandardPaths.writableLocation(StandardPaths.DownloadLocation)

    function open(what) { Qt.openUrlExternally(what); root.expanded = false }

    compactRepresentation: MouseArea {
        id: button
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.role: Accessible.Button
        Accessible.name: Words.t("Downloads")
        property bool was: false
        onPressed: was = root.expanded
        onClicked: root.expanded = !was
        Keys.onReturnPressed: root.expanded = !root.expanded
        Kirigami.Icon { anchors.fill: parent; source: "folder-download"; active: button.containsMouse; roundToIconSize: false }
    }
    fullRepresentation: Item {
        readonly property int rows: files.item ? Math.min(3, Math.max(1, Math.ceil(files.item.count / 4))) : 1
        Layout.preferredWidth: 4 * 104 + 8; Layout.minimumWidth: Layout.preferredWidth; Layout.maximumWidth: Layout.preferredWidth
        Layout.preferredHeight: rows * 112 + 46; Layout.minimumHeight: Layout.preferredHeight; Layout.maximumHeight: Layout.preferredHeight
        Loader { id: files; anchors.fill: parent; active: root.expanded; source: "Files.qml"; onLoaded: item.host = root }
    }
}
