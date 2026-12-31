# Security

## Reporting a problem

Please use **Security > Report a vulnerability** on GitHub instead of a public issue.
Problems in a Debian package are best reported to the
[Debian Security Team](https://www.debian.org/security/), whose fixes reach AR OS directly.

## What AR OS does by default

- Updates from Debian, of AR OS itself and of Flathub apps install automatically, on mains
  power and unmetered networks. The AR OS server is signed with its own key and can only
  deliver packages named `ar-os-*`; it can never replace one from Debian.
- `ufw` blocks incoming connections. Opening it for a phone is limited to private networks.
- There is no root password; administrators use `sudo` with their own.
- AppArmor is on. The kernel hides addresses and logs, restricts eBPF and debugging, and
  refuses rarely used network protocols.
- Wi-Fi uses a random address while scanning and a separate one for each network.
- Firefox has telemetry off, HTTPS-only mode on, and uBlock Origin.
- AR OS itself sends nothing anywhere. NetworkManager asks a Debian server whether a
  network needs a login page; delete the package
  `network-manager-config-connectivity-debian` to stop that.
- AR Center never runs as root. It calls small tools through polkit, and they check their
  own arguments.

## What it cannot do

- Windows programs run with your permissions and can read your files. Wine and Proton are
  not a sandbox.
- Software you add from elsewhere, such as a downloaded `.deb`, updates only if its maker
  set that up.
