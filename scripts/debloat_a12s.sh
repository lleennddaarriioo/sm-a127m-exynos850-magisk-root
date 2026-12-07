#!/usr/bin/env bash
set -euo pipefail

SERIAL="${ADB_SERIAL:-}"
ADB=(adb)
if [[ -n "$SERIAL" ]]; then
    ADB=(adb -s "$SERIAL")
fi

# Carrier / TIM auto-installers, OneDrive, Galaxy Store, Facebook/Instagram,
# Samsung OTA nags, and background telemetry. Keeps Play Store, GMS, SIM/Phone,
# Camera, Gallery, My Files, Settings, and Magisk intact.
PACKAGES=(
    com.samsung.android.cidmanager
    com.samsung.android.app.omcagent
    android.autoinstalls.config.samsung
    com.microsoft.skydrive
    com.sec.android.app.samsungapps
    com.sec.android.app.billing
    com.samsung.android.kidsinstaller
    com.samsung.android.app.watchmanagerstub
    com.samsung.android.game.gamehome
    com.samsung.android.game.gametools
    com.samsung.android.scloud
    com.facebook.katana
    com.facebook.orca
    com.facebook.appmanager
    com.facebook.services
    com.facebook.system
    com.instagram.android
    com.google.android.apps.tachyon
    com.samsung.android.app.routines
    com.samsung.android.app.settings.bixby
    com.samsung.android.app.sharelive
    com.samsung.android.aware.service
    com.samsung.android.beaconmanager
    com.samsung.android.fmm
    com.samsung.android.forest
    com.samsung.android.mdx.kit
    com.samsung.android.mdx.quickboard
    com.samsung.android.mobileservice
    com.samsung.android.rubin.app
    com.samsung.android.smartswitchassistant
    com.samsung.android.stickercenter
    com.samsung.storyservice
    com.sec.android.app.fm
    com.sec.android.daemonapp
    com.sec.android.diagmonagent
    com.sec.android.easyMover.Agent
    com.sec.android.soagent
    com.sec.android.usermanual
    com.wssyncmldm
)

for pkg in "${PACKAGES[@]}"; do
    printf "%-42s " "$pkg"
    "${ADB[@]}" shell "su -c 'pm uninstall --user 0 $pkg 2>/dev/null || pm disable-user --user 0 $pkg'" || true
done
