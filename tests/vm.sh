#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Start an AR OS ISO, or an installed test disk, in QEMU.
#   tests/vm.sh out/ar-os-1.2-amd64.iso     try and install (creates vm/disk.qcow2)
#   tests/vm.sh                             start what was installed
#   BIOS=1 / MEM=8192 / DISK=path / HEADLESS=1 (QMP control socket in vm/qmp.sock) / EXTRA="more QEMU options"
# shellcheck disable=SC2054  # QEMU options contain commas
set -euo pipefail
dir=$(cd "$(dirname "$0")/.." && pwd)/vm
DISK=${DISK:-$dir/disk.qcow2}
run=$(dirname "$DISK")
mkdir -p "$run"
[ -f "$DISK" ] || qemu-img create -q -f qcow2 "$DISK" 40G
args=(-name "AR OS" -machine q35 -smp "$(nproc)" -m "${MEM:-4096}" -device virtio-vga -usb -device usb-tablet
  -drive "file=$DISK,if=virtio,discard=unmap,cache=unsafe" -nic user,model=virtio-net-pci -serial "file:$run/serial.log")
# Without KVM, leave out what QEMU 8.2 emulates wrongly: AVX (programs drawing with llvmpipe crash)
# and SMAP (Wine crashes on a return within user mode).
cpu=max,-avx,-avx2,-fma,-f16c,-smap
if [ -w /dev/kvm ]; then args+=(-enable-kvm -cpu host); else echo "No KVM: this will be slow." >&2; args+=(-accel "tcg,thread=multi" -cpu "$cpu"); fi
if [ -z "${BIOS:-}" ]; then
  for pair in OVMF_CODE_4M.fd:OVMF_VARS_4M.fd OVMF_CODE.fd:OVMF_VARS.fd; do
    code=/usr/share/OVMF/${pair%%:*} vars=/usr/share/OVMF/${pair#*:}
    if [ -f "$code" ]; then break; fi
  done
  [ -f "$code" ] || { echo "Install the ovmf package, or use BIOS=1" >&2; exit 1; }
  [ -f "$DISK.vars" ] || cp "$vars" "$DISK.vars"
  args+=(-drive "if=pflash,format=raw,readonly=on,file=$code" -drive "if=pflash,format=raw,file=$DISK.vars")
fi
[ $# -gt 0 ] && args+=(-cdrom "$1" -boot order=d)
[ -n "${HEADLESS:-}" ] && args+=(-display none -qmp "unix:$run/qmp.sock,server,nowait")
read -ra extra <<<"${EXTRA:-}"
args+=("${extra[@]}")
exec qemu-system-x86_64 "${args[@]}"
