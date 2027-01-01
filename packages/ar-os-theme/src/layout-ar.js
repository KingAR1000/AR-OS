// SPDX-License-Identifier: GPL-3.0-or-later
// The AR OS desktop: a slim menu bar on top and a floating dock below.
var geo = screenGeometry(0);
var live = fileExists("/run/live/medium");

var bar = new Panel;
bar.location = "top";
bar.height = 2 * Math.round(gridUnit * 0.95);
bar.floating = false;
bar.lengthMode = "fill";

bar.addWidget("org.aros.menu");
bar.addWidget("org.kde.plasma.appmenu");
bar.addWidget("org.kde.plasma.panelspacer");

// The menu bar shows what changes by itself. Brightness, sound, media and the clipboard are in Control Center or one key away.
var tray = bar.addWidget("org.kde.plasma.systemtray");
var inner = desktopById(tray.readConfig("SystrayContainmentId"));
if (inner) {
    inner.currentConfigGroup = ["General"];
    inner.writeConfig("hiddenItems", ["org.kde.plasma.brightness", "org.kde.plasma.volume", "org.kde.plasma.mediacontroller", "org.kde.plasma.clipboard"]);
}
var search = bar.addWidget("org.aros.search");
search.currentConfigGroup = ["Shortcuts"];
search.writeConfig("global", "Meta+Space");
bar.addWidget("org.aros.controlcenter");

bar.addWidget("org.aros.clock");

var edge = bar.addWidget("org.kde.plasma.panelspacer");   // room between the clock and the edge of the screen
edge.currentConfigGroup = ["General"];
edge.writeConfig("expanding", false);
edge.writeConfig("length", 6);

var dock = new Panel;
dock.location = "bottom";
dock.alignment = "center";
dock.lengthMode = "fit";
dock.floating = true;
dock.height = 2 * Math.round((geo.height < 900 ? 60 : 66) / 2);
// On short laptop screens the dock slides away when a window needs the space.
dock.hiding = geo.height < 900 ? "dodgewindows" : "none";

var pad = dock.addWidget("org.aros.apps");
pad.currentConfigGroup = ["Shortcuts"];
pad.writeConfig("global", "Alt+F1");

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
var pins = ["org.kde.dolphin.desktop", "firefox-esr.desktop", "org.kde.discover.desktop",
            "org.kde.gwenview.desktop", "ar-center.desktop"];
if (live) { pins.unshift("ar-install.desktop"); }
tasks.writeConfig("launchers", pins.map(function (p) { return "applications:" + p; }));
tasks.writeConfig("iconSpacing", 1);
tasks.writeConfig("showOnlyCurrentDesktop", false);
tasks.writeConfig("indicateAudioStreams", true);
tasks.writeConfig("middleClickAction", "NewInstance");

dock.addWidget("org.kde.plasma.marginsseparator");
dock.addWidget("org.aros.downloads");
dock.addWidget("org.kde.plasma.trash");

var all = desktops();
for (var i = 0; i < all.length; i++) {
    all[i].wallpaperPlugin = "org.kde.image";
    all[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    all[i].writeConfig("Image", "file:///usr/share/wallpapers/Shoreline/");
    all[i].currentConfigGroup = ["General"];
    all[i].writeConfig("iconSize", 3);
}
