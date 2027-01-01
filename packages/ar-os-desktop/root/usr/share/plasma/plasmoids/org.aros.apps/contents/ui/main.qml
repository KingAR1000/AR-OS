// SPDX-License-Identifier: GPL-3.0-or-later
// All apps on one screen, page by page. Type to find one.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.plasma.private.kicker as Kicker
import "file:///usr/share/ar-os/words.js" as Words

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.icon: "ar-launchpad"
    toolTipMainText: Words.t("Apps")
    toolTipSubText: ""

    property var pad: null
    function toggle() {
        if (!pad) pad = padComponent.createObject(root, { visualParent: root.fullRepresentationItem })
        pad.toggle()
    }
    Plasmoid.onActivated: root.toggle()

    Kicker.RootModel {
        id: apps
        autoPopulate: false
        appletInterface: root
        flat: true; sorted: true
        showAllApps: true; showAllAppsCategorized: false
        showTopLevelItems: false; showSeparators: false
        showRecentApps: false; showRecentDocs: false; showPowerSession: false
    }
    Component { id: padComponent; Pad { source: apps } }
    fullRepresentation: MouseArea {
        id: button
        hoverEnabled: true
        activeFocusOnTab: true
        readonly property bool upright: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        Layout.minimumWidth: upright ? 0 : height
        Layout.maximumWidth: upright ? Infinity : height
        Layout.minimumHeight: upright ? width : 0
        Layout.maximumHeight: upright ? width : Infinity
        Accessible.role: Accessible.Button
        Accessible.name: Words.t("Apps")
        onClicked: root.toggle()
        Keys.onReturnPressed: root.toggle()
        // As large as the app icons beside it, which Plasma draws at fixed sizes.
        Kirigami.Icon { anchors.centerIn: parent; width: Math.min(parent.width, parent.height >= 64 ? parent.height : parent.height >= 48 ? 48 : 32); height: width; source: "ar-launchpad"; active: button.containsMouse; roundToIconSize: false }
    }
}
