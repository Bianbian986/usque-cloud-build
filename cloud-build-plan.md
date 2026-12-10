# USQUE 二次开发：云端编译方案（macOS arm64）

- **日期**：2026-12-10
- **用户决策**：云端编译、下载安装包；**不在用户自己机器上装 Xcode / Rust / Flutter / Go**（2026-12-10 已确认）。
- **适用范围**：Phase 2 裁决实验，macOS arm64（M2、macOS Sequoia 15.8 真机）测试包。Windows 部分不在本方案内。
- **依据**：`dev-build-readiness.md`、`phase2-day1-baseline-report.md`、上游
  `usque-app/.github/workflows/release.yml` 与 `build.yml`（macOS 部分，2026-12-10 核对）。
- **状态**：方案与仓库骨架已完成。**两个 workflow 从未在 GitHub Actions macOS Runner 上实际跑通过。第一次跑通前，不得声称已编译成功。**

---

## 1. 为什么选 GitHub Actions macOS Runner

| 方案 | 结论 |
|---|---|
| 本机 Linux VM（当前云端） | **做不出 macOS arm64 DMG**。无 Xcode、无 macOS SDK、无 Rust/Go/Flutter（2026-12-10 实测全部 `command not found`）。即使装上 Go/Rust，Linux 上也无法做 Flutter macOS 构建与 codesign，更测不了 TUN。 |
| 用户真机编译 | 可行，但要在 MacBook Air 上装 Xcode（约 10 GB）、Rust、Flutter、Go，首次配置花时间，且构建与测试在同一台真机上。用户已明确选择不走这条路。 |
| **GitHub Actions macOS Runner（本方案）** | **可行，且上游已有现成流程**。上游 `release.yml` 的 macOS 任务就是在 `macos-15`（arm64）Runner 上跑 `bash tool/build_macos_release_app.sh "$ARCH"` 打 DMG；`build.yml` 的 `macos-utun` 任务也在 `macos-15` 上跑真实 utun 测试。Runner 自带 Xcode 与 macOS SDK，按次计费（公开仓库免费额度、付费账号按分钟计费——具体以 GitHub 当时定价为准，本方案不承诺免费）。 |

GitHub 免费账号的公开仓库 Actions 有较大免费额度；**私有仓库**的 macOS Runner 按分钟计费（macOS 分钟单价高于 Linux，约数十倍），一次 A 路线全量构建（Flutter + Rust）可能耗时 30–90 分钟。首次构建前请在 GitHub 账单设置里确认额度/上限，避免意外扣费。本方案不承诺具体费用。

---

## 2. 版本锁定（两条路线共用，与第 1 天基线一致）

| 组件 | 锁定版本 | Commit / 来源 | 备注 |
|---|---|---|---|
| usque-app（A 路线） | **v0.3.5 正式版** | `de2e9ce9899339ed6d729bbb71e2efea88b1b537` | Cargo 0.3.5，schema 28；`RELEASE_APPROVED = false`，不得改门禁 |
| usque Go 核心（B 路线） | **v4.2.1** | `6aa03fc97d12848dce34eedbd187fb1077b5d1ea` | Go 1.26.3 |
| sing-box（B 路线） | **v1.14.8 稳定版** | tag commit `b5576563db0e9cd475f2140d40c269e99dab0085` | 用官方 darwin-arm64 发布包，不从源码编译；禁用 v1.15.0-alpha.17 |
| Flutter（A 路线构建） | **3.44.7** | commit `84fc5cbb223bc12f83d65b647ff8a56caf779ffd` | 与上游 release.yml / build.yml 同一锁定值 |
| Rust（A 路线构建） | **1.97.1** | `rust-toolchain.toml` | edition 2024 |
| Go（B 路线构建） | **1.26.3** | `go.mod` | `CGO_ENABLED=0` |
| Python（构建脚本） | **3.12** | 上游用 3.12.10 | `tool/macos_package.py` 用 |

---

## 3. A 路线构建流程（`build-macos-a-test-tun.yml`）

目标产物：usque-app v0.3.5 的 `--test-tun` 测试包 DMG（含 macOS TUN 代码）。

