# Unbreakable Root & Rescue Plan — Samsung Galaxy A12s (`SM-A127M`, `A127MUBSEDXJ2`)

## Pre-Flight: Host USB & Download Mode Gates
1. **Host USB Prep (AMD AM4 / Artix Linux):**
   - Plug into a **USB 2.0 port** (or a **USB 2.0 hub**) on rear I/O.
   - Stop ModemManager & unload `cdc_acm`:
     ```bash
     sudo sv down modemmanager 2>/dev/null || sudo rc-service modemmanager stop 2>/dev/null || true
     sudo modprobe -r cdc_acm 2>/dev/null || true
     ```
2. **Force Download Mode (from dead/bootloop state):**
   - Plug USB cable into PC.
   - Hold **Volume Down + Power** for 8–10 seconds, then **immediately** hold **Volume Up + Volume Down** while USB is connected.
3. **Verify Download Mode Screen:**
   - **`OEM LOCK`:** Must be `OFF (U)` (unlocked).
   - **`KG STATE`:** Must be `00` / `Checking` / absent. **If `Broken` or `Prenormal`, STOP** at Phase 1 (stock only) and wait 168h online.
   - **`RP SWREV`:** Confirm bootloader binary is `E` (`U14`) or lower (never downgrade `BL`).
4. **Verify `odin4` sees the device:**
   ```bash
   sudo odin4 -l
   ```

---

## Phase 1: Unbrick to 100% Stock First (Mandatory Baseline)
Do **not** flash patched files onto a dead/bootlooping state. Restore a known-good baseline first:
```bash
cd "/home/lenda/Downloads/root a12"
sudo odin4 \
  -b BL_A127MUBSEDXJ2_QB87108357_REV00_user_low_ship_MULTI_CERT.tar.md5 \
  -a AP_A127MUBSEDXJ2_QB87108357_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS13.tar.md5 \
  -c CP_A127MUBSEDXJ2_CP27814743_QB87108357_REV00_user_low_ship_MULTI_CERT.tar.md5 \
  -s CSC_OWO_A127MOWOEDXJ3_QB87161996_REV00_user_low_ship_MULTI_CERT.tar.md5
```
- Boot to **Stock Recovery** (`Vol Up + Power` with USB connected) -> **Wipe data/factory reset** -> **Reboot system now**.
- Confirm it boots cleanly to One UI 5.

---

## Phase 2: Root (Official Magisk Full-AP Flow)
1. **Patch the full `AP` archive on the phone:**
   - Transfer `AP_A127MUBSEDXJ2_QB87108357_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS13.tar.md5` to `/sdcard/Download/`.
   - Open **Magisk** (`v27.0` — `Magisk.apk` in `/home/lenda/Downloads/root a12/`) -> **Install** -> **Select and Patch a File** -> select the `AP_*.tar.md5`.
   - Pull the output back with `adb pull /sdcard/Download/magisk_patched-*.tar` (never MTP).
2. **Flash `magisk_patched-*.tar` with `BL`, `CP`, and `CSC` (not `HOME_CSC`):**
   ```bash
   sudo odin4 \
     -b BL_A127MUBSEDXJ2_QB87108357_REV00_user_low_ship_MULTI_CERT.tar.md5 \
     -a magisk_patched-*.tar \
     -c CP_A127MUBSEDXJ2_CP27814743_QB87108357_REV00_user_low_ship_MULTI_CERT.tar.md5 \
     -s CSC_OWO_A127MOWOEDXJ3_QB87161996_REV00_user_low_ship_MULTI_CERT.tar.md5
   ```
3. **Mandatory Post-Flash Wipe:**
   - Immediately boot to **Stock Recovery** (`Vol Up + Power` with USB connected) -> **Wipe data/factory reset** -> **Reboot system now** (clears `/data` + `/metadata` FBE keys).

---

## Phase 3: Fallback (If Phase 2 Bootloops)
- **Quick restore:** Flash `stock_restore.tar` (`boot_stock.img` + `vbmeta_stock.img`) via `sudo odin4 -a "/home/lenda/Downloads/root a12/stock_restore.tar"` and wipe data in Recovery.
- **Full restore:** Re-run Phase 1 (`BL + AP + CP + CSC`).
