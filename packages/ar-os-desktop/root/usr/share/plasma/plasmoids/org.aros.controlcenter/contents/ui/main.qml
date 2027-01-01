// SPDX-License-Identifier: GPL-3.0-or-later
// Quick switches in one panel. Everything is created only while the panel is open.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import "file:///usr/share/ar-os/words.js" as Words

PlasmoidItem {
    id: root
    Plasmoid.icon: "ar-controls-symbolic"
    toolTipMainText: Words.t("Control Center")
    toolTipSubText: ""
    switchWidth: Kirigami.Units.gridUnit * 10
    switchHeight: Kirigami.Units.gridUnit * 10
    hideOnWindowDeactivate: true
    fullRepresentation: Item {
        Layout.preferredWidth: 330; Layout.minimumWidth: 330; Layout.maximumWidth: 330
        Layout.preferredHeight: panel.item ? panel.item.implicitHeight : 380
        Layout.minimumHeight: Layout.preferredHeight; Layout.maximumHeight: Layout.preferredHeight
        Loader { id: panel; anchors.fill: parent; active: root.expanded; source: "Controls.qml" }
        Connections { target: panel.item; function onLeave() { root.expanded = false } }
    }
}