```
手动触发（workflow_dispatch，输入 usque_app_tag，默认 v0.3.5）
  → Runner macos-15（arm64），记录 sw_vers / uname -m / xcodebuild -version
  → checkout 本仓库骨架
  → checkout GeorgeXie2333/usque-app @ v0.3.5（path: usque-app）
  → 核对 tag 与门禁：git describe 必须等于 v0.3.5；
     两处 RELEASE_APPROVED 必须仍为 false，否则失败停手
  → setup-python 3.12
  → python3 -m unittest test_macos_package（17 个测试，非破坏性门禁）
  → 按上游 build_macos_release_app.sh 的做法安装 Flutter 3.44.7
    （pin commit 校验）并 flutter precache --macos
  → rustup 安装 1.97.1 + aarch64-apple-darwin 目标，cargo fetch --locked
  → flutter pub get --offline --enforce-lockfile
  → python3 tool/macos_package.py build --arch arm64 --test-tun
     （默认输出 build/macos-tun-test/arm64/，含 DMG 与 manifest）
  → python3 tool/macos_package.py inspect 校验 app bundle
  → 签名：仅当 Secrets 同时有 MACOS_SIGNING_P12_BASE64 与
     MACOS_SIGNING_P12_PASSWORD 时才跑上游 sign_macos_release.sh；
     否则跳过并明确记录“未签名/未公证”
  → 生成 SHA256SUMS.txt 与 BUILD-MANIFEST.txt
  → 上传 Actions Artifacts（保留 30 天）
```

与上游 release.yml 的差异（有意为之）：

- 上游跑 `tool/build_macos_release_app.sh`（正式包，`--no-dmg`，不带 `--test-tun`）；
  本 workflow 需要的是 **TUN 测试包**，因此复用该脚本的 Flutter/Rust 安装步骤，
  但最后一步改为 `macos_package.py build --arch arm64 --test-tun`（带 DMG）。
- 上游 macOS 任务绑定 `environment: release-signing` 且签名步骤无条件执行；
  本 workflow **去掉 environment 绑定**，签名步骤改为“有 secrets 才跑”，
  无证书时跳过，不会因缺 secrets 而失败。
- 上游只在打 tag 发布时跑；本 workflow 仅手动触发，避免误触发正式发布流程。

---

## 4. B 路线构建流程（`build-macos-b-singbox-usque.yml`）

目标产物：`usque-route-b-macos-arm64.zip`，内含 sing-box 二进制、usque 二进制、
两份测试配置、官方 checksum 文件、SHA256SUMS.txt、BUILD-MANIFEST.txt。

```
手动触发（workflow_dispatch，输入 sing_box_version 默认 1.14.8、
usque_tag 默认 v4.2.1）
  → Runner macos-15（arm64）
  → checkout 本仓库骨架（取 configs/）
  → 下载 sing-box 官方发布包：
     gh release view v1.14.8 --repo SagerNet/sing-box 列出全部资产名；
     下载 sing-box-1.14.8-darwin-arm64.tar.gz 与官方 checksum 文件；
     以官方 checksum 文件为准 shasum -c 校验，通过才继续
  → checkout Diniboy1123/usque @ v4.2.1，核对 tag
  → setup-go 1.26.3，go vet ./...，CGO_ENABLED=0 GOOS=darwin GOARCH=arm64
     go build -trimpath -ldflags "-s -w" -o usque-darwin-arm64 .
  → 用下载的真实 sing-box 二进制跑 sing-box check -c configs/sing-box-route-b.json；
     python3 校验 usque 配置 JSON 合法
  → 打包 bundle，生成 SHA256SUMS.txt 与 BUILD-MANIFEST.txt，
     ditto 打 zip，生成 zip 的 .sha256
  → 上传 Actions Artifacts（保留 30 天）
```

为什么 B 路线不从源码编译 sing-box：

- sing-box 是 GPL-3.0-or-later + 商标附加条款；从源码编译会把 GPL 源码构建
  链带进本仓库，且官方发布包已经过上游 GoReleaser 构建与签名校验，
  直接用官方包更可靠、更可追溯。自用、不分发时可用，无分发义务触发；
  将来若改为分发，必须重新复核许可证（见第 1 天报告 §2）。
- usque 从源码编译是因为 B 路线需要的是“usque v4.2.1 原生 darwin/arm64
  二进制”，且 Go 交叉/原生编译成本低；但注意 Go 核心在 macOS 上
  `nativetun` 直接返回不支持——usque 在此只提供本地 SOCKS5/HTTP 出口，
  TUN 由 sing-box 负责，这是 B 路线解耦拓扑的前提（见参考评估报告）。

sing-box SHA256 交叉对照（**第三方聚合页数值，仅作对照，不得作为校验依据**）：

- 第三方聚合页（wares.gg，2026-12-10 检索）给出的
  `sing-box-1.14.8-darwin-arm64.tar.gz` SHA-256 为
  `89026ec3dc441b8d0c78f2ca80c7d01629e89b389324eec21d1273902ce564f6`。
  该值来自非官方聚合页，**未在 GitHub Releases 官方渠道直接核对**；
  workflow 中唯一的校验依据是随 Release 下载的官方 checksum 文件。
  若官方校验值与该第三方数值不一致，以官方 checksum 文件为准，并在
  构建记录中注明差异。

