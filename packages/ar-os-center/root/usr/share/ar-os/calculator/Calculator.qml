// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Templates as T
import QtQuick.Window
import org.kde.kirigami as Kirigami

Window {
    id: win
    required property var calc
    property bool wide: calc.wide
    property string sum: ""
    property string answer: ""          // the finished answer, while it is on show
    property string before: ""
    property bool failed: false
    readonly property string live: calc.answer(sum)
    readonly property int key: 52
    readonly property int gap: 8
    readonly property color ink: Kirigami.Theme.textColor
    readonly property bool dark: Kirigami.ColorUtils.brightnessForColor(Kirigami.Theme.backgroundColor) === Kirigami.ColorUtils.Dark
    visible: true; Component.onCompleted: width = full; title: calc.title; color: Kirigami.Theme.backgroundColor
    readonly property int full: (wide ? 7 : 4) * (key + gap) + 20
    width: 260; height: 5 * (key + gap) + 142
    minimumWidth: full; maximumWidth: full; minimumHeight: height; maximumHeight: height
    onFullChanged: width = full

    readonly property var plain: [["clear", "±", "%", "÷"], ["7", "8", "9", "×"], ["4", "5", "6", "−"], ["1", "2", "3", "+"], ["sci", "0", ".", "="]]
    readonly property var more: [["(", ")", "deg"], ["²", "^", "√"], ["sin", "cos", "tan"], ["ln", "log", "!"], ["π", "e", "ans"]]
    readonly property var names: ({ "clear": calc.say("Clear"), "±": calc.say("Plus or minus"), "sci": calc.say("More keys"), "deg": calc.say("Degrees or radians"), "ans": calc.say("Last answer"), "^": calc.say("To the power"), "²": calc.say("Squared"), "√": calc.say("Root") })

    function press(k) {
        failed = false
        const digit = /^[0-9.]$/.test(k), start = digit || "(π√e".includes(k) || ["sin", "cos", "tan", "ln", "log"].includes(k)
        if (k === "clear") { if (answer === "" && sum !== "") sum = back(sum); else { sum = ""; before = "" } answer = ""; return }
        if (k === "sci") { calc.wide = !calc.wide; return }
        if (k === "deg") { calc.degrees = !calc.degrees; sumChanged(); return }
        if (k === "=") {
            if (sum === "" || answer !== "") return
            if (live === "") { failed = true; return }
            before = sum; answer = live; calc.remember(sum, live); sum = calc.raw(live); return
        }
        if (answer !== "") { if (start) sum = ""; answer = ""; before = "" }
        if (k === "ans") { sum += calc.last; return }
        if (k === "±") { const m = sum.match(/^(.*?)(−?)(\d*\.?\d*(?:E[+-]?\d+)?)$/); if (m && m[3] !== "") sum = m[2] && (m[1] === "" || /[(+×÷^−]$/.test(m[1])) ? m[1] + m[3] : m[1] + m[2] + "−" + m[3]; return }
        if (k === ".") { const m = sum.match(/[\d.]*$/)[0]; if (m.includes(".")) return; if (m === "") k = "0." }
        if (/^[+×÷^]$/.test(k)) { if (sum === "") sum = "0"; sum = sum.replace(/[+−×÷^]+$/, "") }
        if (k === "−" && /[+−]$/.test(sum)) sum = sum.slice(0, -1)
        if (["sin", "cos", "tan", "ln", "log", "√"].includes(k)) k += "("
        sum += k
    }
    function back(s) { return s.replace(/(sin\(|cos\(|tan\(|ln\(|log\(|√\(|.)$/, "") }

    Item {
        id: keys
        anchors.fill: parent; focus: true
        Keys.onPressed: e => {
            const map = { "*": "×", "x": "×", "/": "÷", ":": "÷", "-": "−", ",": ".", "p": "π", "\r": "=", "\n": "=" }
            if (e.matches(StandardKey.Copy)) calc.copy(win.answer || win.live || win.sum)
            else if (e.matches(StandardKey.Paste)) { const t = calc.pasted(); if (t !== "") { if (win.answer !== "") win.sum = ""; win.answer = ""; win.before = ""; win.sum += t } }
            else if (e.key === Qt.Key_Backspace) { if (win.answer === "") win.sum = win.back(win.sum); else win.press("clear") }
            else if (e.key === Qt.Key_Escape || e.key === Qt.Key_Delete) { win.sum = ""; win.answer = ""; win.before = "" }
            else if (e.matches(StandardKey.Close) || e.matches(StandardKey.Quit)) win.close()
            else { const k = map[e.text] ?? e.text; if (k !== "" && "0123456789.+−×÷=%()^!²πe".includes(k)) { win.press(k); pad.flash(k) } else return }
            e.accepted = true
        }
    }
    component Round: T.AbstractButton {
        id: b
        property string what
        property bool lit: false
        readonly property bool op: "÷×−+=".includes(what)
        readonly property bool soft: ["clear", "±", "%"].includes(what) || (!/^[0-9.]$/.test(what) && !op && what !== "sci")
        width: win.key; height: win.key; focusPolicy: Qt.NoFocus; onClicked: win.press(what)
        Accessible.name: win.names[what] ?? what
        contentItem: Item {
            Text {
                anchors.centerIn: parent
                text: ({ "clear": win.sum !== "" && win.answer === "" ? "⌫" : "AC", "sci": "ƒx", "deg": win.calc.degrees ? "deg" : "rad", "²": "x²", "^": "xʸ", "!": "x!", ".": win.calc.point, "ans": "ans" })[b.what] ?? b.what
                color: b.op ? "white" : win.ink; font { family: Kirigami.Theme.defaultFont.family; pixelSize: b.op ? 26 : /^[0-9.]$/.test(b.what) ? 22 : b.what.length > 1 || b.soft ? 16 : 20; weight: b.op || /^[0-9.]$/.test(b.what) ? Font.Medium : Font.Normal }
            }
        }
        background: Rectangle {
            radius: width / 2; antialiasing: true
            readonly property color base: b.op ? Kirigami.Theme.highlightColor : Qt.alpha(win.ink, b.soft ? (win.dark ? 0.24 : 0.17) : (win.dark ? 0.13 : 0.08))
            color: b.down || b.lit ? (win.dark || !b.op ? Qt.tint(base, Qt.alpha(win.ink, 0.22)) : Qt.darker(base, 1.18)) : base
            Behavior on color { ColorAnimation { duration: b.down || b.lit ? 0 : 200 } }
        }
    }
    Item {
        id: display
        x: 16; width: parent.width - 32; y: 8; height: 112
        T.AbstractButton {
            id: clock; x: -8; y: 0; width: 32; height: 28; focusPolicy: Qt.NoFocus; enabled: win.calc.history.length > 0; opacity: enabled ? 1 : 0.35; onClicked: past.open()
            Accessible.name: win.calc.say("Earlier sums")
            contentItem: Item { Kirigami.Icon { anchors.centerIn: parent; width: 18; height: 18; source: "view-history-symbolic"; isMask: true; color: win.ink } }
            background: Rectangle { radius: 8; color: Qt.alpha(win.ink, clock.hovered ? 0.09 : 0) }
        }
        Text { id: small; anchors { right: parent.right; bottom: big.top; bottomMargin: 2 } width: parent.width; horizontalAlignment: Text.AlignRight; elide: Text.ElideLeft; text: win.calc.pretty(win.answer !== "" ? win.before : ""); color: Qt.alpha(win.ink, 0.55); font { family: Kirigami.Theme.defaultFont.family; pixelSize: 15 } }
        Text {
            id: big; anchors { right: parent.right; bottom: under.top } width: parent.width; height: 46; horizontalAlignment: Text.AlignRight; verticalAlignment: Text.AlignVCenter
            text: win.answer !== "" ? win.answer : win.sum === "" ? "0" : win.calc.pretty(win.sum)
            fontSizeMode: Text.HorizontalFit; minimumPixelSize: 17; elide: Text.ElideLeft; color: win.ink
            font { family: Kirigami.Theme.defaultFont.family; pixelSize: 38; weight: Font.Light; features: { "tnum": 1 } }
        }
        Text { id: under; anchors { right: parent.right; bottom: parent.bottom } height: 20; text: win.failed ? win.calc.say("That does not work out") : win.answer === "" && /[+−×÷^%!²√πes(]/.test(win.sum.replace(/^−/, "")) && win.live !== "" ? "= " + win.live : ""; color: win.failed ? Kirigami.Theme.negativeTextColor : Qt.alpha(win.ink, 0.55); font { family: Kirigami.Theme.defaultFont.family; pixelSize: 14 } }
    }
    Row {
        id: pad
        x: 10 + win.gap / 2; y: 132; spacing: win.gap
        function flash(k) { glow.what = k; glow.restart() }
        Timer { id: glow; property string what; interval: 110 }
        Repeater {
            model: [win.wide ? win.more : null, win.plain]
            Column {
                required property var modelData
                visible: modelData !== null; spacing: win.gap
                Repeater {
                    model: parent.modelData ?? []
                    Row { required property var modelData; spacing: win.gap; Repeater { model: parent.modelData; Round { required property string modelData; what: modelData; lit: glow.running && glow.what === what } } }
                }
            }
        }
    }
    QQC.Popup {
        id: past
        x: 8; y: 40; width: win.width - 16; height: Math.min(win.height - 52, 44 * list.count + 46); padding: 6; modal: true; dim: false
        ListView {
            id: list
            anchors.fill: parent; clip: true; model: win.calc.history; boundsBehavior: Flickable.StopAtBounds
            QQC.ScrollBar.vertical: QQC.ScrollBar {}
            delegate: QQC.ItemDelegate {
                required property var modelData
                width: list.width; height: 44
                onClicked: { win.answer = ""; win.before = ""; win.sum = win.calc.raw(modelData[1]); past.close() }
                contentItem: Column {
                    Text { width: parent.width; elide: Text.ElideLeft; horizontalAlignment: Text.AlignRight; text: win.calc.pretty(parent.parent.modelData[0]); color: Qt.alpha(win.ink, 0.55); font { family: Kirigami.Theme.defaultFont.family; pixelSize: 12 } }
                    Text { width: parent.width; elide: Text.ElideLeft; horizontalAlignment: Text.AlignRight; text: parent.parent.modelData[1]; color: win.ink; font { family: Kirigami.Theme.defaultFont.family; pixelSize: 15 } }
                }
            }
            footer: QQC.ToolButton { width: list.width; text: win.calc.say("Clear the list"); onClicked: { win.calc.forget(); past.close() } }
        }
        onClosed: keys.forceActiveFocus()
    }
}
