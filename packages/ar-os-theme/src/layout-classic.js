// SPDX-License-Identifier: GPL-3.0-or-later
// The "Classic" desktop: one taskbar at the bottom, familiar to Windows users.
var geo = screenGeometry(0);
var live = fileExists("/run/live/medium");

var bar = new Panel;
bar.location = "bottom";
bar.height = 2 * Math.round((geo.height < 900 ? 44 : 48) / 2);
bar.floating = false;
bar.lengthMode = "fill";

var menu = bar.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "ar-os-logo");
menu.writeConfig("favoritesPortedToKAstats", true);
menu.currentConfigGroup = ["Shortcuts"];
menu.writeConfig("global", "Alt+F1");

var tasks = bar.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
var pins = ["org.kde.dolphin.desktop", "firefox-esr.desktop", "org.kde.discover.desktop", "ar-center.desktop"];
if (live) { pins.unshift("ar-install.desktop"); }
tasks.writeConfig("launchers", pins.map(function (p) { return "applications:" + p; }));
tasks.writeConfig("middleClickAction", "NewInstance");

bar.addWidget("org.kde.plasma.marginsseparator");
bar.addWidget("org.kde.plasma.systemtray");
bar.addWidget("org.aros.controlcenter");
var clock = bar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("use24hFormat", 2);                // 18:04 in every language
clock.writeConfig("showSeconds", 0);
clock.writeConfig("dateDisplayFormat", 2);          // below the time, as in Windows
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "d MMM yyyy");
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "Inter");
clock.writeConfig("fontWeight", 500);
clock.writeConfig("fontSize", 9);

var all = desktops();
for (var i = 0; i < all.length; i++) {
    all[i].wallpaperPlugin = "org.kde.image";
    all[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    all[i].writeConfig("Image", "file:///usr/share/wallpapers/Shoreline/");
    all[i].currentConfigGroup = ["General"];
    all[i].writeConfig("iconSize", 3);
}
