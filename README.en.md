# 237-6.6 Cloud Build

[简体中文](README.md) | **English**

Build 237-6.6 firmware for upstream MediaTek devices with GitHub Actions  
The default is the Netcore N60 Pro with the normal-power profile

Each build uses the `openwrt-24.10-6.6` branch of [padavanonly/immortalwrt-mt798x-mtwifi](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi)  
By default, the build follows upstream package selections and does not add extra sources or custom feeds

## Getting Started

1. Fork this repository, open `Actions`, and enable workflows
2. Select `编译固件（237-6.6）` (Build Firmware), then click `Run workflow`
3. Use the defaults in `build.conf`, or override the device ID and power profile for this run
4. Download the firmware from `Releases` or the run's `Artifacts` after a successful build

If repository policies prevent publishing a release, the build output can still be downloaded from Artifacts (retained for 14 days)

## Choose a Device

Run `查看机型清单` (List Devices) in Actions  
Copy a device ID from the run's `Summary` into the build's `device` field, for example `netcore_n60-pro`

Power profiles: `config` (use build.conf), `normal` (normal power), and `high` (high power)  
Each run builds one device

> [!IMPORTANT]
> The device list shows upstream build targets, not verified hardware compatibility  
> Some devices still reference `mt76` packages removed by 237 and may lack Wi-Fi drivers  
> Check the `.manifest` for packaged drivers  
>
> Verify hardware compatibility before selecting high power  
> As of 2026-12-22, the devices matching 237's [high-power template](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/c377f2a9263b499a6656a290481e19a9824629ea/defconfig/mt7975-ipailna-high-power.config) and current upstream device definitions are GL.iNet GL-MT6000, TP-Link TL-XDR6086, TL-XDR6088, Redmi AX6000 (`stock` only), Ruijie RG-X60 New, and Ruijie EW-6000GX Pro (both Ruijie models include default, `expand`, `stock`, and `ubootmod` variants)  
> This repository additionally enables the high-power template for the Netcore N60 Pro (although 237 renamed the original Netcore N60 Pro template to the generic `mt7975` template, it does not explicitly include a configuration entry for the N60 Pro)  
> These are configuration matches only and do not indicate that the devices have been tested on physical hardware

## Configuration

| File | Purpose |
| --- | --- |
| [build.conf](build.conf) | Default device and power profile |
| [packages.conf](packages.conf) | Package selection |
| [sources.conf](sources.conf) | Extra package source repository |
| [feeds.conf](feeds.conf) | Custom feeds |

Package options:

| Option | Meaning |
| --- | --- |
| `auto` | Follow upstream defaults (default) |
| `y` | Preinstall |
| `m` | Build a standalone IPK without preinstalling |
| `n` | Do not preinstall |

Change only the packages you want to customize  
See the `.manifest` for the actual list of preinstalled packages

## Advanced Configuration

<details>
<summary>Device and power templates</summary>

The device list is generated from the checked-out 237 source  
Run List Devices again after upstream adds a device  
For devices with multiple flash layouts or bootloader variants, select the profile that matches your hardware

Normal power uses `defconfig/mt7986-ax6000.config` for the N60 Pro  
Other devices use an upstream template that lists their ID when available, or the device and subtarget defaults  
High power uses `defconfig/mt7975-ipailna-high-power.config` and is available for the N60 Pro and Filogic profiles explicitly listed in that template  
Verify hardware compatibility before selecting it

</details>

<details>
<summary>Standalone packages and dependency checks</summary>

You can add packages beyond the commonly used entries in `packages.conf`  
If a package requested as `y` or `m` is unavailable or cannot be selected as requested, the build stops with an error  
The build also stops if a package set to `n` is forced to be preinstalled by a dependency

Set a package to `m` in `packages.conf` to build a matching standalone installation package alongside the firmware without preinstalling that package  
The `optional-packages.tar.gz` build output contains packages selected as `m`, including their modular dependencies  
The archive is generated only when `m` is explicitly requested, and this feature is disabled by default

Use kernel modules with the firmware from the same build

</details>

<details>
<summary>Extra package source</summary>

Add one public HTTPS Git repository URL on a single line in [`sources.conf`](sources.conf)  
Optionally add a branch, tag, or full commit SHA after a space  
Omit the revision to use the repository's default branch  
Lines beginning with `#` are comments  
The file contains only comments by default, so the download is skipped

The source goes in `openwrt/package/custom-source`  
The repository must provide OpenWrt package definitions compatible with the firmware build  
Use `packages.conf` to select packages for preinstallation or standalone builds  
The repository URL, requested revision, and resolved commit SHA are recorded in `source-info.txt`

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

</details>

<details>
<summary>Custom feeds</summary>

Add one public OpenWrt feed per line in [`feeds.conf`](feeds.conf)  
Choose a unique name that upstream does not already use  
With an empty or comment-only file, the build uses the upstream feeds

```text
src-git my_packages https://github.com/owner/openwrt-packages.git;main
```

Use `src-git` or `src-git-full`  
Append `;branch` to select a branch, or `^full-commit-SHA` to pin a revision  
The workflow appends these entries to the upstream feeds before updating and installing them  
Select packages for preinstallation or standalone builds in `packages.conf`  
The resolved custom feed commits are recorded in `source-info.txt`

Use `feeds.conf` for repositories organized as OpenWrt feeds  
Use `sources.conf` to clone an individual package repository into `package/custom-source`

</details>

<details>
<summary>Upstream default component sources</summary>

`auto` means that upstream settings are not overridden; it does not force the component to be preinstalled  
Each build uses the latest source code, and the default components are determined by the following configurations and package dependencies:

| Upstream configuration | Contents |
| --- | --- |
| [include/target.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/include/target.mk) | Core OpenWrt components |
| [target/linux/mediatek/Makefile](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/Makefile) | Default MTK components, such as `luci-app-ttyd`, `kmod-nft-tproxy`, and `kmod-nft-socket` |
| [target/linux/mediatek/filogic/target.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/filogic/target.mk) | Default components for the Filogic subtarget |
| [defconfig](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/tree/openwrt-24.10-6.6/defconfig) | 237 normal-power and high-power profiles, including EQoS, TurboACC, and proprietary wireless management components |
| [target/linux/mediatek/image/filogic.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/image/filogic.mk) | Filogic device definitions and device-specific packages |

</details>

## Firmware and Flashing

Choose images according to your device, partition layout, and boot environment  
Do not interchange initramfs, BL2, FIP, and sysupgrade images  
Back up your configuration before flashing  
Keeping an old configuration when upgrading across kernel versions is not recommended  
Each Release also includes source version information, a package manifest, and checksums

## Acknowledgments

- [moshanghuakai01/237-6.6](https://github.com/moshanghuakai01/237-6.6)
- [P3TERX/Actions-OpenWrt](https://github.com/P3TERX/Actions-OpenWrt)
- [padavanonly/immortalwrt-mt798x-mtwifi](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi)

This repository provides only automated build tools for 237-6.6 firmware  
The build scripts are licensed under the MIT License  
Upstream source code and individual components of the resulting firmware remain subject to their respective licenses
