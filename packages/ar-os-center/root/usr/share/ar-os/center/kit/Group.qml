// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Text {
    textFormat: Text.PlainText; wrapMode: Text.Wrap; Layout.fillWidth: true; Layout.topMargin: 12; Layout.leftMargin: 2
    color: Kirigami.Theme.textColor; font { family: Kirigami.Theme.defaultFont.family; pointSize: Kirigami.Theme.defaultFont.pointSize; weight: Font.DemiBold }
}
