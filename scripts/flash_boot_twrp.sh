#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BOOT_IMG="${1:-$SCRIPT_DIR/../files/boot_magisk_2si.img}"
SERIAL="${ADB_SERIAL:-}"

ADB=(adb)
if [[ -n "$SERIAL" ]]; then
    ADB=(adb -s "$SERIAL")
fi

if [[ ! -f "$BOOT_IMG" ]]; then
    echo "Boot image not found: $BOOT_IMG" >&2
    exit 1
fi

STATE="$("${ADB[@]}" get-state 2>/dev/null || true)"
if [[ "$STATE" != "recovery" ]]; then
    echo "Device must be in TWRP recovery mode (current state: '${STATE:-disconnected}')" >&2
    exit 1
fi

echo "Pushing $BOOT_IMG to /tmp/boot_magisk_2si.img..."
"${ADB[@]}" push "$BOOT_IMG" /tmp/boot_magisk_2si.img

echo "Flashing to /dev/block/by-name/boot..."
"${ADB[@]}" shell "dd if=/tmp/boot_magisk_2si.img of=/dev/block/by-name/boot bs=4096 && sync && rm -f /tmp/boot_magisk_2si.img"

echo "Done. Rebooting to Android..."
"${ADB[@]}" reboot
