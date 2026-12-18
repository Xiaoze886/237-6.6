# N60 Pro 237-6.6云编译

**简体中文** | [English](README.en.md)

针对磊科N60 Pro的GitHub Actions编译仓库。每次手动编译都会读取[padavanonly/immortalwrt-mt798x-6.6](https://github.com/padavanonly/immortalwrt-mt798x-6.6)的`openwrt-24.10-6.6`分支及其默认软件源。

默认保留237、MTK和机型原有配置，仅选中N60 Pro，不预装第三方插件、不修改无线驱动、不添加软件源。

## 开始编译

1. Fork仓库后，进入`Actions`并启用工作流。
2. 选择`编译N60 Pro（237-6.6）`，点击`Run workflow`。
3. 默认使用`build.conf`中的功率设置，也可在运行界面临时选择普通功率或高功率模板。
4. 编译成功后，在`Releases`中下载固件，也可从本次运行的`Artifacts`中下载。

若仓库策略禁止发布，编译产物仍可通过Artifacts下载。

## 配置

| 文件 | 作用 |
| --- | --- |
| `build.conf` | 默认功率模板：`normal`或`high` |
| `packages.conf` | 软件包增减：`auto`、`y`、`m`、`n` |
| `.github/workflows/build.yml` | 编译流程，一般无需修改 |

- `auto`：遵循上游默认配置。全部设为`auto`时保留原版软件包选择。
- `y`：预装软件包。如果软件包不存在或无法选中，停止编译并提示。
- `m`：随固件编译为独立`.ipk`软件包，但不预装进固件。如果无法选中或被依赖强制预装，停止编译并提示。
- `n`：不预装软件包。如果被其他依赖强制预装，停止编译并提示。
- 文件中列出的只是常用软件包，可自行添加其他上游软件包。实际预装列表以Release中的`.manifest`文件为准。
- 普通功率使用`defconfig/mt7986-ax6000.config`，高功率使用`defconfig/mt7975-ipailna-high-power.config`。高功率模板不代表无线效果必然更好。

### 独立软件包

在`packages.conf`中将需要的软件包设为`m`，即可在保持固件原有配置的同时生成匹配本次编译内核的安装包。编译产物中的`optional-packages.tar.gz`包含最终选为`m`的软件包及相应的模块依赖；只有显式启用`m`后才会生成该压缩包。默认不开启。

例如，要单独生成OAF相关软件包，先在Actions的运行界面勾选`添加OAF源码（不自动预装）`。此选项会克隆[OpenAppFilter](https://github.com/destan19/OpenAppFilter)的`v6.1.7`源码（对应官方OpenWrt 24.10系列），默认不勾选。再取消`packages.conf`中以下配置的注释：

```ini
kmod-oaf=m
appfilter=m
luci-app-oaf=m
```

仅勾选源码选项不会编译或预装OAF；软件包模式仍由`packages.conf`控制。启用后，`source-info.txt`会记录OAF的源码版本。内核模块应与对应的固件使用，不要混装不同编译版本的内核模块。

### 默认组件来源

`auto`表示不覆盖上游设置，并不强制预装该组件。每次编译都会读取最新源码，默认组件由以下配置及软件包依赖共同决定：

| 上游配置 | 内容 |
| --- | --- |
| [include/target.mk](https://github.com/padavanonly/immortalwrt-mt798x-6.6/blob/openwrt-24.10-6.6/include/target.mk) | OpenWrt基础组件 |
| [target/linux/mediatek/Makefile](https://github.com/padavanonly/immortalwrt-mt798x-6.6/blob/openwrt-24.10-6.6/target/linux/mediatek/Makefile) | MTK默认组件，如`luci-app-ttyd`、`kmod-nft-tproxy`、`kmod-nft-socket` |
| [target/linux/mediatek/filogic/target.mk](https://github.com/padavanonly/immortalwrt-mt798x-6.6/blob/openwrt-24.10-6.6/target/linux/mediatek/filogic/target.mk) | Filogic子平台默认组件 |
| [defconfig](https://github.com/padavanonly/immortalwrt-mt798x-6.6/tree/openwrt-24.10-6.6/defconfig) | 237的普通功率或高功率模板，如EQoS、TurboACC、闭源无线管理组件 |
| [target/linux/mediatek/image/filogic.mk](https://github.com/padavanonly/immortalwrt-mt798x-6.6/blob/openwrt-24.10-6.6/target/linux/mediatek/image/filogic.mk) | N60 Pro专用机型定义与软件包 |

### 软件源

默认不会额外修改feeds。OAF源码可通过Actions中的可选项添加；其他上游没有的插件需自行添加适配源码后再选择，不能仅靠软件包名称预装或编译独立软件包。

## 固件文件

根据机型、分区布局及引导环境选择镜像，不要混用initramfs、BL2、FIP和sysupgrade镜像。刷机前备份配置，跨内核升级不建议直接保留旧配置。每次Release同时提供源码版本、软件包清单及校验信息。

## 致谢

- [moshanghuakai01/237-6.6](https://github.com/moshanghuakai01/237-6.6)
- [P3TERX/Actions-OpenWrt](https://github.com/P3TERX/Actions-OpenWrt)
- [padavanonly/immortalwrt-mt798x-6.6](https://github.com/padavanonly/immortalwrt-mt798x-6.6)

本仓库仅提供237-6.6固件的自动编译工具，编译脚本采用MIT许可证，上游源码及生成固件中的各组件遵循各自的许可证。
