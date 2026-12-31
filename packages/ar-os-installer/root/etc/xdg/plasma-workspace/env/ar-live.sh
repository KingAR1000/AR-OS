# SPDX-License-Identifier: GPL-3.0-or-later
# "Try AR OS" session: no lock, blank screen or sleep, so that nothing interrupts an
# installation. This runs before the desktop starts, because KWin reads it only then.
if [ -d /run/live/medium ]; then
  kwriteconfig6 --file kscreenlockerrc --group Daemon --key Autolock false
  kwriteconfig6 --file kscreenlockerrc --group Daemon --key LockOnResume false
  for power in AC Battery; do
    kwriteconfig6 --file powerdevilrc --group "$power" --group Display --key TurnOffDisplayWhenIdle false
    kwriteconfig6 --file powerdevilrc --group "$power" --group Display --key DimDisplayWhenIdle false
    kwriteconfig6 --file powerdevilrc --group "$power" --group SuspendAndShutdown --key AutoSuspendAction 0
  done
fi