---

## 5. Runner 与触发方式

| 项 | 设定 | 说明 |
|---|---|---|
| Runner | `macos-15` | Apple Silicon arm64，与上游 release.yml 的 macOS arm64 任务一致；**不要**用 `macos-15-intel`（x86_64）或 `macos-latest`（版本会漂移） |
| 触发 | 仅 `workflow_dispatch` | 手动在 GitHub 网页点 Run workflow；不在 push / PR / tag 上自动跑，避免误触发与误发布 |
| 超时 | A 路线 180 分钟，B 路线 90 分钟 | A 路线含 Flutter + Rust 全量构建，首次构建耗时最长；超时后按 §8 排查 |
| 并发 | 每 workflow 一个并发组，`cancel-in-progress: false` | 避免两个构建互相取消；两个 workflow 之间可并行 |
| 权限 | `contents: read` | workflow 只读仓库内容；不需要写权限，不创建 Release、不推送代码 |

---

## 6. 产物清单

### A 路线（artifact 名：`usque-a-test-tun-macos-arm64-v0.3.5`）

| 产物 | 说明 |
|---|---|
| `usque-v0.3.5-macos-arm64-tun-test.dmg`（以实际文件名为准） | --test-tun 测试包 DMG，未签名/未公证 |
| `*.manifest.json` | 上游打包脚本生成的清单（含版本、架构、校验信息） |
| `SHA256SUMS.txt` | DMG 与 manifest 的 SHA-256 |
| `BUILD-MANIFEST.txt` | 路线、tag、commit、Runner 版本、Flutter/Rust 版本、签名状态、构建时间（UTC） |

### B 路线（artifact 名：`usque-b-singbox-usque-macos-arm64-v4.2.1`）

| 产物 | 说明 |
|---|---|
| `usque-route-b-macos-arm64.zip` | sing-box + usque 二进制 + 两份测试配置 + 官方 checksum 文件 + manifest |
| `usque-route-b-macos-arm64.zip.sha256` | zip 的 SHA-256 |
| `SHA256SUMS.txt` | zip 内各文件的 SHA-256 |
| `BUILD-MANIFEST.txt` | 路线、sing-box 版本与资产名、usque tag/commit、Go 版本、签名状态、构建时间（UTC） |

产物保存期：Actions Artifacts 保留 **30 天**（workflow 中写死）。GitHub 免费
账号的 artifact 存储有额度上限；到期后产物自动删除，需要时重新跑构建。
如需长期保存，应把 DMG/ZIP 下载到本地并按 Time Machine 备份方案另行保存，
**不要**把安装包长期只放在 Artifacts 里。

---

## 7. 签名 / 公证状态与下载后放行步骤

**状态（无证书，如实记录）：**

- 两个 workflow 默认产物均为**未签名、未公证**。
- DMG/ZIP 均附 SHA256SUMS，下载后必须先核对 SHA256 再打开。
- **不得伪造签名、公证或测试结果**；不得把“未签名”写成“已签名”。

**下载步骤（GitHub 网页）：**

1. 打开私有仓库 → Actions → 对应 workflow 的某次运行 → Artifacts → 下载 zip。
2. 在终端核对 SHA256：`shasum -a 256 <下载的文件>`，与 artifact 里的
   `SHA256SUMS.txt` / `*.sha256` 逐项比对；不一致就**不要打开**，重新下载
   或重新跑构建。
3. A 路线 DMG：双击挂载后把 Usque.app 拖到“应用程序”。
   B 路线 ZIP：解压后得到 `sing-box`、`usque` 两个二进制与两份配置。

**Gatekeeper 放行（macOS 15，Sequoia 15.8）：**

- macOS 15 起，**右键 → 打开已不再绕过** Gatekeeper 对未签名/未公证应用的拦截。
- 正确做法：双击应用被拦后点“完成”→ 打开“系统设置 → 隐私与安全性”→
  找到被拦提示 → 点“仍要打开”。
- `xattr -dr com.apple.quarantine` 只列为用户自行决定的备选，**不得**由
  安装器静默执行。
- B 路线的两个命令行二进制首次运行时同样会被 Gatekeeper 拦截，按同一
  路径放行；放行前先确认 SHA256 已核对通过。

**安装/运行前的同意门禁（用户 2026-12-10 已确认，写入本方案为硬规则）：**

