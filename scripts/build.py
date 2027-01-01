import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from pathlib import Path


ROOT = Path("openwrt")
N60_PRO_DEVICE = "netcore_n60-pro"
DEFAULT_DEVICE = N60_PRO_DEVICE
NORMAL_TEMPLATES = ("mt7981-ax3000", "mt7986-ax6000", "mt7981-nowifi", "mt7986-nowifi")
HIGH_TEMPLATE = "mt7975-ipailna-high-power"
FEED_LINE = re.compile(
    r"(src-git(?:-full)?)\s+([A-Za-z][A-Za-z0-9_]*)\s+"
    r"(https://[A-Za-z0-9.-]+(?::[0-9]+)?/[A-Za-z0-9._~%/-]+"
    r"(?:;[A-Za-z0-9_./-]+|\^[0-9a-fA-F]{40})?)"
)
DEVICE_MENU = re.compile(
    r'^menuconfig TARGET_DEVICE_mediatek_([A-Za-z0-9_]+)_DEVICE_([A-Za-z0-9_.+-]+)\n'
    r'[ \t]+bool "(.*)"\n((?:[ \t]+[^\n]*\n)*)',
    re.MULTILINE,
)
TARGET_LINE = re.compile(
    r"^(?:# )?CONFIG_(?:HAS_SUBTARGETS|JSON_OVERVIEW_IMAGE_INFO|"
    r"TARGET_(?:mediatek(?:_[^= ]+)?|MULTI_PROFILE|PER_DEVICE_ROOTFS|"
    r"ALL_PROFILES|DEVICE_[^= ]+))(?:=| is not set)"
)


def active_lines(path):
    for number, row in enumerate(Path(path).read_text().splitlines(), 1):
        row = row.split("#", 1)[0].strip()
        if row:
            yield number, row


def custom_feeds():
    feeds = {}
    for number, row in active_lines("feeds.conf"):
        match = FEED_LINE.fullmatch(row)
        if not match:
            raise SystemExit(f"feeds.conf第{number}行须使用src-git或src-git-full和公开HTTPS地址")
        kind, name, url = match.groups()
        if name == "base" or name in feeds:
            raise SystemExit(f"feeds.conf中的软件源名称重复或保留：{name}")
        feeds[name] = (kind, url)
    return feeds


def configure_feeds():
    extra = custom_feeds()
    if not extra:
        return
    active = ROOT / "feeds.conf"
    upstream = active if active.exists() else ROOT / "feeds.conf.default"
    base = upstream.read_text()
    names = set(re.findall(r"^src-[\w-]+(?:\s+--\S+)*\s+(\w+)", base, re.MULTILINE))
    duplicates = names.intersection(extra)
    if duplicates:
        raise SystemExit("自定义软件源与上游重名：" + ", ".join(sorted(duplicates)))
    lines = [f"{kind} {name} {url}" for name, (kind, url) in extra.items()]
    active.write_text(base.rstrip("\n") + "\n\n" + "\n".join(lines) + "\n")


def read_settings():
    settings = {}
    for number, row in active_lines("build.conf"):
        key, sep, value = row.partition("=")
        key = key.strip()
        if not sep or key not in {"DEVICE", "POWER_PROFILE"} or key in settings or not value.strip():
            raise SystemExit(f"build.conf第{number}行配置无效：{row}")
        settings[key] = value.strip()
    return settings


def read_packages():
    packages = {}
    for number, row in active_lines("packages.conf"):
        name, sep, value = row.partition("=")
        name, value = name.strip(), value.strip()
        if (not sep or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+\-]*", name)
                or value not in {"auto", "y", "m", "n"} or name in packages):
            raise SystemExit(f"packages.conf第{number}行配置无效：{row}")
        packages[name] = value
    return packages


def available_devices():
    (ROOT / "tmp").mkdir(exist_ok=True)
    platform = ROOT / "target/linux/mediatek"
    metadata = subprocess.check_output([
        "make", "--no-print-directory", "-s", "-r", "-C", "target/linux/mediatek",
        f"TOPDIR={ROOT.resolve()}", "DUMP=1", "TARGET_BUILD=1", "dumpinfo",
        # Use the upstream default when dumping image rules without a .config
        "V=s", "CONFIG_TARGET_ROOTFS_PARTSIZE=160",
    ], cwd=ROOT, text=True)
    expected = {path.parent.name for path in platform.glob("*/target.mk")}
    present = set(re.findall(r"^Target: mediatek/(\S+)$", metadata, re.MULTILINE))
    if expected - present:
        raise SystemExit("无法读取上游子平台：" + ", ".join(sorted(expected - present)))
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8") as targetinfo:
        targetinfo.write(metadata)
        targetinfo.flush()
        config = subprocess.check_output(
            ["perl", "scripts/target-metadata.pl", "config", targetinfo.name], cwd=ROOT, text=True,
        )
    devices = {
        f"{subtarget}/{device}": model
        for subtarget, device, model, conditions in DEVICE_MENU.findall(config)
        if not re.search(r"^\s*depends on BROKEN\s*$", conditions, re.MULTILINE)
    }
    if not devices:
        raise SystemExit("上游没有生成可选的MediaTek机型")
    return devices


