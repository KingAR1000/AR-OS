// SPDX-License-Identifier: GPL-3.0-or-later
// The magnifier in the menu bar. Super + Space opens the same window.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import "file:///usr/share/ar-os/words.js" as Words

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.icon: "search"
    toolTipMainText: Words.t("Search")
    toolTipSubText: "Super + Space"
    property var box: null
    function toggle() {
        if (!box) {
            const made = Qt.createComponent("Box.qml")
            if (made.status !== Component.Ready) { console.warn(made.errorString()); return }
            box = made.createObject(root)
        }
        box.toggle()
    }
    Plasmoid.onActivated: root.toggle()
    fullRepresentation: MouseArea {
        id: button
        hoverEnabled: true
        activeFocusOnTab: true
        Layout.minimumWidth: 26; Layout.maximumWidth: 26
        Accessible.role: Accessible.Button
        Accessible.name: Words.t("Search")
        onClicked: root.toggle()
        Keys.onReturnPressed: root.toggle()
        Kirigami.Icon { anchors.centerIn: parent; width: Kirigami.Units.iconSizes.small; height: width; source: "search-symbolic"; active: button.containsMouse }
    }
}
