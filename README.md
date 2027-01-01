# 237-6.6云编译

**简体中文** | [English](README.en.md)

基于GitHub Actions的237-6.6固件云编译工具，支持237上游MediaTek机型，默认为磊科N60 Pro普通功率版

每次编译使用[padavanonly/immortalwrt-mt798x-mtwifi](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi)的`openwrt-24.10-6.6`分支  
默认遵循上游软件包配置，额外源码和自定义软件源默认关闭

## 开始编译

1. Fork本仓库，进入`Actions`并启用工作流
2. 选择`编译固件（237-6.6）`，点击`Run workflow`
3. 默认读取`build.conf`，也可临时指定机型ID及功率
4. 编译成功后，在`Releases`或本次运行的`Artifacts`中下载固件

若仓库策略禁止发布，仍可从本次运行的Artifacts下载编译产物（保留14天）

## 选择机型

运行Actions中的`查看机型清单`，在本次运行的`Summary`中找到机型ID并填入编译界面的`device`栏，例如`netcore_n60-pro`

功率选项：`config`（读取build.conf）、`normal`（普通功率）、`high`（高功率）  
每次只编译一个机型

> [!IMPORTANT]
> 机型清单为上游可选编译目标，不代表所有机型都已验证  
> 部分机型仍引用237已移除的`mt76`软件包，固件可能缺少Wi-Fi驱动  
> 实际打包的驱动以`.manifest`为准  
>
> 选择高功率前请确认硬件适配
> 截至2026-12-22，237的[高功率模板](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/c377f2a9263b499a6656a290481e19a9824629ea/defconfig/mt7975-ipailna-high-power.config)与当前机型定义匹配的机型：GL.iNet GL-MT6000、TP-Link TL-XDR6086、TL-XDR6088、Redmi AX6000（仅`stock`版）、锐捷RG-X60 New、锐捷EW-6000GX Pro（锐捷两款均包含默认、`expand`、`stock`和`ubootmod`版本）  
> 本仓库另为磊科N60 Pro提供高功率模板支持（因为237的模板虽然是从磊科N60 Pro改名成mt7975通用的，但代码本身却没有包含N60的适配定义）  
> 以上仅为配置匹配结果，不代表已通过实机验证

## 自定义配置

| 文件 | 用途 |
| --- | --- |
| [build.conf](build.conf) | 默认机型、功率 |
| [packages.conf](packages.conf) | 软件包增减 |
| [sources.conf](sources.conf) | 额外软件包源码 |
| [feeds.conf](feeds.conf) | 自定义软件源 |

软件包选项：

| 选项 | 含义 |
| --- | --- |
| `auto` | 遵循上游配置（默认） |
| `y` | 预装 |
| `m` | 编译独立IPK，不预装 |
| `n` | 不预装 |

只需修改想要调整的项目，其他保持默认即可  
实际预装的软件包以`.manifest`为准

## 进阶配置

<details>
<summary>机型与功率模板</summary>

机型清单从当次检出的237源码读取  
上游新增机型后，重新运行`查看机型清单`即可  
若同一机型存在多个分区或引导版本，请选择与设备实际布局一致的条目

普通功率会给N60 Pro使用`defconfig/mt7986-ax6000.config`，其他机型优先使用上游模板中列有该机型的配置  
没有匹配模板时，使用上游该机型和子平台的默认配置  
高功率使用`defconfig/mt7975-ipailna-high-power.config`，可用于N60 Pro及该模板明确列出的Filogic机型  
选择高功率前请确认硬件适配

</details>

<details>
<summary>独立软件包与依赖检查</summary>

软件包可自行添加，不限于`packages.conf`列出的常用项目  
设为`y`或`m`的项目不存在或无法按要求选中时，编译会停止并提示  
设为`n`但被依赖强制预装时，编译也会停止

在`packages.conf`中将需要的软件包设为`m`，即可生成匹配本次编译内核的独立安装包，而不将该软件包预装进固件  
编译产物中的`optional-packages.tar.gz`包含最终选为`m`的软件包及相应的模块依赖；只有显式启用`m`后才会生成该压缩包  
默认不开启

内核模块应与对应的固件使用，避免混装不同编译版本的内核模块

</details>

<details>
<summary>额外软件包源码</summary>

在[`sources.conf`](sources.conf)中填写一行公开的Git仓库地址，使用HTTPS协议  
可以在地址后用空格加上分支、标签或完整提交SHA，省略版本时使用仓库默认分支  
以`#`开头的行是注释，默认只有注释，编译时会跳过下载

源码会下载到`openwrt/package/custom-source`  
仓库需要提供与本次固件兼容的OpenWrt软件包定义  
预装或独立编译仍通过`packages.conf`选择  
`source-info.txt`会记录仓库地址、请求的版本和实际提交SHA

例如，要尝试单独编译OpenAppFilter，可在`sources.conf`中填写：

```text
https://github.com/destan19/OpenAppFilter v6.1.7
```

再在`packages.conf`中加入：

```ini
kmod-oaf=m
appfilter=m
luci-app-oaf=m
```

</details>

<details>
<summary>自定义软件源</summary>

在[`feeds.conf`](feeds.conf)里每行添加一个公开的OpenWrt软件源  
名称须唯一，并避开上游已用的名称  
留空或保留注释时，继续使用上游软件源

```text
src-git my_packages https://github.com/owner/openwrt-packages.git;main
```

可用`src-git`或`src-git-full`  
地址后用`;分支名`选择分支，或用`^完整提交SHA`固定版本  
Actions会将这些条目追加到上游feeds后，再更新和安装软件源  
要预装或独立编译其中的软件包，仍在`packages.conf`里设置  
`source-info.txt`会记录自定义软件源的实际提交

已经按OpenWrt软件源组织的仓库填`feeds.conf`  
只有单独的软件包源码时，可用`sources.conf`下载到`package/custom-source`

</details>

<details>
<summary>上游默认组件来源</summary>

`auto`表示不覆盖上游设置，并不强制预装该组件  
每次编译都会读取最新源码，默认组件由以下配置及软件包依赖共同决定：

| 上游配置 | 内容 |
| --- | --- |
| [include/target.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/include/target.mk) | OpenWrt基础组件 |
| [target/linux/mediatek/Makefile](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/Makefile) | MTK默认组件，如`luci-app-ttyd`、`kmod-nft-tproxy`、`kmod-nft-socket` |
| [target/linux/mediatek/filogic/target.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/filogic/target.mk) | Filogic子平台默认组件 |
| [defconfig](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/tree/openwrt-24.10-6.6/defconfig) | 237的普通功率或高功率模板，如EQoS、TurboACC、闭源无线管理组件 |
| [target/linux/mediatek/image/filogic.mk](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi/blob/openwrt-24.10-6.6/target/linux/mediatek/image/filogic.mk) | Filogic机型定义及各机型的软件包 |

</details>

## 刷机注意事项

根据机型、分区布局及引导环境选择镜像，不要混用initramfs、BL2、FIP和sysupgrade镜像  
刷机前备份配置，跨内核升级不建议直接保留旧配置  
每次Release同时提供源码版本、软件包清单及校验信息

## 致谢

- [moshanghuakai01/237-6.6](https://github.com/moshanghuakai01/237-6.6)
- [P3TERX/Actions-OpenWrt](https://github.com/P3TERX/Actions-OpenWrt)
- [padavanonly/immortalwrt-mt798x-mtwifi](https://github.com/padavanonly/immortalwrt-mt798x-mtwifi)

本仓库仅提供237-6.6固件的自动编译工具，编译脚本采用MIT许可证，上游源码及生成固件中的各组件遵循各自的许可证
