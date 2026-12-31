# tb522fuPkg (draft, copied from pianoPkg)

This directory is a **renamed copy** of `refs/piano-uefi/uefi/pianoPkg` (the Xiaomi Pad 8 Pro UEFI platform
package, branch `unixnu`) prepared as the starting point for the TB522FU (Lenovo Legion Y900 13) UEFI port.

## What was done

- Copied `uefi/pianoPkg` -> `tb522fuPkg` and `uefi/piano.toml` -> `tb522fu.toml`
- Mechanical rename: `piano` -> `tb522fu`, `Piano` -> `Tb522fu`, `PIANO` -> `TB522FU`
- **MemoryMapLib.c** regenerated from TB522FU's own `xbl_config_a` (/soc/memorymap + /soc/registermap, 41 regions,
  `facts/tb522fu/memmap_descriptors.c`, tool `tools/gen_memmap.py`); enum mapping cross-checked against piano's table.
  `DXE_Heap` trimmed by 1 MiB and the tail reserved as `Tb522fu_Log` (0xD7F00000, matches `Tb522fuLog.h`)
- **tb522fu.toml** `[uefi_fd]` set to the XBL `UEFI_FD` region: base `0xA7000000`, size `0x400000`
- **tb522fu.dsc**: `PcdSmbiosSystemManufacturer` `Xiaomi` -> `Lenovo`; `PcdFrameBufferWidth/Height` 3200/2136 -> 3840/2560
- **Tb522fuMenu.c / ScaledFb.c**: layout rescaled from the 3200x2136 panel to the TB522FU 3840x2560 panel
- **DeviceBuild.py**: platform paths `Platforms/Xiaomi` -> `Platforms/Lenovo`
- **Binaries from PABL-FB**: `tools/pabl_to_binaries.py` built `Binaries/tb522fu/QcomPkg/Drivers/<Name>/` (144 DXEs with
  `.efi` + `.depex` + generated `.inf`), `Binaries/tb522fu/RawFiles/` (78 RAW files incl. the three TB522FU panel XMLs)
  and `Binaries/tb522fu/RAW.inc` from the PABL-FB FV (`facts/tb522fu/pabl_inner_fv.bin`)
- **Gap**: the piano-derived `Include/DXE.inc`, `Include/APRIORI.inc`, `tb522fu.dsc`/`.fdf` reference 53 driver names;
  36 resolve, 17 do not exist under those names in the PABL-FB set (`CPRDxe`, `ChipInfo`, `DALSys`, `DALTLMM`,
  `DisplayDxe`, `EnvDxeEnhanced`, `FeatureEnablerDxe`, `GlinkDxe`, `HALIOMMU`, `HWIODxeDriver`, `I2C`,
  `PlatformInfoDxeDriver`, `Qup`, `RscDxe`, `SPI`, `SPMI`, `XhciPciEmulation` — see `facts/tb522fu/binaries_gap.md`)

- **Driver list aligned**: `Include/DXE.inc`, `Include/APRIORI.inc`, `tb522fu.dsc`, `tb522fu.fdf` now reference the
  PABL-FB driver names (`EnvDxe`, `ChipInfoDxe`, `PlatformInfoDxe`, `DALSYSDxe`, `HALIOMMUDxe`, `HWIODxe`, `I2CDxe`,
  `TLMMDxe`, `QupDxe`, `SPMIDxe`, `SPIDxe`, `DisplayEngine`, `XhciPciEmulationDxe`); every active
  `Binaries/tb522fu/QcomPkg/Drivers/*/*.inf` reference resolves to a file. `RscDxe`, `CPRDxe`, `FeatureEnablerDxe`,
  `GlinkDxe` are absent from the PABL-FB set and are commented out (`# not in PABL-FB FV`)

- **SMBIOS identity fixed** in `tb522fu.dsc`: `PcdSmbiosSystemModel` `Pad 8 Pro` -> `Legion Y900 13`,
  `RetailModel`/`RetailSku`/`BoardModel` -> `TB522FU`

## What is NOT done (must be fixed before building/flashing)

1. **tb522fu.toml** FD base/size follow the XBL region but have not been validated by a build or boot; the FD build
   output must fit 0x400000.
2. **PlatformSecLib / KeypadDeviceLib / DeviceBootManagerLib / ConfigurationMapLib** still contain piano-specific GPIO,
   SMMU, DTB-patching and menu constants.
3. **Missing drivers** (`RscDxe`, `CPRDxe`, `FeatureEnablerDxe`, `GlinkDxe`) may still be needed at runtime.
4. None of this has been built or booted.

## Reference

- `refs/piano-uefi/uefi/pianoPkg` — source of this copy
- `TB522FU_prepare/src/pabl/docs_*.md` — PABL-FB (a Mu-Silicium / PakalaPkg UEFI build for TB522FU that already
  runs on the device: memory map, display init, UFS, fastboot, ESP boot)
