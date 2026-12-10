# USQUE 二次开发：云端编译仓库骨架（macOS arm64）

用户已选择**云端编译、下载安装包**，不在自己机器上装 Xcode / Rust /
Flutter / Go。本目录就是可提交到 GitHub 公共仓库的骨架：两个
GitHub Actions workflow + B 路线测试配置。详细方案见
[cloud-build-plan.md](cloud-build-plan.md)。

仓库：https://github.com/Bianbian986/usque-cloud-build（Public，用户 2026-12-10 确认建公共仓库）。

## 目录

| 路径 | 内容 |
|---|---|
| `cloud-build-plan.md` | 云端编译方案全文（为什么选 GitHub Actions、A/B 流程、产物、签名状态、排查清单） |
| `.github/workflows/build-macos-a-test-tun.yml` | A 路线：usque-app v0.3.5 `--test-tun` 测试包 DMG |
| `.github/workflows/build-macos-b-singbox-usque.yml` | B 路线：sing-box v1.14.8 官方包 + usque v4.2.1 原生编译 |
| `configs/sing-box-route-b.json` | B 路线 sing-box 测试配置（主 Endpoint 已填，见 configs/README.md） |
| `configs/usque-route-b-config.json` | B 路线 usque 测试配置（账号类字段仍为占位符） |
| `configs/README.md` | 配置说明：已填值、占位符、SNI 用法 |

## 1. 把骨架推到公共 GitHub 仓库

> 用户已短暂授权（2026-12-10）：Muse 可登录其 GitHub 账号**一星期**，
> 从 Google 账户登录，**仅用于 USQUE 云端编译项目，到期后应断开连接**。
> 因此以下第 1 步可由 Muse 代为操作
> （建公共仓库、推送骨架），用户无需自己动手；仓库已按用户确认建为
> 公共仓库 `Bianbian986/usque-cloud-build`。仅用于 USQUE 云端编译项目。
> 在授权到期前，任何超出“USQUE 云端编译项目”范围的 GitHub 操作
> 都不在授权内。

1. 在 GitHub 上新建一个**公共（Public）**仓库，例如
   `usque-cloud-build`（用户 2026-12-10 确认建公共仓库）。构建产物未签名，仅供自用测试。
2. 在本机（或任意有 git 的电脑）上把本目录推上去：
   ```bash
   cd ~/workspace/usque-rebuild/cloud-build
   git init
   git add .
   git commit -m "Add macOS cloud-build skeleton (A test-tun + B sing-box/usque)"
   git branch -M main
   git remote add origin https://github.com/<你的 GitHub 用户名>/usque-cloud-build.git
   git push -u origin main
   ```
   （上面的 `cd` 路径是本工作区的路径；推送前请把 `<你的 GitHub 用户名>`
   换成实际值。）
3. 不需要加任何 Secrets 就能跑：两个 workflow 默认**不签名**。
   如果将来有了 Apple Developer 证书，再在仓库 Settings → Secrets and
   variables → Actions 里加 `MACOS_SIGNING_P12_BASE64` 与
   `MACOS_SIGNING_P12_PASSWORD`，A workflow 会自动启用上游签名脚本。
   **现在不要加任何证书或密钥。**

## 2. 触发构建

1. 打开仓库页面 → **Actions** → 左侧选
   `Build macOS A — usque-app test-tun` 或
   `Build macOS B — sing-box + usque`。
2. 点右上角 **Run workflow** → 确认输入的版本（A 默认 `v0.3.5`，
   B 默认 sing-box `1.14.8`、usque `v4.2.1`）→ **Run workflow**。
3. 等待运行完成。A 路线首次全量构建可能耗时 30–90 分钟（含排队），
   B 路线通常更快。不要同时开多个相同构建。
4. 第一次运行**一定会遇到问题**（版本、网络、超时都可能），这是正常的。
   按 `cloud-build-plan.md` §8 逐项排查，修正 workflow 后重跑，
   **不得跳过失败步骤、不得声称已编译成功**。

## 3. 下载产物

1. 在某次成功的运行页面底部 **Artifacts** 里下载：
   - A 路线：`usque-a-test-tun-macos-arm64-v0.3.5`
   - B 路线：`usque-b-singbox-usque-macos-arm64-v4.2.1`
2. Artifacts 保留 **30 天**，到期自动删除；需要长期保存请下载到本地
   并按 Time Machine 备份方案另行保存。
3. 产物均为**未签名、未公证**，下载后先核对 SHA256 再打开（见 §4）。

## 4. 核对 SHA256

在 Mac 终端里执行（把文件名换成实际下载的文件）：

```bash
shasum -a 256 usque-v0.3.5-macos-arm64-tun-test.dmg
# 与 artifact 里的 SHA256SUMS.txt 逐项比对

shasum -a 256 usque-route-b-macos-arm64.zip
# 与 artifact 里的 usque-route-b-macos-arm64.zip.sha256 比对
```

不一致就**不要打开**，重新下载或重新跑构建。

## 5. 本机校验记录（2026-12-10）

```bash
python3 - <<'EOF'
import yaml, json
for f in ['.github/workflows/build-macos-a-test-tun.yml',
          '.github/workflows/build-macos-b-singbox-usque.yml']:
    yaml.safe_load(open(f))
    print(f, 'yaml ok')
for f in ['configs/sing-box-route-b.json',
          'configs/usque-route-b-config.json']:
    json.load(open(f))
    print(f, 'json ok')
EOF
```

校验结果：两个 workflow 的 YAML 语法通过，两个配置 JSON 合法。
**这只是语法校验，不是构建成功。** 两个 workflow 从未在 GitHub Actions
macOS Runner 上实际跑通过，第一次跑通前不得声称已编译成功。

## 6. 启动第一次云端构建前，需要用户做的事

1. **仓库已确认**：公共仓库 `Bianbian986/usque-cloud-build`，已创建（2026-12-10 19:17 CST）。
   用户已授权 Muse 登录 GitHub 一星期（从 Google 账户登录，仅用于
   USQUE 云端编译项目，到期后断开），建库与推送可由 Muse 代为操作。
2. **确认 GitHub 账单/额度**：公共仓库的 macOS Runner 有较大免费额度，
   A 路线首次构建可能耗时 30–90 分钟，请先确认额度或上限，避免意外扣费。
3. **先跑哪一条路线**：用户已确认听我的建议，先跑 B 路线（构建快、失败面小，
   先验证 sing-box 下载校验 + usque 编译 + `sing-box check`），
   再跑 A 路线（Flutter + Rust 全量构建，耗时最长）。
