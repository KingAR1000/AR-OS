# SPDX-License-Identifier: GPL-3.0-or-later
# The password store opens by itself with the password typed at login. After an automatic
# login there is none, and joining a Wi-Fi network would ask to set up a "KDE wallet".
# Leave the store off in that case: NetworkManager then keeps Wi-Fi passwords in its own
# files, which only root can read. A choice the user made is never changed.
ar_wallet() {
  local rc="${XDG_CONFIG_HOME:-$HOME/.config}/kwalletrc" data="${XDG_DATA_HOME:-$HOME/.local/share}/kwalletd"
  if [ "$(loginctl show-session "${XDG_SESSION_ID:-}" -p Service --value 2>/dev/null)" = sddm-autologin ]; then
    [ -e "$rc" ] || [ -e "$data/kdewallet.kwl" ] || { mkdir -p "${rc%/*}" && printf '# Set by AR OS\n[Wallet]\nEnabled=false\n' >"$rc"; }
  elif [ "$(head -n 1 "$rc" 2>/dev/null)" = "# Set by AR OS" ]; then
    rm -f "$rc"
  fi
}
ar_wallet
unset -f ar_wallet
