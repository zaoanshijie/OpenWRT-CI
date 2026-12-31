# OpenWRT-CI 维护指南（LLM 先读）

本仓库是固件编译与发布配置，不是 OpenWrt 源码树。每次构建默认同时交付 Super Gateway S20P（MT7986A / Filogic，带 Wi-Fi）和 x86_64（虚拟机测试）。同步上游时保留本仓库定制；除非用户另有要求，不改变设备范围、默认主题或插件，不触发其他平台编译。

## 三个仓库，别操作错目标

| 角色 | 仓库与分支 | 用途 |
| --- | --- | --- |
| 本仓库 `origin` | `zaoanshijie/OpenWRT-CI:main` | 推送、运行 Actions、查看 Releases |
| CI 上游 `upstream` | `VIKINGYFY/OpenWRT-CI:main` | 合并工作流、脚本、基础配置，不向它推送 |
| 固件源码 | `VIKINGYFY/immortalwrt:owrt` | `WRT-CORE.yml` 在构建时浅克隆分支头，不合入本仓库 |

本地 `main` 可能跟踪 `upstream/main`，GitHub CLI 也可能默认指向上游。显式写 `origin HEAD:main` 和 `-R zaoanshijie/OpenWRT-CI`。CI 提交号不等于固件源码版本；排查回归要看该次运行实际拉取的源码、feeds 和主题版本。

## 必须保留的行为

- **配对构建**：`.github/workflows/MTK-ALL.yml` 的手动和定时入口都使用 `MEDIATEK-WIFI-YES`、`X86` 双目标矩阵，`fail-fast: false`。只触发一次，两者共享 PACKAGE、TEST 输入并分别发布。同步上游时不要删除 X86 矩阵项。
- **S20P**：仅 `MEDIATEK-WIFI-YES` 传入 `WRT_DEVICE: supergateway_s20p`。`Config/MEDIATEK-WIFI-YES.txt` 须保留 `CONFIG_TARGET_DEVICE_mediatek_filogic_DEVICE_supergateway_s20p=y`。`WRT-CORE.yml` 在打包时过滤其他设备并切换发布说明；这是单设备发布，不代表编译阶段只构建一台设备。
- **x86_64**：随 MTK 配对构建，另保留 `X86-ALL.yml` 作为手动补编入口。使用 `Config/X86.txt`，设备过滤留空，保留 img.gz、vmdk、rootfs 等产物。不要全局写死 S20P。两个目标都不新增 Docker 变体。
- **触发与通知**：`Auto-Clean` 完成后仅 MTK 自动构建。AIROHA、QCA、QCB、OWRT 保持手动。时间以 YAML 的 UTC cron 为准，不以 README 或旧注释为准。手动编译直接运行 MTK，不要运行会清理历史发布的 Auto-Clean。`Notify.yml` 对监听的工作流失败开或更新 Issue、成功关闭；MTK 的通知包含两项的整体结果，独立补编 X86 不在监听范围。可选 `NOTIFY_WEBHOOK` 只存 Secrets。
- **构建环境**：保留 CI runner 释放磁盘空间的步骤，保留 Go 工具链。保留发布上传重试和 SHA-256 核验。不要在开发机执行 runner 清理命令。
- **主题**：默认 `vantage`，`Scripts/Packages.sh` 从 `anothaDev/luci-theme-vantage:main` 拉取，`Scripts/Settings.sh` 设置默认主题。上游主题修复可直接同步，交付时说明可见影响。不要自行恢复 `Scripts/Handles.sh` 中已移除的进度条字体覆盖。替换默认主题须先确认。
- **本地文件**：保持 `.workbuddy/` 被忽略，不提交工作记录、凭据或构建缓存。

## 自定义软件包与启动顺序

`Config/GENERAL.txt` 在上游基础上追加以下配置，不能只保留 LuCI 页面而漏掉服务。下列包对应 `CONFIG_PACKAGE_<包名>=y`，另有一个独立 SSL 开关。

| 用途 | 要保留的配置 |
| --- | --- |
| 转发 | `socat` 和 `CONFIG_SOCAT_SSL=y` |
| 组网 | `tailscale`、`luci-app-tailscale-community` |
| 动态 DNS | `ddns-go`、`luci-app-ddns-go` |
| Python | `python3`、`python3-cryptodome`、`python3-paho-mqtt`、`python3-typing-extensions` |
| Go/Python 命名时区 | `zoneinfo-core`、`zoneinfo-asia` |

`WRT-CORE.yml` 必须在 feeds 就绪后、构建前调用 `.github/scripts/prepare-tailscale-start.sh`。它修改 `feeds/packages/net/tailscale/files/tailscale.init` 为 `START=99`，由装包过程生成 `S99tailscale`，晚于网络启动。已为 99 时跳过，路径或校验失败必须中止；不要静默绕过。

