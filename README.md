# N60 Pro 237-6.6云编译

针对磊科N60 Pro的GitHub Actions编译仓库。每次手动编译都会读取[padavanonly/immortalwrt-mt798x-6.6](https://github.com/padavanonly/immortalwrt-mt798x-6.6)的`openwrt-24.10-6.6`分支及其默认软件源。

默认保留237、MTK和机型原有配置，仅选中N60 Pro，不预装第三方插件、不修改无线驱动、不添加软件源。

## 开始编译

1. Fork仓库后，进入`Actions`并启用工作流。
2. 选择`Build N60 Pro (237-6.6)`，点击`Run workflow`。
3. 默认使用`build.conf`中的功率设置，也可在运行界面临时选择普通功率或高功率模板。
4. 编译成功后，在`Releases`中下载固件，也可从本次运行的`Artifacts`中下载。

无需配置个人访问令牌（PAT）。工作流使用GitHub自动提供的`GITHUB_TOKEN`发布Release；若仓库策略禁止发布，编译产物仍可通过Artifacts下载。

## 配置

| 文件 | 作用 |
| --- | --- |
| `build.conf` | 默认功率模板：`normal`或`high` |
| `packages.conf` | 软件包增减：`auto`、`y`、`n` |
| `.github/workflows/build.yml` | 编译流程，一般无需修改 |

- `auto`：遵循上游默认配置。全部设为`auto`时保留原版软件包选择。
- `y`：预装软件包。如果软件包不存在或无法选中，停止编译并提示。
- `n`：不预装软件包。如果被其他依赖强制选回，停止编译并提示。
- 文件中列出的只是常用软件包，可自行添加其他上游软件包。实际预装列表以Release中的`.manifest`文件为准。
- 普通功率使用`defconfig/mt7986-ax6000.config`，高功率使用`defconfig/mt7975-ipailna-high-power.config`。高功率模板不代表无线效果必然更好。

默认不会额外修改feeds。上游没有的插件需自行添加适配源码后再选择，不能仅靠软件包名称预装。OpenClash可在刷机后安装，内核模块版本需与本次固件一致。

## 固件文件

根据机型、分区布局及引导环境选择镜像，不要混用initramfs、BL2、FIP和sysupgrade镜像。刷机前备份配置，跨内核升级不建议直接保留旧配置。每次Release同时提供源码版本、软件包清单及校验信息。

## 致谢

- [P3TERX/Actions-OpenWrt](https://github.com/P3TERX/Actions-OpenWrt)
- [moshanghuakai01/237-6.6](https://github.com/moshanghuakai01/237-6.6)
- [padavanonly/immortalwrt-mt798x-6.6](https://github.com/padavanonly/immortalwrt-mt798x-6.6)

本仓库的编译模板遵循原MIT许可证，固件及其组件各自遵循相应的许可证。
