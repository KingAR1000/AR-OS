// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

// A rounded group of rows. Each Entry draws the line above itself.
Rectangle {
    default property alias content: inner.data
    property alias spacing: inner.spacing
    Layout.fillWidth: true
    implicitHeight: inner.implicitHeight
    radius: 11
    color: Qt.alpha(Kirigami.Theme.textColor, 0.045)
    border { width: 1; color: Qt.alpha(Kirigami.Theme.textColor, 0.055) }
    ColumnLayout { id: inner; anchors.fill: parent; spacing: 0 }
}