## apk 本地软件包与网络诊断

- 两平台内置 `apk/midea-bridge/`（纯 Python，S95）。更新执行 `python apk/midea-bridge/import_source.py D:/code/midea-bemfa-bridge`，仅取已提交 HEAD 的 bridge.py、midealan Python 文件和两份许可证；同日更新用 `--release 2` 等递增。示例及 init 由固件单独维护，更新前检查配置格式和依赖。Python ≥3.12，Paho MQTT ≥2。无配置不联网；首装在 `/etc/midea-bridge/` 将 `config.example.json` 复制为 `config.json`（0600），填写后 `/etc/init.d/midea-bridge restart`。keep.d 仅保留 config.json，旧固件先单独备份。切勿提交实际配置或密钥。

- `apk/remote-ctrl/` 内置的是 `remote-ctrl-server`，不是 agent。两个架构分别放在 `mediatek-filogic/` 和 `x86-64/`，执行 `python apk/remote-ctrl/import_apks.py`。校验名称、版本和机器码，导入服务端 ELF 和 keep.d。服务 S90 首次启动生成独立密钥，配置 `/etc/remote_ctrl/config.json` 权限 0600，默认 br-lan、管理 API 127.0.0.1:8787、巴法云关闭；升级保留配置和 machine-id。已存在配置不覆盖，旧占位密钥须自行更换。禁止提交真实凭据、配置及设备 ID，不自动开放 WAN。

- `Config/MEDIATEK-WIFI-YES.txt`、`Config/X86.txt` 同时选中 `socatd`、`ethtool-full`、`ss`、`tcpdump`。不要用精简版覆盖完整版。保留 GENERAL 中的 socat + SSL、iperf3、ip-full、htop。
- 本地将同版本 SDK APK 分别放到 `apk/socatd/mediatek-filogic/` 和 `apk/socatd/x86-64/`，每目录仅一个，再从根目录执行 `python apk/socatd/import_apks.py`。脚本只适用于当前 SDK 布局，导入前核实可信来源；版本升级需同步提升源码 PKG_RELEASE 或版本号。检查两端 ELF、启动配置与清单；只提交 `apk/socatd/files/`、`version.mk`、`sha256sums` 等必要内容，原 APK 与日志不上传。二进制会随仓库和镜像公开。
- CI 校验摘要后接入本地包 `apk/socatd/Makefile`，按 BOARD-SUBTARGET 安装，依赖 libstdcpp、libatomic、libgcc、socat。服务由 procd S95 首启初始化，UCI 默认端口 57450，不新增 WAN 放行。不要把设备 Token 或规则提交到仓库。`/lib/upgrade/keep.d/socatd` 保留 UCI、config.json、rules.json、token，不含日志。旧版不含清单时先单独备份，升级前在设备上检查 `sysupgrade -l`。

## 同步与验收清单

1. 检查 `git status -sb`、`git remote -v`，获取 `origin main` 和 `upstream main`。先处理未提交文件和远端新增提交，不覆盖用户工作。记录旧 HEAD、旧合并基点并建备份分支。
2. 合并 `upstream/main`，重点检查 `WRT-CORE.yml`、`Config/GENERAL.txt`、`Scripts/`。用 `git diff upstream/main HEAD` 对照旧基点到旧 HEAD 的定制差异。历史参考：`c4cd7d0..b37d3bd` 是最初定制，`24faa09` 是合并示例，不是固定版本。
3. 检查 `git diff --check`、工作流 YAML 和 `bash -n`。核对 S20P 过滤只在参数非空时执行、插件和 Tailscale 校验仍在、自动触发范围未扩大。推送前确认目标为本仓库，不强推。
4. 先检查同一提交是否已有运行。用户要求正式编译时使用以下命令；`TEST=true` 只输出配置，不能当成固件。

```sh
gh run list -R zaoanshijie/OpenWRT-CI -w MTK-ALL.yml --commit "$(git rev-parse HEAD)"
gh workflow run MTK-ALL.yml -R zaoanshijie/OpenWRT-CI --ref main -f TEST=false
```

5. 记录运行 ID 和 `headSha`。检查构建日志中的 `START=99`，核对最终配置或包清单；只看配置片段不能证明包已装入。分别确认两个任务成功且各自 Release 已发布：MTK 仅有 S20P 机型固件，X86 有可用的虚拟机镜像（重点检查 VMDK）。检查文件非空并核实摘要；如一项失败，明确区分两者状态，仅重跑失败项。不要把排队、启动、Notify 成功或旧版 Release 当成新固件成功。
