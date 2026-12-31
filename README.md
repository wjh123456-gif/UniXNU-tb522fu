# UniXNU-tb522fu

UniXNU device repository **skeleton** for the Lenovo Legion Y900 13 (TB522FU, SM8750P / Snapdragon 8 Elite).

> **STATUS: bring-up skeleton, NOT bootable yet.** No image has been built or flashed from this repository.
> The gate is a board-level UEFI firmware (Mu-Silicium platform package) for TB522FU, which does not exist yet.

## What is verified (2026-12-30)

- `./unixnu defconfig tb522fu_defconfig -D <this repo>` resolves the device profile (arch `arm64e`, SoC `SM8750`
  via `UniXNU-sm8750-common`, OS profile `macos-27.3-26C5035r`, device layer from `board.toml`).
- `./unixnu status --json -D <this repo>` returns `configured: true` with the expected component list and profile
  chain (requires `patches/xnu/series`, present but empty).
- `scripts/porting-record.py check --device <this repo>` -> `tb522fu: 14 structured areas checked`.
- `dts/tb522fu.dts` compiles with dtc 1.8.1 (MSYS2 build in `tools/dtc/`, run via `cmd //c "dtc.exe ..."`):
  `dtc -I dts -O dtb -i refs/UniXNU-sm8750-common/dts -o facts/tb522fu/tb522fu.dtb UniXNU-tb522fu/dts/tb522fu.dts`
  -> 4,832 B DTB, no warnings; 8 CPUs okay, memory window `0x8c0000000+0x240000000`, 4 reserved-memory nodes.

## Hardware facts measured on the device (adb, non-root, 2026-12-30)

| Item | Value |
| --- | --- |
| Model / device | Lenovo TB522FU (HyperOS port reports `shuntian`) |
| SoC | SM8750P, `soc_id=639`, Adreno 830 v2, 8 Oryon cores |
| RAM | 12 GiB SKU (`MemTotal 11652016 kB`) |
| Display | 3840x2560 144 Hz; cmdline panel `qcom,mdss_dsi_panel_mojito_boe_nt36536e_38_dvt2`; DRM `DSI-1` + `DP-1` |
| Touch | Novatek (`NVTCapacitiveTouchScreen`) + Novatek pen (`NVTCapacitivePen`) |
| Storage | UFS 4.1, 256 GB SKU; Virtual A/B, current slot `_a` |
| Partitions | `super` 23.0 GiB, `userdata` 209.6 GiB, `boot_a` 96 MiB, `init_boot_a` 8 MiB, `vendor_boot_a` 96 MiB, `dtbo_a` 50 MiB |
| Kernel (current) | 6.6.139-android15, `androidboot.selinux=permissive` |
| Stock DTBO | `dtbo_a.img` holds 76 FDTs (Kera/Sun/SunP/Tuna QRD/MTP/CDP variants); board DTB for TB522FU not yet identified |

## What is still TODO (blocking)

1. **TB522FU UEFI package** (`tb522fuPkg`): Mu-Silicium platform port — the boot gate.
2. **Live device tree** of TB522FU: read `/proc/device-tree` as root (TWRP) to replace the piano placeholder
   values in `dts/tb522fu.dts` (memory window, reserved-memory, CPU clusters, panel/touch nodes).
3. **Board drivers**: panel (BOE + Novatek NT36536E), touch, Wi-Fi/BT, audio, thermal — port from SM8750 references.
4. **GPU**: DirectMetal / Adreno 830 stack (reusable from the piano reference once display bring-up works).
5. **Payload / identity / userland**: configure `payload`, ADT and macOS IPSW once the boot chain is alive.

## References

- UniXNU: https://github.com/UniXNU/UniXNU
- SM8750 SoC layer: https://github.com/IssacL04/UniXNU-sm8750-common (pinned in `feeds.toml`)
- SM8750 tablet reference (piano): https://github.com/lenzhang/UniXNU-xiaomipad8pro
- SM8750 tablet reference (erhai): https://github.com/yzddmr6/onepluspad-2pro-macos