def list_devices():
    devices = available_devices()
    ids = Counter(key.split("/", 1)[1] for key in devices)
    rows = []
    for key, model in sorted(devices.items()):
        subtarget, device = key.split("/", 1)
        rows.append(f"{key if ids[device] > 1 else device:<46} {subtarget:<12} {model}")
    listing = "\n".join(rows)
    print(listing)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
        summary.write(f"## 本次上游可选的MediaTek编译目标（{len(devices)}）\n\n"
                      f"源码提交 `{git_revision(ROOT)}`\n\n"
                      "> 部分机型仍引用237已移除的`mt76`软件包，生成的固件可能缺少Wi-Fi驱动；实际打包的驱动以编译产物里的`.manifest`为准\n\n"
                      f"每行依次显示机型ID、子平台和名称\n\n```text\n{listing}\n```\n")


def device_template(subtarget, device, profile):
    if profile == "high" and subtarget != "filogic":
        raise SystemExit("高功率模板只适用于与它匹配的Filogic机型")
    if subtarget == "filogic":
        if device == N60_PRO_DEVICE:
            return HIGH_TEMPLATE if profile == "high" else "mt7986-ax6000"
        symbol = re.compile(
            rf"^CONFIG_TARGET_(?:DEVICE_)?mediatek_(?:filogic|mt798[16])_DEVICE_{re.escape(device)}=y$",
            re.MULTILINE,
        )
        names = (HIGH_TEMPLATE,) if profile == "high" else NORMAL_TEMPLATES
        for name in names:
            path = ROOT / "defconfig" / f"{name}.config"
            if path.is_file() and symbol.search(path.read_text()):
                return name
    if profile == "high":
        raise SystemExit(f"上游高功率模板未列出{subtarget}/{device}，请选择普通功率")
    return ""


def configure():
    devices = available_devices()
    requested = os.environ["DEVICE_OVERRIDE"]
    settings = read_settings()
    if requested in {"", "config"}:
        requested = settings.get("DEVICE", DEFAULT_DEVICE)
    matches = [key for key in devices if requested in (key, key.split("/", 1)[1])]
    if len(matches) != 1:
        detail = "；".join(matches)
        raise SystemExit(f"机型不存在或有多个匹配：{requested}；{detail}请运行「查看机型清单」")
    key = matches[0]
    subtarget, device = key.split("/", 1)
    profile = os.environ["POWER_OVERRIDE"]
    if profile in {"", "config"}:
        profile = settings.get("POWER_PROFILE", "normal")
    if profile not in {"normal", "high"}:
        raise SystemExit("POWER_PROFILE须为normal或high")

    template = device_template(subtarget, device, profile)
    config = []
    if template:
        path = ROOT / "defconfig" / f"{template}.config"
        config = [row for row in path.read_text().splitlines() if not TARGET_LINE.match(row)]
    overrides = read_packages()
    for name, value in overrides.items():
        if value == "auto":
            continue
        symbol = "CONFIG_PACKAGE_" + name
        config = [row for row in config
                  if not (row.startswith(symbol + "=") or row == f"# {symbol} is not set")]
        config.append(f"# {symbol} is not set" if value == "n" else f"{symbol}={value}")

    selection = f"CONFIG_TARGET_DEVICE_mediatek_{subtarget}_DEVICE_{device}=y"
    required = ["CONFIG_TARGET_mediatek=y", f"CONFIG_TARGET_mediatek_{subtarget}=y",
                "CONFIG_TARGET_MULTI_PROFILE=y", selection, "CONFIG_JSON_OVERVIEW_IMAGE_INFO=y"]
    target = required + ["# CONFIG_TARGET_ALL_PROFILES is not set",
                         "# CONFIG_TARGET_PER_DEVICE_ROOTFS is not set"]
    (ROOT / ".config").write_text("\n".join(target + config) + "\n")
    subprocess.run(["make", "defconfig"], cwd=ROOT, check=True)
    final = set((ROOT / ".config").read_text().splitlines())
    for symbol in required:
        if symbol not in final:
            raise SystemExit(f"上游未选中所需配置：{symbol}")
    selected = {row for row in final if row.startswith("CONFIG_TARGET_DEVICE_") and row.endswith("=y")}
    if selected != {selection}:
        raise SystemExit(f"编译目标包含其他机型：{sorted(selected)}")
    for name, value in overrides.items():
        symbol = "CONFIG_PACKAGE_" + name
        if value in {"y", "m"} and f"{symbol}={value}" not in final:
            raise SystemExit(f"软件包不存在或未按要求选中：{name}={value}")
        if value == "n" and f"{symbol}=y" in final:
            raise SystemExit(f"软件包仍被依赖选为预装：{name}")

    source_sha = git_revision(ROOT)
    model = "N60 Pro" if device == N60_PRO_DEVICE else devices[key]
    slug = "n60-pro" if device == N60_PRO_DEVICE else f"{subtarget}-{device.lower()}"
    template = template or "device-default"
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        out.write(f"device={device}\nsubtarget={subtarget}\nmodel={model}\nslug={slug}\n"
                  f"profile={profile}\ntemplate={template}\nsource_sha={source_sha}\n")
    print(f"{key} | {template} | {source_sha}")


