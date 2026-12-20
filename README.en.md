# 237-6.6 Cloud Build

[简体中文](README.md) | **English**

Build firmware for MediaTek devices supported by 237 using GitHub Actions. The default device is the Netcore N60 Pro. Each manual build uses the `openwrt-24.10-6.6` branch of [padavanonly/immortalwrt-mt798x-mtwifi](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi) and its default feeds.

The default uses the normal-power N60 Pro template and upstream package selections. Extra sources and custom feeds are disabled by default.

## Getting Started

1. Fork this repository, open `Actions`, and enable workflows.
2. Select `编译固件（237-6.6）` (Build Firmware) and click `Run workflow`.
3. The default device and power profile come from `build.conf`. Override either when starting a run.
4. Once the build succeeds, download the firmware from `Releases` or from the `Artifacts` of the workflow run.

If repository policies prevent publishing a release, the build output will still be available as Artifacts.

## Choose a Device

Enter `list` in the Actions `device` field and open the run's `Summary` to see the current upstream device list. This run only lists devices. To build, use an ID such as `netcore_n60-pro`. Use the full `filogic/netcore_n60-pro` form to distinguish duplicate IDs across subtargets.

Each run reads the MediaTek device list from the checked-out 237 source. Run `list` again after upstream adds a device. Each firmware run builds one profile. For devices with multiple flash layouts or bootloader variants, select the profile that matches your hardware.

Normal power uses `defconfig/mt7986-ax6000.config` for the N60 Pro. Other devices use an upstream template that lists their ID when available, or the device and subtarget defaults. High power uses `defconfig/mt7975-ipailna-high-power.config` and is available for the N60 Pro and Filogic profiles explicitly listed in that template. Verify hardware compatibility before selecting it.

## Configuration

| File | Purpose |
| --- | --- |
| `build.conf` | Default device (`DEVICE`) and power profile (`POWER_PROFILE`) |
| `packages.conf` | Package selection: `auto`, `y`, `m`, or `n` |
| `sources.conf` | Optional extra package source repository and revision |
| `feeds.conf` | Optional custom feeds, one per line |
| `.github/workflows/build.yml` | Build workflow; normally no changes are required |

- `auto`: Follow upstream defaults. Setting all entries to `auto` preserves the original package selection.
- `y`: Preinstall the package. If it is unavailable or cannot be selected, the build stops with an error.
- `m`: Build the package as a standalone `.ipk` alongside the firmware, without preinstalling it. If it cannot be selected or is forced to be built into the firmware by a dependency, the build stops with an error.
- `n`: Do not preinstall the package. If a dependency forces it to be preinstalled, the build stops with an error.
- The file lists commonly used packages only. You can add other upstream packages as needed. See the `.manifest` file in the Release for the actual list of preinstalled packages.

### Standalone Packages

Set a package to `m` in `packages.conf` to build a matching installation package alongside the firmware while preserving the original firmware configuration. The `optional-packages.tar.gz` build output contains packages selected as `m`, including their modular dependencies. The archive is generated only when `m` is explicitly requested, and this feature is disabled by default.

Use kernel modules with the firmware from the same build.

### Download Extra Package Source

Add one public HTTPS Git repository URL on a single line in [`sources.conf`](sources.conf). Optionally add a branch, tag, or full commit SHA after a space. Omit the revision to use the repository's default branch. Lines beginning with `#` are comments. The file contains only comments by default, so the download is skipped.

The source goes in `openwrt/package/custom-source`. The repository must provide OpenWrt package definitions compatible with the firmware build. Use `packages.conf` to select packages for preinstallation or standalone builds. The repository URL, requested revision, and resolved commit SHA are recorded in `source-info.txt`.

For example, to try building standalone OpenAppFilter packages, add this line to `sources.conf`:

```text
https://github.com/destan19/OpenAppFilter v6.1.7
```

Then add these settings to `packages.conf`:

```ini
kmod-oaf=m
appfilter=m
luci-app-oaf=m
```

### Default Component Sources

`auto` means that upstream settings are not overridden; it does not force the component to be preinstalled. Each build uses the latest source code, and the default components are determined by the following configurations and package dependencies:

| Upstream configuration | Contents |
| --- | --- |
| [include/target.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/include/target.mk) | Core OpenWrt components |
| [target/linux/mediatek/Makefile](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/Makefile) | Default MTK components, such as `luci-app-ttyd`, `kmod-nft-tproxy`, and `kmod-nft-socket` |
| [target/linux/mediatek/filogic/target.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/filogic/target.mk) | Default components for the Filogic subtarget |
| [defconfig](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/tree/openwrt-24.10-6.6/defconfig) | 237 normal-power and high-power profiles, including EQoS, TurboACC, and proprietary wireless management components |
| [target/linux/mediatek/image/filogic.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/image/filogic.mk) | Filogic device definitions and device-specific packages |

### Feeds

Add one public OpenWrt feed per line in [`feeds.conf`](feeds.conf). Choose a unique name that upstream does not already use. With an empty or comment-only file, the build uses the upstream feeds.

```text
src-git my_packages https://github.com/owner/openwrt-packages.git;main
```

Use `src-git` or `src-git-full`. Append `;branch` to select a branch, or `^full-commit-SHA` to pin a revision. The workflow appends these entries to the upstream feeds before updating and installing them. Select packages for preinstallation or standalone builds in `packages.conf`. The resolved custom feed commits are recorded in `source-info.txt`.

Use `feeds.conf` for repositories organized as OpenWrt feeds. Use `sources.conf` to clone an individual package repository into `package/custom-source`.

## Firmware Files

Choose images according to your device, partition layout, and boot environment. Do not interchange initramfs, BL2, FIP, and sysupgrade images. Back up your configuration before flashing. Keeping an old configuration when upgrading across kernel versions is not recommended. Each Release also includes source version information, a package manifest, and checksums.

## Acknowledgments

- [moshanghuakai01/237-6.6](https://github.com/moshanghuakai01/237-6.6)
- [P3TERX/Actions-OpenWrt](https://github.com/P3TERX/Actions-OpenWrt)
- [padavanonly/immortalwrt-mt798x-mtwifi](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi)

This repository provides only automated build tools for 237-6.6 firmware. The build scripts are licensed under the MIT License. Upstream source code and individual components of the resulting firmware remain subject to their respective licenses.
