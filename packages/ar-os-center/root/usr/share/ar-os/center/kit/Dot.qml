// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// good, warn, bad or none, as a small disc with a sign
Rectangle {
    property string how: "none"
    implicitWidth: 18; implicitHeight: 18; radius: 9
    color: ({ good: "#2FB350", warn: "#F0A020", bad: "#E5484D" })[how] ?? Qt.alpha(Kirigami.Theme.textColor, 0.25)
    Kirigami.Icon { anchors.centerIn: parent; width: 12; height: 12; roundToIconSize: false; source: ({ good: "checkmark-symbolic", bad: "window-close-symbolic" })[parent.how] ?? ""; isMask: true; color: "white"; visible: source !== "" }
    Text { anchors.centerIn: parent; visible: parent.how === "warn" || parent.how === "none"; text: parent.how === "warn" ? "!" : "–"; color: "white"; font { pixelSize: 12; weight: Font.Bold } }
}
