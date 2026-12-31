# shellcheck shell=sh
# Match visual effects to this computer before the desktop starts.
[ -x /usr/lib/ar-os/ar-session-setup ] && /usr/lib/ar-os/ar-session-setup
# Light drawing, decided by ar-tune: the window manager and the panels paint without 3D.
if grep -qs '^LIGHT=1' /run/ar-os/tier; then
  export KWIN_COMPOSE=Q QT_QUICK_BACKEND=software
fi
