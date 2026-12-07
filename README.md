# Samsung Galaxy A12s (`SM-A127M`) Magisk v27.0 Root Backup & 2SI Bootloop Fix

Complete working backup, root-cause forensics, and reproducible flashing guide for **Samsung Galaxy A12s (`SM-A127M`, Exynos 850 / `LSI3830`)** on **Android 13 / One UI 5**, firmware **`A127MUBSEDXJ2`** (Bootloader Binary `E` / `U14`, `CSC_OWO_A127MOWOEDXJ3`).

## Root Cause of the 240s Magisk Bootloop (Proven via `/proc/last_kmsg`)

Stock Magisk v27.0 (`AP` patch or TWRP zip) hangs before the Samsung boot animation and triggers a kernel panic (`khungtaskd` / `hung_task_panic`) at `t = 242s`.

```mermaid
flowchart TD
    A["sboot (A127MUBSEDXJ2) injects skip_initramfs into /proc/cmdline<br/>without androidboot.force_normal_boot=1"] --> B{"magiskinit (PID 1)"}
    B -->|"Unpatched Magisk v27.0"| C["Misidentifies Dynamic Partition (super) device as Legacy SAR"]
    C --> D["Loops forever in openat(/dev/block/...) for physical system partition"]
    D --> E["khungtaskd hung_task_panic at t = 242s (Bootloop)"]
    B -->|"Patched: skip_initramfs -> xxxx_initramfs at 0x1556"| F["Forces is_two_stage = true (2SI)"]
    F --> G["Loads Magisk SELinux policy + starts 2nd-stage init + magiskd"]
    G --> H["Boots cleanly into One UI 5 with root"]
```

### The Fix
Inside `ramdisk.cpio` of Magisk-patched `boot.img`, patch the single occurrence of `skip_initramfs\x00` (offset `0x1556` in Magisk `v27.0` `init`) to `xxxx_initramfs\x00`. This forces `magiskinit` to take the Two-Stage Init (`2SI`) path without modifying the kernel cmdline.

## Repository Contents & Checksums

| File | Size | SHA-256 | Purpose |
| :--- | :--- | :--- | :--- |
| `files/boot_magisk_v31.1.img` | 44 MB | `ebdac2839ea5dcf25f0fdf3e072be675e549268e2897381f5c26bcc26e9f4008` | **Recommended:** Live-verified Magisk `v31.1` `boot.img` (upstream 2SI fix, boots cleanly in ~30s) |
| `files/Magisk-v31.1.apk` | 10 MB | `89cefac0a318afa39fb3880c45c87b036c05bc1ebf02a7a715b7f8d7c26ac6e7` | Matching Magisk `v31.1` Manager APK |
| `files/boot_magisk_2si.img` | 44 MB | `d8c7d481e6115d855c4ad0a8902612338f6a3acf11e1713be379cbad0ba3c5f9` | Magisk `v27.0` `boot.img` with manual 2SI `skip_initramfs` patch applied |
| `files/vbmeta_magisk.img` | 9.6 KB | `141f0143f0ffdc41a898cf6e5e300b3ba1cf51daf6b51322b22c58f97c3c3682` | Magisk-patched `vbmeta.img` (`VERIFICATION_DISABLED`, accepted by `sboot`) |
| `files/twrp-3.7.1_12-3-a12s.img.tar.xz` | 29 MB | `322e38265ba8877830359b2d652225b0dfc3ae8014e1d3c905d3b4f1663f2d31` | Official TWRP `3.7.1_12-3` for `a12s` (decompress with `xz -dk` before Odin flash) |
| `files/Magisk-v27.0.apk` | 12 MB | `f511bd33d3242911d05b0939f910a3133ef2ba0e0ff1e098128f9f3cd0c16610` | Magisk v27.0 APK |
| `files/magiskboot` | 901 KB | `835a0098e34e93bbc34a58b695664be7791e031cae54576270fb38e9cdd5b574` | Linux x86_64 `magiskboot` binary |
| `files/A12S_EUR_OPEN.pit` | 6.4 KB | `592b5af3c00f858ce0ae58070c2b8073407fb18a3dbfb1708135dfcc7e189b3c` | Partition table (`boot` = `mmcblk0p18`, `recovery` = `mmcblk0p19`) |
| `files/FirmwareInfo_Samfw.txt` | 719 B | `80daa81f48e8928827f804a34156f9d7cf2df2d7dc6160748d3b4296c674146f` | Exact stock firmware identifiers (`A127MUBSEDXJ2`) |
| `scripts/patch_boot_2si.py` | — | — | Re-patches any Magisk `boot.img` (`skip_initramfs` -> `xxxx_initramfs`) |
| `scripts/flash_boot_twrp.sh` | — | — | Pushes and flashes `boot_magisk_2si.img` to `/dev/block/by-name/boot` via TWRP ADB |
| `scripts/debloat_a12s.sh` | — | — | Removes 39 carrier/TIM, OneDrive, Galaxy Store, Facebook/Instagram, OTA nag, and Samsung telemetry packages while keeping Play Store and core apps |
| `docs/a12_forensic_plan.md` | — | — | Full pre-flash forensic audit & verification notes |

