# N60 Pro · 237 6.6 云编译

针对磊科 N60 Pro 的 GitHub Actions 编译仓库。每次手动构建都会读取 [padavanonly/immortalwrt-mt798x-6.6](https://github.com/padavanonly/immortalwrt-mt798x-6.6) 的 `openwrt-24.10-6.6` 分支及其默认软件源。

默认保留237、MTK和机型原有的配置，仅选中 N60 Pro，不附加第三方插件、不修改无线驱动、不添加软件源。

## 开始编译

1. 如果这是刚 Fork 的仓库，进入 **Actions** 并启用工作流。
2. 选择 **Build N60 Pro (237 6.6)**，点击 **Run workflow**。
3. 默认使用 `build.conf` 中的功率设置，也可在运行界面临时选择普通或高功率模板。
4. 成功后在 **Releases** 下载固件，也可从本次运行的 **Artifacts** 下载。

不需要额外配置个人 Token。工作流使用 GitHub 自动提供的 GITHUB_TOKEN 发布 Release；若仓库策略禁止发布，编译产物仍可通过 Artifacts 下载。

## 配置

| 文件 | 作用 |
| --- | --- |
| `build.conf` | 默认功率模板：`normal` 或 `high` |
| `packages.conf` | 软件包增减：`auto` / `y` / `n` |
| `.github/workflows/build.yml` | 编译流程，一般无需修改 |

- `auto`：不覆盖上游默认设置。全部为 auto 就是原版软件包选择。
- `y`：选择软件包；如果软件包不存在或无法选中，停止编译并提示。
- `n`：禁止选中软件包；如果被其他依赖强制选回，停止编译并提示。
- 文件中列出的项目只是便于调整的常用项，不是完整软件包列表；可以自行添加其他上游软件包。实际预装列表以 Release 中的 `.manifest` 为准。
- 普通功率使用 `defconfig/mt7986-ax6000.config`；高功率使用 `defconfig/mt7975-ipailna-high-power.config`。高功率模板不代表无线效果必然更好。

默认不会额外修改 feeds。上游没有的插件需自行添加适配的源码后再选择，不能仅靠软件包名称安装。OpenClash 可在刷机后安装；内核模块版本应与本次固件一致。

## 固件文件

按实际机型、分区布局和现有引导环境选择镜像；不要把 initramfs、BL2、FIP 与 sysupgrade 混用。刷机前备份配置，跨内核升级不要直接保留旧配置。每次 Release 同时提供源码版本、软件包清单及校验信息。

## 致谢

- [P3TERX/Actions-OpenWrt](https://github.com/P3TERX/Actions-OpenWrt)
- [moshanghuakai01/237-6.6](https://github.com/moshanghuakai01/237-6.6)
- [padavanonly/immortalwrt-mt798x-6.6](https://github.com/padavanonly/immortalwrt-mt798x-6.6)

本仓库的编译模板遵循原 MIT 许可证；固件及其组件各自遵循相应的许可证。
