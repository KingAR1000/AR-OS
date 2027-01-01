// SPDX-License-Identifier: GPL-3.0-or-later
// The logo at the left end of the menu bar, and the name of the app in front.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.extras as PlasmaExtras
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.plasmoid
import org.kde.plasma.private.sessions as Sessions
import org.kde.coreaddons as KCoreAddons
import org.kde.taskmanager as TaskManager
import "file:///usr/share/ar-os/words.js" as Words

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.constraintHints: Plasmoid.CanFillArea

    property var shown: tasks.activeTask
    readonly property bool hasApp: valid(shown)
    property string app: ""
    function valid(i) { return i !== undefined && i !== null && i.valid }
    function look() {
        root.shown = tasks.activeTask
        root.app = valid(tasks.activeTask) ? (tasks.data(tasks.activeTask, TaskManager.AbstractTasksModel.AppName) || tasks.data(tasks.activeTask, Qt.DisplayRole) || "") : ""
    }
    // Every window of the app in front, or of all the others.
    function windows(own) {
        const id = tasks.data(root.shown, TaskManager.AbstractTasksModel.AppId), out = []
        for (let i = 0; i < tasks.count; ++i) {
            const m = tasks.makeModelIndex(i)
            if (tasks.data(m, TaskManager.AbstractTasksModel.IsWindow) && (tasks.data(m, TaskManager.AbstractTasksModel.AppId) === id) === own) out.push(tasks.makePersistentModelIndex(i))
        }
        return out
    }
    function hide(list) { list.forEach(m => { if (!tasks.data(m, TaskManager.AbstractTasksModel.IsMinimized)) tasks.requestToggleMinimized(m) }) }

    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        sortMode: TaskManager.TasksModel.SortDisabled
        onActiveTaskChanged: root.look()
        onDataChanged: if (root.app === "") root.look()
    }
    Sessions.SessionManagement { id: session }
    KCoreAddons.KUser { id: user }
    P5Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: source => disconnectSource(source)
        function start(what) { connectSource("setsid -f " + what + " >/dev/null 2>&1") }
    }

    component Entry: Item {
        id: entry
        property alias label: text.text
        property alias logo: logo.visible
        property int weight: Font.Normal
        property var menu
        signal opening
        implicitWidth: (logo.visible ? logo.width : text.implicitWidth) + 18
        Layout.fillHeight: true
        Layout.preferredWidth: implicitWidth
        Accessible.role: Accessible.ButtonMenu
        Accessible.name: logo.visible ? "AR OS" : text.text
        Rectangle {
            anchors { fill: parent; topMargin: 2; bottomMargin: 2 }
            radius: 5; color: Kirigami.Theme.textColor
            opacity: entry.menu.status === PlasmaExtras.Menu.Open ? 0.14 : mouse.containsMouse ? 0.07 : 0
        }
        Kirigami.Icon { id: logo; visible: false; anchors.centerIn: parent; source: "ar-os-symbolic"; width: Kirigami.Units.iconSizes.small + 2; height: width }
        Text { id: text; anchors.centerIn: parent; color: Kirigami.Theme.textColor; font.family: Kirigami.Theme.defaultFont.family; font.pointSize: Kirigami.Theme.defaultFont.pointSize; font.weight: entry.weight; textFormat: Text.PlainText; width: Math.min(implicitWidth, 260); elide: Text.ElideRight; renderType: Text.NativeRendering }
        MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; onPressed: { entry.opening(); entry.menu.open(0, entry.height + 1) } }
    }

    fullRepresentation: RowLayout {
        id: row
        spacing: 0
        Layout.minimumWidth: implicitWidth
        Layout.maximumWidth: implicitWidth
        Entry {
            id: arButton
            logo: true
            menu: arMenu
            Layout.leftMargin: 4
            PlasmaExtras.Menu {
                id: arMenu
                visualParent: arButton
                PlasmaExtras.MenuItem { text: Words.t("About This Computer"); onClicked: shell.start("ar-center --page about") }
                PlasmaExtras.MenuItem { separator: true }
                PlasmaExtras.MenuItem { text: Words.t("Settings…"); onClicked: shell.start("ar-center") }
                PlasmaExtras.MenuItem { text: Words.t("Software…"); onClicked: shell.start("plasma-discover") }
                PlasmaExtras.MenuItem { separator: true }
                PlasmaExtras.MenuItem { text: Words.t("Force Quit a Window…"); onClicked: shell.start("dbus-send --session --dest=org.kde.KWin /KWin org.kde.KWin.killWindow") }
                PlasmaExtras.MenuItem { separator: true }
                PlasmaExtras.MenuItem { text: Words.t("Sleep"); enabled: session.canSuspend; onClicked: session.suspend() }
                PlasmaExtras.MenuItem { text: Words.t("Restart…"); enabled: session.canReboot; onClicked: session.requestReboot() }
                PlasmaExtras.MenuItem { text: Words.t("Shut Down…"); enabled: session.canShutdown; onClicked: session.requestShutdown() }
                PlasmaExtras.MenuItem { separator: true }
                PlasmaExtras.MenuItem { text: Words.t("Lock Screen"); enabled: session.canLock; onClicked: session.lock() }
                PlasmaExtras.MenuItem { text: Words.t("Log Out %1…", user.fullName || user.loginName); enabled: session.canLogout; onClicked: session.requestLogout() }
            }
        }
        Entry {
            id: appButton
            weight: Font.Bold
            label: root.hasApp && root.app !== "" ? root.app : Words.t("Desktop")
            menu: root.hasApp ? appMenu : deskMenu
            PlasmaExtras.Menu {
                id: appMenu
                visualParent: appButton
                PlasmaExtras.MenuItem { text: Words.t("New Window"); enabled: root.hasApp && tasks.data(root.shown, TaskManager.AbstractTasksModel.CanLaunchNewInstance) === true; onClicked: tasks.requestNewInstance(root.shown) }
                PlasmaExtras.MenuItem { separator: true }
                PlasmaExtras.MenuItem { text: Words.t("Hide %1", root.app); onClicked: root.hide(root.windows(true)) }
                PlasmaExtras.MenuItem { text: Words.t("Hide Others"); onClicked: root.hide(root.windows(false)) }
                PlasmaExtras.MenuItem { separator: true }
                PlasmaExtras.MenuItem { text: Words.t("Quit %1", root.app); onClicked: root.windows(true).forEach(m => tasks.requestClose(m)) }
            }
            PlasmaExtras.Menu {
                id: deskMenu
                visualParent: appButton
                PlasmaExtras.MenuItem { text: Words.t("New Files Window"); onClicked: shell.start("dolphin") }
                PlasmaExtras.MenuItem { separator: true }
                PlasmaExtras.MenuItem { text: Words.t("Change Wallpaper…"); onClicked: shell.start("ar-center --page wallpaper") }
                PlasmaExtras.MenuItem { text: Words.t("Choose Your Look…"); onClicked: shell.start("ar-center --page look") }
            }
        }
    }
}