> **Note:** Stock Samsung firmware archives (`BL`, `AP`, `CP`, `CSC` — ~5.5 GB total) exceed GitHub's 100 MB file limit. Download `SM-A127M` `ZTM` `A127MUBSEDXJ2` from SamFW using the details in `files/FirmwareInfo_Samfw.txt`.

## Step-by-Step Full Restore & Root Procedure

### Prerequisites
- Bootloader unlocked (`OEM LOCK: OFF`, `KG STATE: 00`).
- Linux host with `odin4`, `adb`, `python3`, `xz`.

### Step 1: Flash Stock Baseline (`A127MUBSEDXJ2`)
Boot to Download Mode (`Vol Up + Vol Down` while plugging in USB, then `Vol Up` to confirm):
```bash
sudo odin4 \
  -b BL_A127MUBSEDXJ2_QB87108357_REV00_user_low_ship_MULTI_CERT.tar.md5 \
  -a AP_A127MUBSEDXJ2_QB87108357_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS13.tar.md5 \
  -c CP_A127MUBSEDXJ2_CP27814743_QB87108357_REV00_user_low_ship_MULTI_CERT.tar.md5 \
  -s CSC_OWO_A127MOWOEDXJ3_QB87161996_REV00_user_low_ship_MULTI_CERT.tar.md5
```
Boot once into stock One UI 5 and enable **USB Debugging**.

### Step 2: Patch `AP` in Magisk (or use `files/vbmeta_magisk.img` + `files/boot_magisk_2si.img`)
1. Push `files/Magisk-v27.0.apk` and stock `AP_*.tar.md5` to `/sdcard/Download/`.
2. Install Magisk, tap **Install -> Select and Patch a File ->** select `AP_*.tar.md5`.
3. Pull `magisk_patched-27000_*.tar` to the PC and flash with `BL + CP + CSC`:
   ```bash
   sudo odin4 \
     -b BL_A127MUBSEDXJ2_*.tar.md5 \
     -a magisk_patched-27000_*.tar \
     -c CP_A127MUBSEDXJ2_*.tar.md5 \
     -s CSC_OWO_A127MOWOEDXJ3_*.tar.md5
   ```
   *(This writes the Magisk-patched `vbmeta.img` with `VERIFICATION_DISABLED` and wipes data cleanly.)*

### Step 3: Flash Official TWRP
Decompress TWRP and flash via Odin4 in Download Mode:
```bash
xz -dk files/twrp-3.7.1_12-3-a12s.img.tar.xz
sudo odin4 -a files/twrp-3.7.1_12-3-a12s.img.tar
```
Immediately hold **`Vol Up + Power`** as the screen goes black after Odin finishes to enter TWRP directly.

### Step 4: Flash `boot_magisk_2si.img` from TWRP
With the device in TWRP (`adb devices` shows `recovery`):
```bash
./scripts/flash_boot_twrp.sh
```
First boot into One UI 5 takes **2–4 minutes** (do not force-reboot while the Samsung animation is running).

### Step 5: Re-Patching Future Magisk `boot.img` Builds
If you ever patch a new `boot.img` with Magisk:
```bash
python3 scripts/patch_boot_2si.py /path/to/magisk_boot.img /path/to/boot_magisk_2si.img
./scripts/flash_boot_twrp.sh /path/to/boot_magisk_2si.img
```

### Step 6: Verify Root
```bash
adb shell "magisk -v; su -c id"
# Expected: 31.1:MAGISK:R and uid=0(root)
```

### Step 7: Debloat (TIM/Carrier, OneDrive, Galaxy Store, OTA Nags & Telemetry)
```bash
./scripts/debloat_a12s.sh
```

## Critical Warning
**NEVER let the Magisk app "Direct Install" or overwrite `/dev/block/by-name/boot` with an unpatched `boot.img`.** Doing so restores the unpatched `skip_initramfs` check in `magiskinit` and brings back the 240s bootloop. Always patch new boot images with `scripts/patch_boot_2si.py` first.
