#!/usr/bin/env python3
"""Patch Magisk-patched SM-A127M boot.img to force Two-Stage Init (2SI).

Samsung Exynos 850 sboot (A127MUBSEDXJ2, Binary E / U14) injects
`skip_initramfs` into /proc/cmdline without `androidboot.force_normal_boot=1`.
Magisk v27.0's magiskinit misdetects the Android 13 Dynamic Partition device as
Legacy SAR and hangs forever in openat("/dev/block/...") until khungtaskd
panics at 242s.

Replacing `skip_initramfs\\x00` -> `xxxx_initramfs\\x00` inside `init`
(magiskinit) in ramdisk.cpio forces `is_two_stage = true` without altering
kernel cmdline.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OLD_BYTES = b"skip_initramfs\x00"
NEW_BYTES = b"xxxx_initramfs\x00"


def run(cmd: list[str], cwd: Path) -> None:
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.stderr.write(f"Command failed: {' '.join(cmd)}\n{res.stdout}\n{res.stderr}\n")
        sys.exit(res.returncode)


def main() -> None:
    ap = argparse.ArgumentParser(description="Patch Magisk boot.img for SM-A127M 2SI boot")
    ap.add_argument("input_boot", type=Path, help="Input Magisk-patched boot.img")
    ap.add_argument("output_boot", type=Path, help="Output 2SI-patched boot.img")
    ap.add_argument(
        "--magiskboot",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "files" / "magiskboot",
        help="Path to magiskboot binary",
    )
    args = ap.parse_args()

    in_boot = args.input_boot.resolve()
    out_boot = args.output_boot.resolve()
    magiskboot = args.magiskboot.resolve()

    if not in_boot.is_file():
        sys.exit(f"Input boot image not found: {in_boot}")
    if not magiskboot.is_file():
        sys.exit(f"magiskboot binary not found: {magiskboot}")

    orig_size = in_boot.stat().st_size

    with tempfile.TemporaryDirectory(prefix="a12_2si_") as tmp:
        work = Path(tmp)
        shutil.copy2(in_boot, work / "boot.img")

        run([str(magiskboot), "unpack", "boot.img"], cwd=work)
        ramdisk = work / "ramdisk.cpio"
        if not ramdisk.is_file():
            sys.exit("ramdisk.cpio not found after magiskboot unpack")

        run([str(magiskboot), "cpio", "ramdisk.cpio", "extract init init.bin"], cwd=work)
        init_path = work / "init.bin"
        data = init_path.read_bytes()

        count = data.count(OLD_BYTES)
        if count == 0:
            sys.exit("Pattern skip_initramfs\\x00 not found in init (already patched or different Magisk?)")
        if count != 1:
            sys.exit(f"Expected 1 occurrence of skip_initramfs\\x00, found {count}")

        offset = data.index(OLD_BYTES)
        patched = data.replace(OLD_BYTES, NEW_BYTES, 1)
        assert len(patched) == len(data)
        assert OLD_BYTES not in patched
        init_path.write_bytes(patched)
        print(f"Patched init at offset 0x{offset:x}: skip_initramfs -> xxxx_initramfs")

        run([str(magiskboot), "cpio", "ramdisk.cpio", "add 0750 init init.bin"], cwd=work)
        run([str(magiskboot), "repack", "boot.img", "boot_out.img"], cwd=work)

        repacked = work / "boot_out.img"
        if repacked.stat().st_size != orig_size:
            sys.exit(f"Size mismatch: input={orig_size}, output={repacked.stat().st_size}")

        out_boot.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repacked, out_boot)
        print(f"Wrote {out_boot} ({orig_size} bytes)")


if __name__ == "__main__":
    main()