- 下载、核对 SHA256、解压、Gatekeeper 放行属于**非破坏性准备**，可以先做。
- **安装网络扩展、启用 TUN、安装 root LaunchDaemon Agent、修改系统代理、
  DNS、路由、PF 规则，必须提前征求用户同意并提供明确恢复方案**（见
  `macos-real-machine-backup-rollback.md`），不得先斩后奏。
- Gemini / Codex 验证安排在软件编译完成、具备测试条件后，每次 30 分钟，
  由用户本人在真机上亲自登录验证。

---

## 8. 失败排查清单

| 现象 | 可能原因 | 处理 |
|---|---|---|
| A：`git describe --tags` 与输入 tag 不一致 | checkout 的 ref 不是预期 tag | 检查 workflow 输入的 tag 是否为 `v0.3.5`；不要改用 beta |
| A：门禁检查失败（RELEASE_APPROVED 不是 false） | 上游改了门禁或 checkout 到了别的分支 | 停手，核对上游 commit，不得擅自改门禁 |
| A：`test_macos_package` 单元测试失败 | 打包脚本与当前版本不一致 | 记录失败用例原文，检查是否因上游改动；不要跳过该门禁去构建 |
| A：Flutter 安装失败（fetch/checkout/commit 校验） | 网络问题或 Flutter tag 被移动 | 重跑一次；仍失败则核对 FLUTTER_VERSION / FLUTTER_COMMIT 是否与上游 release.yml 一致 |
| A：`cargo fetch --locked` 失败 | 依赖源不可达或 lockfile 不一致 | 记录报错原文；不要去掉 `--locked` 改用最新依赖 |
| A：`flutter pub get --offline` 失败 | pub 缓存缺失（首次构建） | 检查 flutter precache 是否成功；必要时按上游脚本顺序重跑 |
| A：构建超时（>180 分钟） | 首次全量构建耗时长、Runner 排队 | 查看日志确认卡在哪一步；不要直接把超时时间无限放大，先确认不是死循环 |
| B：`gh release view` 找不到资产 | sing-box 版本号输错或 Release 资产名变化 | 核对输入的版本号（默认 1.14.8）；用 `gh release view` 输出的实际资产名更新 workflow |
| B：官方 checksum 校验失败 | 下载损坏或资产被替换 | **不要**用第三方数值强行通过；重新下载一次，仍失败则停手并记录 |
| B：`go vet` 失败 | 上游代码与 Go 1.26.3 不兼容 | 记录报错原文；不要跳过 vet 去构建 |
| B：`sing-box check` 失败 | 配置字段与 sing-box 1.14.8 不兼容 | 记录报错原文；按 `sing-box check` 的提示修正配置，修正后重新跑 |
| 任何一步：Runner 排队过久 | GitHub macOS Runner 资源紧张 | 等待或改到非高峰时间重跑；不要同时开多个相同构建 |

---

## 9. 本机已验证 / 未验证

**本机已验证（2026-12-10，Linux VM）：**

- 两个 workflow 文件通过 Python `yaml.safe_load` 语法校验（见 README §5）。
- workflow 中引用的上游路径与步骤已逐项对照上游 `release.yml` / `build.yml`：
  `macos-15` runner、Flutter 3.44.7 / commit `84fc5cbb…`、Rust 1.97.1、
  `tool/build_macos_release_app.sh` 的安装顺序、`macos_package.py build
  --arch arm64 --test-tun` 的参数、`usque` 的 goreleaser darwin/arm64 构建、
  sing-box darwin-arm64 官方资产名（经 2026-12-10 检索核对）。
- `configs/` 两份 JSON 已通过 `python3 json.load` 校验；与
  `phase2-macos-day2/filled/` 的实测版配置内容一致。
- 未修改用户电脑网络，未在真机上执行任何操作，未动在用的 USQUE。

**本机不能验证（必须在 GitHub Actions macOS Runner 上第一次跑通）：**

- 两个 workflow 是否能在 `macos-15` Runner 上完整跑通（Flutter 安装、
  Rust 构建、DMG 打包、sing-box 下载校验、Go 编译）。
- 构建耗时、产物大小、DMG 是否能在 M2 + macOS Sequoia 15.8 真机上挂载与运行。
- `sing-box check` 对 filled 配置的实际结果（本机无 sing-box 二进制，
  Linux 二进制的 TUN 字段语义与 macOS 不同，不能代测）。
- 任何 TUN 接管、MASQUE 连接、Gemini/Codex 验证结果——那些属于第 2 天
  真机实验，不在本方案内。

**第一次构建前不得声称已编译成功。** 第一次运行的日志、产物与 SHA256
须如实记录，失败要按 §8 逐项排查并修正 workflow，不得跳过失败步骤。
