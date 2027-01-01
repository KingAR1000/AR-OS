// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import Qt.labs.folderlistmodel
import org.kde.kirigami as Kirigami
import "file:///usr/share/ar-os/words.js" as Words

Item {
    id: root
    property var host
    readonly property int count: Math.min(12, list.count)
    readonly property color ink: Kirigami.Theme.textColor

    // The kind of file by its ending. Reading every file to find out would be slow.
    readonly property var kinds: ({
        "pdf": "application-pdf", "zip": "application-zip", "7z": "application-zip", "rar": "application-zip", "gz": "application-zip", "xz": "application-zip",
        "deb": "application-vnd.debian.binary-package", "flatpakref": "application-vnd.debian.binary-package", "appimage": "application-x-executable",
        "exe": "application-x-executable", "msi": "application-x-executable", "dmg": "application-x-cd-image", "iso": "application-x-cd-image",
        "mp3": "audio-x-generic", "flac": "audio-x-generic", "wav": "audio-x-generic", "ogg": "audio-x-generic", "m4a": "audio-x-generic",
        "mp4": "video-x-generic", "mkv": "video-x-generic", "webm": "video-x-generic", "mov": "video-x-generic",
        "doc": "x-office-document", "docx": "x-office-document", "odt": "x-office-document", "xls": "x-office-spreadsheet", "xlsx": "x-office-spreadsheet", "ods": "x-office-spreadsheet",
        "ppt": "x-office-presentation", "pptx": "x-office-presentation", "odp": "x-office-presentation", "svg": "image-x-generic", "html": "text-html",
        "part": "folder-download", "crdownload": "folder-download" })
    readonly property var pictures: ["jpg", "jpeg", "png", "webp", "gif", "bmp"]

    FolderListModel { id: list; folder: root.host ? root.host.folder : ""; sortField: FolderListModel.Time; showDirs: true; showHidden: false }

    Grid {
        x: 4
        columns: 4
        Repeater {
            model: list
            MouseArea {
                id: tile
                required property int index
                required property string fileName
                required property url fileUrl
                required property string fileSuffix
                required property bool fileIsDir
                required property int fileSize
                readonly property bool picture: root.pictures.includes(fileSuffix.toLowerCase()) && fileSize < 20000000
                visible: index < 12
                width: visible ? 104 : 0; height: visible ? 112 : 0
                hoverEnabled: true
                Accessible.role: Accessible.Button
                Accessible.name: fileName
                onClicked: root.host.open(fileUrl)
                Rectangle { anchors { fill: parent; margins: 3 } radius: 12; color: root.ink; opacity: tile.pressed ? 0.14 : tile.containsMouse ? 0.07 : 0 }
                Kirigami.Icon {
                    anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 10 }
                    width: 56; height: 56; roundToIconSize: false
                    visible: !tile.picture || shot.status !== Image.Ready
                    source: tile.fileIsDir ? "folder" : root.kinds[tile.fileSuffix.toLowerCase()] ?? (tile.picture ? "image-x-generic" : "text-plain")
                }
                Image {
                    id: shot
                    anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 10 }
                    width: 74; height: 56; fillMode: Image.PreserveAspectFit; asynchronous: true
                    source: tile.picture && tile.visible ? tile.fileUrl : ""; sourceSize: Qt.size(148, 112)
                }
                Text {
                    anchors { left: parent.left; right: parent.right; bottom: parent.bottom; leftMargin: 7; rightMargin: 7; bottomMargin: 8 }
                    height: 30; text: tile.fileName; textFormat: Text.PlainText; color: root.ink
                    horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight
                    font { family: Kirigami.Theme.defaultFont.family; pixelSize: 11 }
                }
            }
        }
    }
    Text { visible: list.status === FolderListModel.Ready && list.count === 0; anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 48 } text: Words.t("Nothing downloaded yet"); color: root.ink; opacity: 0.6; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 13 } }
    MouseArea {
        id: more
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 5 }
        height: 34; hoverEnabled: true
        Accessible.role: Accessible.Button
        Accessible.name: words.text
        onClicked: root.host.open(root.host.folder)
        Rectangle { anchors.fill: parent; radius: 9; color: root.ink; opacity: more.pressed ? 0.15 : more.containsMouse ? 0.10 : 0.06 }
        Text { id: words; anchors.centerIn: parent; text: list.count > 12 ? Words.t("%1 more in Files", list.count - 12) : Words.t("Open in Files"); color: root.ink; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 13; weight: Font.Medium } }
    }
}