def git_revision(path):
    return subprocess.check_output(["git", "--git-dir=.git", "rev-parse", "HEAD"],
                                   cwd=path, text=True).strip()


def collect_firmware(output):
    device, subtarget = os.environ["DEVICE"], os.environ["SUBTARGET"]
    directory = ROOT / "bin" / "targets" / "mediatek" / subtarget
    metadata = directory / "profiles.json"
    profiles = json.loads(metadata.read_text())["profiles"]
    images = profiles.get(device, {}).get("images", [])
    if not images:
        raise SystemExit(f"profiles.json没有记录{subtarget}/{device}的镜像")
    for image in images:
        name = image["name"]
        if Path(name).name != name or name in {".", ".."}:
            raise SystemExit(f"无效的镜像文件名：{name}")
        shutil.copy2(directory / name, output / name)
    for pattern in ("*.manifest", "*.buildinfo", "*.bom.cdx.json"):
        for path in directory.glob(pattern):
            shutil.copy2(path, output / path.name)
    shutil.copy2(metadata, output / metadata.name)
    shutil.copy2(ROOT / ".config", output / "full.config")

    requested = {name for name, value in read_packages().items() if value == "m"}
    if requested:
        modules = {
            match.group(1)
            for row in (ROOT / ".config").read_text().splitlines()
            if (match := re.fullmatch(r"CONFIG_PACKAGE_(.+)=m", row))
        }
        bin_dir = ROOT / "bin"
        ipks = sorted(bin_dir.rglob("*.ipk"))
        packages = {name: [path for path in ipks if path.name.startswith(name + "_")]
                    for name in modules}
        missing = sorted(name for name in requested if not packages.get(name))
        if missing:
            raise SystemExit("未生成独立软件包：" + ", ".join(missing))
        selected = sorted({path for paths in packages.values() for path in paths})
        with tarfile.open(output / "optional-packages.tar.gz", "w:gz") as archive:
            for path in selected:
                archive.add(path, arcname=str(path.relative_to(bin_dir)))


def collect():
    output = Path("output")
    output.mkdir(exist_ok=True)
    collect_firmware(output)
    info = {name.lower(): os.environ[name] for name in ("DEVICE", "SUBTARGET", "PROFILE", "TEMPLATE")}
    info.update(source=os.environ["REPO_URL"], branch=os.environ["REPO_BRANCH"], commit=os.environ["SOURCE_SHA"])
    if os.environ["PACKAGE_SOURCE_SHA"]:
        info.update(package_source=os.environ["PACKAGE_SOURCE_URL"], package_ref=os.environ["PACKAGE_SOURCE_REF"],
                    package_commit=os.environ["PACKAGE_SOURCE_SHA"])
    for name, (_, url) in custom_feeds().items():
        info[f"feed_{name}"] = url
        info[f"feed_{name}_commit"] = git_revision(ROOT / "feeds" / name)
    (output / "source-info.txt").write_text("".join(f"{name}={value}\n" for name, value in info.items()))


if __name__ == "__main__":
    {"feeds": configure_feeds, "list": list_devices,
     "configure": configure, "collect": collect}[sys.argv[1]]()
