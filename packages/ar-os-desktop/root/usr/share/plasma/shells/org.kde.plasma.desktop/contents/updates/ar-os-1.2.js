// SPDX-License-Identifier: GPL-3.0-or-later
// Runs once for everyone who already had AR OS: the volume moved from the menu bar into Control Center.
panels().forEach(function (panel) {
    if (!panel.widgets("org.aros.controlcenter").length) { return; }
    panel.widgets("org.kde.plasma.systemtray").forEach(function (tray) {
        var inner = desktopById(tray.readConfig("SystrayContainmentId"));
        if (!inner) { return; }
        inner.currentConfigGroup = ["General"];
        var hidden = String(inner.readConfig("hiddenItems", "")).split(",").filter(Boolean);
        if (hidden.indexOf("org.kde.plasma.volume") < 0) { inner.writeConfig("hiddenItems", hidden.concat("org.kde.plasma.volume")); }
    });
});
