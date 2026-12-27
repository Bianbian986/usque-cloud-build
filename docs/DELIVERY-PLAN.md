# USQUE 改版：需求单与倒排计划
基线：官方 USQUE App f0358c5638929e7ad76565fcbdf3a38270498bda。只在隔离的 GitHub 开发分支工作。现用 USQUE 不覆盖。

## 交付时必须满足
- **P0 安装和隔离**：新版有独立名称、标识、后台服务、控制套接字、配置目录、钥匙串项和更新通道。升级、卸载、恢复均不能改动原版文件或账号。
- **P0 Mac 虚拟网卡**：在真实 Apple Silicon macOS 上验证撤销和实际 TCP/UDP 传输，而不是只看开关或创建接口。注入取消、后端退出、睡眠/网络变化及切换失败，断开后核对路由、DNS、系统代理、守护进程及防火墙所有权。
- **P0 模式切换**：适用组合为 WARP、WARP→OpenVPN、独立 OpenVPN，与可用的智能分流/全局/本地代理接管模式。选择新模式时，停止旧数据面和重连、取消探测和子过程、按记录恢复自有设置，重读验证后才允许开始下一会话。并发点击只保留最后一次意图。若不能确认，明确是哪项、保护是否还在，并保留可重试记录；不默默直连。
- **P0 Windows 虚拟路由回归**：将“网页能开”和“长连接可用”分开验收。先在隔离环境对比启用前、启用后、停止后及换另一个 TUN 后的实际 IPv4/IPv6 下一跳；覆盖物理网卡低跃点、同前缀竞争、VPN 端点绕行和已有局域网/其他 VPN 路由。切换只撤销确认由当前会话创建的路由，不强改 WLAN 跃点、不全局重置或删除其他适配器。使用自有测试服务验证长连接建立、保持和重连；Codex 远程设备上线作为经授权的独立实机验收，不能以普通网页或端口探测替代。一次改跃点或重连后恢复只算线索，不视作已定位原因，也不改现用机器。
- **P0 彻底断开**：主页有单独入口。取消启动、停止重连、收回本程序的虚拟网卡及代理，恢复本程序改过的网络设置；验证通过才显示已断开。重复执行安全。禁止清全局防火墙、删日志、杀其他 VPN 进程或关闭系统安全。
- **P0 OpenVPN**：导入 .ovpn 文件；支持至少一个已验证 UDP 配置。分别验证独立出口、WARP→OpenVPN。识别配置、身份验证、证书、握手、路由、恢复错误；不把成功导入当成功连接。凭据只在本机输入，必要时选择钥匙串。
- **P0 IPv6 前置传输**：将已授权 WireGuard IPv6 前置连接与 WARP 端点分别配置，前置传输的地址不等于 WARP 端点。受控验证先建立加密 WireGuard 会话，再经同一受保护路径完成固定对端的 H3 CONNECT-IP、双向 IP 数据、停止与重连；严格校验目标及代次，取消或路径失效后释放套接字/租约，不退回未选择的物理路径。真实前置提供方与 WARP 的兼容性、出口及速度另行验证，不能将受控对端测试标成真实服务已连接。
- **P0 Gemini 智能分流**：先对照以前曾成功的 AetherLink DNS 路由改动，针对实际域名、DNS 和 TCP/UDP 路径复盘。用官方支持的账号和网络地区，验证 Mac 客户端登录及发消息收到回复，同时验证国内流量仍按原策略分流。不能用 Web 打开、IP 国别或探测成功代替，不能保证绕过网站地区或账号限制。
- **P1 完整 UI**：新名称、Logo、系统字体与深浅色；重做首页、线路、配置、设置、诊断。最小窗口和中文/英文下主要操作无需滚动，键盘和 VoiceOver 可用。未通过测试的模式不伪装成可用。
- **P1 免费提供方**：保留 Proton；其他仅接官方允许第三方使用的免费方式。优先验证 ZoogVPN 免费 .ovpn 手动导入，自动登录只在官方接口明确允许、真实验证后提供。不使用退款账户、不买付费套餐，速度报告注明测试条件。
- **交付**：对应源码、GitHub Actions 测试链接、Apple Silicon 下载，明确是否 Apple 签名/公证；未验证包不称正式可用。

## 倒排计划（从可交付往前排）
| 相对交付 | 完成项和过关证据 | 预计工量 |
|---|---|---|
| T | 锁定提交和安装包，另附测试结果与回退说明 | 半天 |
| T−1 | Apple Silicon 从安装到打开、连通、切换、彻底断开；恢复与原版共存验收 | 约 1 天，取决于独立 Mac 和测试账号 |
| T−2 | 真机验证 Gemini 客户端；用已授权测试配置分别验证两种 OpenVPN 路径。UI 合入并过深浅色、尺寸、可访问性检查 | 约 1–2 天 |
| T−3 | 实现会话切换和彻底断开；失败不续连、恢复幂等；补中断、重连、快速点击与遗漏服务测试 | 约 1–2 天 |
| T−4 | 固定上游基线、合入已实测 DNS 修复；跑 Mac 网络恢复/虚拟网卡和 OpenVPN 模拟对端。并行画全新界面和验证提供方能力 | 已开始 |

T 是全部 P0 确实通过的交付日，不是承诺日期。签名授权、GitHub Mac 排队、测试账号或环境未到位，都会影响日期；不会拿未通过的构建顶替。

## macOS 12 Monterey 兼容性评估（Apple Silicon）
- 当前基线要求 macOS 13。Monterey 是单独的兼容目标，先审查，不为降低版本号绕过包检查或降级现有保护。
- 在兼容构建里分别审查界面、原生帮助程序、网络组件和被打包依赖的最小系统版本，以及运行时的系统 API 可用性。保留独立的 macOS 13+ 基线。
- 支持声明必须来自实际 Monterey 12.x / Apple Silicon：干净安装、启动、守护服务注册、虚拟网卡传输、使用 UDP 的 OpenVPN、断开和路由/DNS 恢复；新版和原版不互相覆盖。新系统上的编译和静态包扫描只是预检，不替代 macOS 12 实测。不得自行在用户电脑安装或升级系统。

## 已验证里程碑（2026-12-23）
- IPv6 前置传输：受控 Mac26 [51082881404](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51082881404) 正式通过 `route64_coordinator_connected_outer_udp_h3_and_clean_restart`，包含导入预检、连接本机受控 UDP 对端、加密 WireGuard、固定 H3 CONNECT-IP 双向数据、匹配代次及两轮关闭/重开；套接字释放后才释放租约。测试不使用真实服务、账号或用户配置，尚不能宣称 Route64→实际 WARP 或 App 已连接。
- 独立 OpenVPN：Mac26 [51109507491](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51109507491) 实际 root Agent 与普通 Engine 联合运行，两项测试均通过：导入证书、授权 socket、双向 IP 数据、FD 释放及网络恢复。测试使用本机受控对端，不是已启用的产品 App 或真实提供方；还需产品入口、TUN 和整机验收。
- Mac 首页与兼容设置 [51109777632](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51109777632) 15 项真实 Flutter widget 测试通过，包括双语言 760/1120 宽度、诊断/恢复、Gemini 代理设置。组合包仍待成功构建、安装和全流程验收。

- IPv6 可复用连接管理模块 [51136345592](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51136345592) Mac26 受控连接及重复关闭/重开通过，仍保留产品启用门槛。


## 2026-12-24 08:30 阶段验收证据（非发布）

| Gate | 已有确切证据 | 尚不可宣称通过 |
|---|---|---|
| OpenVPN 导入、连接、断开 | [Mac26 双配置重连](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51271663202)，[App/Engine/Agent 取消与恢复](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51360901467) | 真实第三方 UDP 配置、生产入口与凭据接入、安装后的对外收发 |
| OpenVPN 账号密码的私有所有权 | [Linux 正负认证](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51432240187)，[加密记录 revision 重新验证](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51454983092) 通过；单项测试实际通过 | 现有 App/ControlService 把已编辑记录精确交给同一 native dial 操作，实际 Mac 测试；不允许使用旧快照、泄漏凭据或用测试配置解锁正式连接 |
| Route64 前置 | [Mac26 受控 Agent/Engine WG+H3](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51247588227)，[Linux 40补丁编译](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51432322877) | Mac 注册身份和组合所有权运行验证、真实前置服务与已授权 WARP 服务；不可用 Linux 或合成出口代替 |
| 全量组合 | [72补丁实际应用](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51407943896)，[Linux 普通 Engine/Agent 编译](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51454653347) job/step success | Apple Silicon 实际编译、完整 app/dmg 验收、签名/公证及隔离安装；[Mac 组合队列](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51432291999) 零步骤取消，不能算验证失败或成功 |
| UI/智能分流 | 已有独立 Flutter UI 测试、已授权本机系统代理成功经验 | 组合版实际用户入口、真实 Gemini 客户端使用、微信/钉钉流量和切换恢复验收 |

发布判定：以上任何 P0 “尚不可宣称通过”仍未闭合时，保留 production gate，禁止把构建产物标记为可交付。零步骤取消仅记录调度现象，未获得 GitHub 调度/账单证据时不推断原因；仅在有新证据或新代码后安排一次合适的 Mac 验证，不进行批量盲重试。真实提供方测试须保持既有授权与安全边界，使用受控配置，不将真实账号、证件、原始私人日志或凭据写进仓库。

## 2026-12-24 12:30 验收增量（非发布）
- OpenVPN [51492861042](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51492861042)：Linux 普通 Engine 编译与加密 IPC 选择拒绝/操作代次防护，GitHub job 和全部步骤成功。对应 Mac26 [51493448738](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51493448738) 零步骤取消，未执行测试。
- Route64 [51493343317](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51493343317)：Linux 精确前置补丁、不可变注册配置和操作代次、便携 WireGuard 编译及受控反向 datagram callback 的全部步骤成功。不等于 Mac TUN/实际提供商验证。
- 因执行环境未启动，优先做可在 Linux 验证的不依赖系统网卡的所有权、取消、故障收尾回归；保留独立的 Apple Silicon 验收门槛，不因排队取消重复提交同一任务。真实外部连接、合格安装包、生产启用门槛均未通过。

## 2026-12-24 16:30 验收记录（非发布）
- OpenVPN [51509957790](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51509957790)：普通 Linux Engine 编译和加密 IPC 选择/操作 fence 的全部 job/steps 成功；仍不是 Mac Agent/TUN 或真实第三方连接验收。
- [Mac26 实际 Agent/Engine](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51493448738)、[Mac15 注册配置](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51383228198) 与 [Mac26 组合](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51432291999) 均为零步骤取消。优先一项必要的 Mac 验证，保持其余发布门控；暂不重复排队。
- Windows/Mac 长连接验收矩阵补充：分别记录 TUN off/off、on/off、off/on、on/on；分别验证被控主机注册/可见、控制端发现、实际会话建立、长连接保持与重连。观察 IPv4/IPv6 有效路由、DNS、系统代理和恢复所有权；用户实验表明手机可发现主机而 Mac 控制端尚可能无法连接，不可将可见性等同于连通。先受控实验，真实云服务验收仅在支持及授权范围内执行，不改使用中的机器。

## 2026-12-24 18:30 验收增量（非发布）
- OpenVPN 使用已通过 Linux 的 malformed identity / concurrent operation fence / cancellation / exhaustion 回归，合入同一套原生认证 Mac 工作流；未改变 root Agent、实际 kernel utun、密码握手、共享 Stop、资源回收和原版命名空间断言。
- Mac26 原任务在调度阶段取消；为完成单一必要验收，切换同一工作流到 Mac15 Apple Silicon，加入精确测试输出断言。[e16e37f2](https://github.com/Bianbian986/usque-cloud-build/commit/e16e37f2a4fa3d05b04ab0f9048f24fc0f6a82a1)，[51565496188](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51565496188) 已注册 queued，尚无新 Mac 成功证据；下一次核对该任务实际步骤与日志，再决定是否继续 Route64 gate。Mac26 验收仍保留，不把 Mac15 或 Linux 验证等同于 Mac26 或真实第三方服务。

## 2026-12-24 20:30 验收增量（非发布）
- Mac15 原生认证 [51565496188](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51565496188/job/159370978505) 零步骤取消，公开作业注释明确 hosted runner 未取得、内部服务器错误与 ARM64 capacity constraints；这是执行资源问题，不是编译或测试结论。不重复触发相同 Mac 作业。
- 新增独立 [19项扩展补丁组合预检](https://github.com/Bianbian986/usque-cloud-build/commit/8ee0487acffa44f5294528c244a30daab05170ab)，保留原72项组合验证与产品门控；将最新 OpenVPN 私有凭据、启动/回收、Route64 注册/反向数据/代次补丁分别按明确依赖叠加，逐个验证 Git blob、git apply --check 与普通 Linux Engine/Agent 编译（能走到该步骤才执行）。[51585101082](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51585101082) 已排队，未宣称组合编译或 Mac 实测成功。


## 2026-12-24 21:30 验收增量（非发布）
- [51585345041](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51585345041/job/159437254857) 的 portable-compile job 和所有步骤均 SUCCESS：72 base + 19 扩展 blob 的精确应用、observer predicate 对齐、普通 Linux Engine/Agent 编译通过。原始日志下载暂不可用，依据 GitHub job/step 记录，不宣称 Mac-only 代码或实机功能通过。
- 新增扩展组合的普通 Linux 全 test-target 类型检查（不执行测试、不安装、不发布），用于暴露原普通编译未覆盖的跨补丁测试接口冲突；该新检查尚未完成，仍保持 Mac 组合与真实外部线路的独立门槛。


## 2026-12-25 10:30 验收增量（非发布）
- 组合 91 项精确补丁的普通 Linux Engine/Agent、测试目标检查及五项受控回归 [51604537535](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51604537535) 全部 job/steps 成功。
- Intel macOS 26 [51661662804](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51661662804) 的普通编译、专用测试目标、四项真实本机 IPC（socket 归属、错误恢复、二次 Engine 拒绝和 stale endpoint 保护）均通过；该结果不能替代 Apple Silicon 的真实 root Agent/TUN 和外部线路验收。
- Apple Silicon [51678658241](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51678658241/job/159748419053) 在执行前取消，明确调度容量问题；未产生代码测试结论，不盲目重排。
- [51693941298](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51693941298) 的 portable-compile job 和全部步骤 SUCCESS，包括新增三项有界、非特权的 native OpenVPN 本地 IPv4/IPv6 握手/数据/重协商/停止以及合成用户名密码正负认证，依据 job/steps，原始日志未能下载。不得称真实服务商连接通过。
- 下一验证顺序：组合 Apple Silicon ordinary/feature 与四项 IPC 在可用标准 runner 上通过，才单独执行 root Agent/TUN 模式；分别验证已授权真实 OpenVPN 和 Route64 -> WARP 前置的双向流量、停止、重复连接及系统状态读取，保留失败证据。当前合格安装包、真实外部路径及产品启用仍未验收。

## 2026-12-25 12:30 验收增量（非发布）
- 保留 91 精确补丁的 Mac 普通用户 IPC 与 feature 编译门槛，新增三个已审查的合成状态机用例：工作进程退出后不得复活连接状态、取消等待者后保留 worker 直至清理收据、worker panic 不得声称已经清理。仅使用普通用户和本机任务，不启动 helper、TUN 或外部连接。提交 `6f9a77f2e43ab17edb656b6486299c80128d1e0c`，Intel Mac [51725573536](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51725573536) 与 Linux [51725541592](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51725541592) 已实际启动，尚未获得最终结果。
- 下一轮先核对这两个作业真实退出及测试条目；新 Mac 回归若失败按具体日志修复。ARM64 容量取消仍未解决，不重复无证据排队。真实外部 OpenVPN、Route64 前置、Apple Silicon 原生组合与合格安装包未验收。


## 2026-12-25 14:30 验收增量（非发布）
- [51725573536](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51725573536/job/159902277952) 原始日志确认 Intel macOS 26 普通与专用测试目标编译、四项 current-user IPC 和三项 standalone owner 生命周期回归均各自 1 pass/0 fail；[51725541592](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51725541592) 的 Linux 组合预检全部步骤 SUCCESS。
- 新增组合 Mac Route64 的真实模块精确反向 UDP 向量测试（有效校验和的非匹配探针、8415 个单字节突变、截断和多余字节拒绝），仅测试内存函数，无外部网络、helper、TUN 或 sudo；提交 e8b54d328af620aa839ba88afb1ead92c3343921，Intel workflow 53fa115c851253ace308eb180f1a29ba7f350632。待下一轮核对实际执行。
- Apple Silicon 容量阻塞仍未解决，外部线路、真实 TUN/Agent 组合和正式安装包门槛保留，不以 Intel 或单元测试代替。

## 2026-12-25 16:30 验收增量（非发布）
- [51739622697](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51739622697) Linux 组合 job 及所有步骤成功。[51739635767](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51739635767/job/159947292058) Intel Mac 原始日志确认普通 IPC/owner 前七项通过；新增 Route64 向量未运行，编译测试目标失败：`usque_openvpn::interop_tests` 受 `interop-test` feature 控制，组合测试命令漏开该依赖 feature。不是 Route64 向量断言失败。
- `8951fb92e5fd7c500ad2458cca66ebfcb11c62ac` 仅修测试命令，启用 `route64-fixture,usque-openvpn/interop-test`，不改产品门槛。Linux [51756178685](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51756178685)、Intel Mac [51756195267](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51756195267) 已启动，待按实际日志核对。ARM64 实际组合、服务商线路和正式签名安装包均未获验收。


## 2026-12-25 18:30 验收增量（非发布）
- [51756195267](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51756195267/job/160000422307) Intel macOS 26 原始日志确认普通/专用 test target 编译成功，四项 current-user IPC、三项 owner lifecycle 和一项完整 feature Route64 反向 UDP 向量全部各 1 pass/0 fail；修正测试 feature 后第八项已实际执行通过。[51756178685](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51756178685/job/160000368609) Linux 普通组合编译所有步骤成功。
- 新增 exact macOS 91补丁组合的三项 native OpenVPN 非特权回归：真实本机 IPv4/IPv6 UDP 握手、数据、重协商、停止及合成正确/错误密码认证。保持原八项和严格单项退出断言，提交 ba5d19b2094733ea3235d1c61cb1bb5750344d2e，Intel workflow 5e59b0acc0f078a5abbc83a9bdebdb926b604e4f，待实际结果。无真实账号、外部服务、root/TUN、安装或发布。
- 下一门槛仍是 Apple Silicon 真实组合、受控 privileged Agent/TUN、真实已授权外部连接；ARM64 runner 无新容量证据，不盲目重排。正式签名安装包仍不得交付。


## 2026-12-26 04:30 验收增量（非发布）
- [51786024709](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51786024709/job/160096223676) Intel macOS 26 实际本机受控 OpenVPN kernel utun，ordinary Engine 与 root Agent 认证 IP 往返/反向 UDP，root/child 各 1 pass，清理通过。非真实外部提供方。
- [51800493108](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51800493108/job/160142332001) exact92 Route64 安静密钥库负向用例、注册选择、真实 root Agent 与普通 Engine 认证 WG/H3 双向本机逻辑 mux、停止和清理 root/child 各1 pass。不是 kernel utun 或真实 WARP 服务。Linux [51800400475](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51800400475) 全步骤成功。
- [51815572747](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51815572747/job/160233231712) 第二次 Intel ordinary App 真正构建通过，包标识隔离、x86_64 Mach-O、嵌入 fixture 标志关闭及深层 ad-hoc 签名核验通过，production_capable=false。初次中断日志404且步骤未闭合，原因未确证；仅有一次受控复试。Linux [51815464521](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51815464521) 全步骤成功。未生成DMG、未安装或启动，不是正式签名或公证包。
- 新增真实 Mac 构建后所有内嵌 Mach-O 最低系统 load command 审计（不降低任何版本、不改变生产门控），用于检查声明 macOS 13.0 是否与实际二进制一致并明确 Monterey 12.x 障碍；代码 b8dee22f9f16e2ea8604989396cc3f6a52913d2b，工作流 ff0f6834c917c66ad8db72cee6151fcc6875c809。尚待真实结果，不等同 macOS 12 或 13 运行支持。Apple Silicon 实机与真实外线、正式发布门槛仍保留。

## 2026-12-26 06:30 验收增量（非发布）
- [51844053384](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51844053384/job/160281257948) 原日志确认 exact92、普通 Intel App 构建和隔离/签名再次通过。实际 Mach-O 六项：App/FlutterMacOS 两个 framework 声明 10.15；AetherLinkNative、usque-engine、usque-agent、usque-agent-maintenance 四项均为 13.0，超过 13.0 的零项、未声明零项。故现有构建不支持 Monterey 12；仅静态最小版本，不证明 macOS 13 运行兼容性。生产门控仍关闭。
- 因 Intel 普通包及六组件真实审计均通过，新增一次不同验收目标：macOS 26 Apple Silicon 普通原生包构建、嵌入 ARM64 slice、最低系统和临时签名，实际 native runner uname arm64 守卫，绝不把 Intel 结果当 ARM。保持 92 原补丁、普通用户、无安装/启动、正式发布、外部测试。helper cae891306807c83cafeb791d8973a434c9858650，组合入口 1d1cd5c230cde4776537ea6edc50d73421992da8，独立免费标准 runner 工作流 afd7263ca34ad30a80400561e8d4236eb558a252；如无容量再次零步骤取消，不盲重试。仍需真实系统运行、外部线路、原版共存及正式交付包验收。

## 2026-12-26 08:30 验收增量（非发布）
- [51858227624](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51858227624/job/160326826745) macOS 26 标准 Apple Silicon runner 实际执行，native arm64 Rust／Flutter 构建通过，6个 Mach-O 组件均有最低系统声明，App 10.15、FlutterMacOS 11.0、四个关键组件 13.0，无超过13.0或未声明项。隔离包标识、普通构建、ad-hoc 签名检查通过；production_capable=false。未安装、启动、真实连接或签名发布。
- 已有真实 ARM 容量证据，启动独立的普通用户运行验证 [51871456873](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51871456873)，workflow 20ee2ca0a2a0fadb36ea224bc5dc16581bcb1751，复用经过 Intel 验证的 exact92 现有 --verify-mac-arm 模式，仅允许4个当前用户IPC、3个owner生命周期、1个Route64精确反向向量及3个本机OpenVPN UDP/认证测试。原92补丁和生产门控不变；没有 sudo、外部线路、真实账号、安装、发布。按真实原日志判断，不以此次静态构建代替运行验收。


### 2026-12-26 10:30 CST — native ARM64 ordinary runtime and next root gate

- [51871456873/job 160369405046](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51871456873/job/160369405046) succeeded on native `macos-26-arm64`: four current-user IPC, three owner lifecycle, one exact Route64 reverse vector, and three local OpenVPN loopback/auth tests (11 individual one-pass/zero-fail results). Ordinary Engine/Agent and feature-gated test target typechecks also succeeded. No root Agent / kernel TUN / real provider / installed App / release acceptance is implied.
- Next isolated native ARM64 OpenVPN root Agent and ordinary Engine kernel-utun gate: [51884907145](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51884907145), in progress. Explicit architecture selection retains the hosted/disposable, namespace absence, exact pinned source, narrow fixture selector, recovery deadline, and strict two-pass/marker gates, plus native Mach-O checks for both test binaries and recovery executable. Intel modes remain architecture-restricted. No production gate changes or real provider/credentials. External route, signed release and actual product installation remain outstanding.


### 2026-12-26 12:30 CST — native ARM64 root OpenVPN kernel-utun, next Route64 gate

- [51884907145/job 160412701689](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51884907145/job/160412701689) succeeded: `macos-26-arm64`, native `arm64` both fixture test executables plus recovery, exact combined patches, both root and ordinary child one pass and zero failures, actual authenticated OpenVPN IP roundtrip through real kernel utun, reversed UDP reply, operation-local receipt and cleanup. This is a disposable hosted Mac, not an installed product, external provider or release package.
- Next [51897271523](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51897271523) native ARM64 Route64 local reverse logical mux. Explicit architecture and mutually exclusive reviewed fixture selection retained, same 92 exact patches, strict selection/vault/peer/cleanup markers, no actual Route64 kernel utun, external WARP, credentials, production install or release. Helper fa4cc93111c6da976816ed2f48e992e8ec775e3a, entry 63c4fa21319b58d95fd254e98b6727984452b127, workflow 538df767ae7dffc80a5b85c54a7eb8406a026dd8. Await actual logs.


### 2026-12-26 16:47 CST — Route64 本机真实内核 UDP gate（非发布）

- [51910559243/job 160494617654](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51910559243/job/160494617654) native ARM64 负向边界通过：真实 Agent 的 Route64 保护-only outer lease 不能采用普通 WARP finalization，不能交付 utun；路由、DNS、控制候选无变更，PF 验证及既有逻辑 mux/清理通过。保留独立的 exact92 与负向 gate。
- 正向 [51923038745/job 160534611761](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51923038745/job/160534611761) 在提交 `056f20e0e36e0abc1e181b386c8c33f12caf5661` 全部步骤成功，原始日志核实：72 base + 19 exact extension + 1 quiet-vault correction，再加独立正向测试 patch；Mach-O 为 arm64；实际 root Agent Configure/OpenTun/Commit、普通 Engine 取得真实内核 utun、共用 Darwin pump、经已认证 WG/H3 本机对端，普通 UDP 应用实际收到了反向 payload；root/child 各 1 pass/0 fail，初始化前网络快照、释放及清理验证通过。严格变更 MTU 和 stale fence 拒绝、独立有效校验和的非授权 payload 无应答也属于这一个测试。首次 [51922600618](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51922600618) 只是 patch hunk context 未应用，未发生编译或运行，按实际 exact combined source 修复后复试成功。
- 同次 [51923038635/job 160535123059](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51923038635/job/160535123059) Linux 普通 portable Engine/Agent 预检成功，不作为 Mac 内核证明。
- 本次确立 **受控本机真实内核 UDP 流量 gate**，不是产品 App 连接：macOS hosted fixture 专用 Route64 plan dialect 仍然 cfg(test)、仅允许隔离 runner/固定 synthetic plan；初始保护按 test-only stage 取得，真实外部 Route64/WARP 均未拨号。正式生产 Prepare/Configure 授权、实际用户安装和外部 IPv4/IPv6/TCP/UDP、连续连接/退出和故障恢复、性能、签名/公证、产品启用与发布门控仍未验收，不得开关 production gate。

下一最小安全门槛：先做独立非特权 typed Route64 plan/scope 的验证和 fence/owner 负向回归，分离 physical outer 与 inner WARP 地址、冻结注册 profile 配置及安全凭据版本，确保仅一个外层 UDP grant、禁止未经许可的物理 WARP/control/probe/fallback，且 stale、重复、改参、非 Route64 目的及取消均 fail-closed。后续在明确仍关闭产品开关的隔离测试构建中逐步替换 test-only stage 为真正 IPC Prepare 校验，保留真实 Configure/OpenTun/Commit 与同一普通 UDP + root 清理 gate；完成外层丢失、启动取消、双向切换和连续关闭验证后，再评估独立授权的真实提供方测试。绝不借本机 fixture 批准 production 或接触真实账户/端点。


### 2026-12-26 17:30 CST — Route64 typed scope 与真实 Prepare IPC（非发布）
- 第①阶段 [51924802331 Linux job 160540214490](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51924802331/job/160540214490) 与 [ARM64 Mac job 160540214787](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51924802331/job/160540214787) 皆全部步骤成功，提交 `f233da38e1293e80e8c26fe64fba2bce9a9b47b8`。Mac 原日志五项各 1 pass/0 fail：纯 typed profile/network/recursion、physical escape/mixed context、handoff/retirement；Engine FeatureUnavailable/cancel 不变、普通 Agent Route64Outer deny 不变。Linux 严格运行三个对应 core 用例，原日志 connector Transport closed，依据 job/step 和精确命令确认；不称真实生产调用。
- 第②阶段 [51926716480/job 160546261087](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51926716480/job/160546261087) native ARM64 全部步骤 SUCCESS，提交 `e0ca47a931d52f6be59e49e73e4631ed491c480f`；原日志确认 exact92 + kernel、typed、IPC 独立测试补丁，普通 Engine/Agent compile 且 Prepare release-gated；真实已审 child 发出带当前本地测试 vault revisions 的无密钥 metadata，实际 framed Prepare IPC 绑定 root audit owner、connection/fence 与独立 root expectation，真实 root journal/protection、exact outer UDP grant，Configure/OpenTun/Commit 与 ordinary 应用实际收到反向 UDP，root/child 各1 pass/0 fail、Agent 清理确认。错误 owner/connection/账号、peer、revision、MTU、地址、fence 在同一 handler 拒绝且无 native receipt。此次 **实际 IPC Prepare 已取代 test root direct stage**，但该 wire dialect 仍只在隔离 test 构建有授权，普通 release Agent 无条件 ReleaseGated，正式 Engine Route64 仍 FeatureUnavailable。测试 vault 的 4/2 revision 是实际 synthetic mutation counter 与独立 fixture expectation，不是生产 Keychain API；真实完整 scope metadata crash 持久化、实际外部授权 WARP/Route64、双栈TCP/UDP/性能、安装 App、签名发布仍未完成。
- 下一阶段最小安全验收：在现有隔离 authenticated Prepare + kernel UDP 上做 outer 丢失/取消/断开失败可恢复与连续切换生命周期故障测试；实际 native root journal 核对 readback、不得直接物理 WARP fallback。另行设计完整非密钥 scope durable receipt 的安全升级兼容（旧普通 recovery binary 不应误解析未知字段），并实现实际 vault record revision 可信读取/编辑校验。保持正常生产门控和未授权外线关闭。


### 2026-12-26 18:33 CST — Route64 真实故障与恢复验收增量（非发布）
- [51929455829/job 160554922040](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51929455829/job/160554922040) native ARM64 实际执行、raw logs 证明连续前两轮各普通 child 1 pass/0 fail：在真实 outer UDP 已观察 WireGuard initiation 时取消启动（无 Configure/OpenTun/Commit），exact grant 释放、Disconnect 与原始网络快照恢复；在真实已 Commit 后 root 关闭单个 exact physical outer socket、保持 PF permit，应用 UDP 无回复，owned 数据面报告失败，重复 shutdown 保持 terminal worker error、无另拨 socket、Disconnect 清理原网络。第三轮真实 Commit 后注入 Disconnect 恢复错误，原夹具误要求 Io（实际 `map_error(Other)=RecoveryIncomplete`），在恢复断言前停止；此轮 wrapper 总体失败，deadline supervisor 调用恢复，不得称 ARM 三连续完成。
- 仅修改第三轮 wire failure 测试断言为真实 RecoveryIncomplete（`54bffc0e96485ef3fda8ad10857b3d72cfeb327c`）；[51930769819/job 160559026210](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51930769819/job/160559026210) 在排队后零步骤取消，未执行代码，不盲重排。
- 独立 [51933247351/job 160566873994](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51933247351/job/160566873994) standard Intel macOS-26 实际 targeted Disconnect recovery 通过，提交 `cf4b3abd1dfc2bb5cb527df2e726d791e9ad209c` 全步骤 SUCCESS。原始日志证明 native x86_64、实际 authenticated Prepare 与 kernel Commit，route restore 前注入失败，真实 Disconnect 返回 RecoveryIncomplete 并保留 native receipts/PF，普通 Engine 关闭 owner stream，实际 Service.lost handler 恢复、重复管理员恢复幂等、原网络快照与 clean journal，root/child 各1 pass/0 fail。runner 不接受另两故障或成功 UDP marker，仅补第三轮。Intel 不是完整 ARM 同 namespace 连续三轮。
- 三种单独故障均具真实受控证据；ARM 同一 native namespace 的完整连续三轮仍需有新免费 ARM 容量证据后单次验证，不以混合架构替代。生产 gate 保持关闭；无外部服务、真实账号、正式 App 安装、性能、签名/公证或发布验收。


### 2026-12-26 19:25 CST — 非密钥 scope durable receipt 跨进程恢复（非发布）
- [51938468681/job 160583334476](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51938468681/job/160583334476) standard Intel macOS-26，提交 `bc8093761d9824b7a90daf98cb2e07395bfac713`，全部步骤 SUCCESS。raw logs 确认独立 durable patch、普通 Engine/Agent compile 且 release gate 保持，native x86_64 test 与 ordinary recovery executable。root SecureStore 以独立 non-secret sidecar 在实际授权 Prepare 前保存 intent，在真实 Commit 后 durable actual lease/interface；root 只终止 exact audited ordinary child，未ReleaseSocket/Disconnect，root test进程退出留真实 native journal（1 pass）。独立本地 watchdog 中另进程运行 ordinary non-test Agent --recover-state 成功；新 root test 复读实际清洁 native journal、原网络快照、完整 sidecar envelope SHA256 前后完全相同（`96881e9d492a882f1ae84516add6aa99d83d0cc7e42455cf6b37a89b5b5e741a`），错误schema/revision/递归peer/未知字段拒绝且未改证据，确认native clean后才retire sidecar（另1 pass）。有意SIGKILL ordinary child 不计通过。首次 [51936359545](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51936359545) test compile 的 pinned sha2 hybrid Array LowerHex 不支持，修正逐byte hex格式，未执行 root fixture，非运行故障。
- 此证明 **隔离 root sidecar 与同一 exact tree ordinary recovery binary 的跨进程兼容**，原严格 transaction/native receipts schema 与生产 gate 均未修改；不等同旧已发布安装包升级兼容、生产scope自动恢复/replay、真实Keychain revision获取或外部真实WARP连接。下一步独立以测试账户/加密记录构建真实 vault revision generation/compare-before-use 的可信编辑与跨进程验证，禁止真实用户账号、凭据、外部线路。ARM同一连续三轮仍未验收，须新免费ARM容量证据；实际签名、安装、外部线路和正式产品启用仍未验收。


### 2026-12-26 20:33 CST — 持久加密身份记录内容 revision（独立平台试验，非发布）
- [51948118530/job 160613620261](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51948118530/job/160613620261) standard hosted Intel Mac 全步骤 SUCCESS，提交 `0d21c940545ba051a1c902c0bdee36f03ddc6e4f`，独立精确 patch blob `3b23a6c0b36286c43b9ff00c2abadfd91bc27de7`。固定上游原版 usque-platform 实际 AccountKeychain packed identity 与 AES-256-GCM SealedKeychain，代换仅底层 OS key holder 为新建临时目录独立 0600 测试 key；不打开登录 Keychain。新鲜读锁内重新鉴权 sealed file 并选择完整 packed record，域分离 keyed HMAC 内容指纹仅在内存比较、不打印/持久化。原日志 parent 1 pass/0 fail，独立进程无关记录写、目标凭据编辑、目标删除各 1 pass。无关编辑仍匹配；旧普通缓存尚存旧值，新鲜认证读实际拒绝已更改的 pinned 内容；密文篡改与删除拒绝，无回退，临时 vault 和 key 已清除。
- 此次是实持久加密记录的 **内容比较**，非 synthetic mutation counter；仍非单调/ABA-safe generation、真实 OS Keychain 授权、组合 exact92 后 Route64 IPC/运行或生产批准。测试中 ring deprecated constant-time helper 一条 warning，正式实现应使用受支持的 HMAC verify/等价接口，不沿用旧 helper。下一步设计原子同一 sealed record generation（完整更新与删除/恢复一并 fence，明确防 ABA/rollback 范围），齐备 trusted profile revision 并把新鲜读取、身份快照与 Prepare 前校验并入独立隔离组合试验，保持普通 production deny/FeatureUnavailable，不接真实外部线路、账号或发布。ARM 完整连续故障门槛仍未验收。


### 2026-12-26 20:38 CST — 支持的 HMAC verify / ABA 内容比较边界
- [51948823147/job 160615855511](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51948823147/job/160615855511) 标准免费 Linux，提交 `8f919eed779d0fe023927d92fe7817fe4d9fcf5a`，独立 exact blob `645ec1f32fbb52bdbf5f95e8b58c89d0bdd715f0`，全部步骤 SUCCESS。使用上游 Linux test 支持的同一 packed/AES-GCM sealed storage；用受支持的 `ring::hmac::verify` 在新鲜鉴权锁内比较并预分配 zeroizing input；无旧 deprecated constant-time warning。raw logs parent 1 pass/0 fail，独立进程 unrelated/change/restore/delete 各1 pass；A→B旧内容 pin 拒绝，B→A 恢复原记录后原 pin 再次匹配，新 B pin 拒绝，明确 **content comparison 不是 monotonic generation / ABA fence**。密文篡改/删除仍拒绝、独立临时 key/vault 清除。非生产授权或 OS 登录 Keychain。
- 联合候选 `9abc82982a5c8c8c9fca823cfcb9dba7101c8f10` 仅显式 Intel hosted mode，exact92+kernel+typed+IPC 后额外 exact transform；[51949602708](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51949602708) 尚在执行，未宣称通过。目标是普通 Engine 真持久 synthetic identity vault 内容 pin、root 独立在编辑前后对同一真实测试 vault 鉴权，完整 32-byte pin 作为附加 Prepare 内容校验，与既有 uint64 synthetic generation 分离。旧 pin/空 pin/改字节在 native grant 前拒绝，fresh pin 后沿用受控 kernel UDP；root 仅允许读取新建临时测试 key，无真实 Keychain/提供方/发布。生产实际获取可信 revision/跨进程授权与 generation fence 仍需独立设计。

- 20:49 CST 静态复核发现原 exact Route64 patch 已设置 Engine `macos-test-tun` 的 transport fixture feature，故保留原值后追加 platform test-vault feature，修正 `6de05f82ce630a59d6d6914f4a435e395fd4386c`；exact transform blob `06afd467a86c4396bd5b04694f93642053836c9c`。本地无执行权限，仅从公开 pinned 上游10源文件与95个按序补丁逐 hunk 重建，28个相关补丁与修正30处上下文均精确匹配（静态结构证据，非编译/运行）。旧 [51949602708/job160618324320](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51949602708/job/160618324320) 尚无实际步骤；修正 [51950029723](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51950029723) 同一隔离工作流组等待，不再盲目重排。无实际组合 IPC 结论，等待标准免费 Intel runner 真实执行及 raw logs；普通 Linux preflight 不能替代。

- 21:30 CST 后验核查：[51949602708](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51949602708) 已取消；修正 [51950029723/job160621345429](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51950029723/job/160621345429) 实际应用 exact92+kernel+typed+IPC+content transform，13:03:15 UTC 原日志显示普通 Engine/Agent compile success / release-gated，随后 native runner 原 guard 尚未认识独立 Intel content fixture，抛出 `Route64 kernel requires explicit ARM64 fixture, except distinct Intel recovery targets`，未进入 native test 构建或 root/ordinary 子进程。静态核查八布尔参数×三架构（768组合）仅一个许可变化：x86_64，route64/kernel/ipc/content=true，其余模式 false；旧模式和不合法组合不变。提交 `509902efa6eb2bc28e737472bfb1917878a087dc` 仅将新模式加入显式 Intel kernel fixture 例外（仍有独立 content Intel/IPC/互斥检查及原 hosted/disposable/namespace/marker 检查，不等同生产授权）；一次标准免费 Mac 复验 [51954454057](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51954454057) 排队，未宣称 native 执行/通过。


### 2026-12-26 21:51 CST — 真实加密身份内容 pin + authenticated Prepare 联合门槛（非发布）
- [51954454057/job 160633527076](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51954454057/job/160633527076) standard hosted Intel macOS-26，提交 `509902efa6eb2bc28e737472bfb1917878a087dc`，全部步骤 SUCCESS；raw logs 明确 exact92+kernel+typed+IPC+content transform applied，普通 Engine/Agent compile success（ordinary Prepare release-gated），native Mach-O x86_64 test binaries and recovery。13:51:34 UTC 实际 root 独立读取、认证 synthetic sealed packed identity 的 old content pin，普通 child 确认 root barrier 后实际修改 AccessToken 并经新鲜鉴权拒绝 old pin；真实 audited Prepare handler 拒绝 root 独立旧 pin、空 pin、修改 pin 与已知错误 metadata，无 native state/receipt；真实 full32-byte fresh pin 通过 root 再鉴权的同一 synthetic sealed record 后实际 authenticated Prepare、原 exact owner/fence/lease、Configure/OpenTun/Commit，普通 UDP 实际经 kernel utun+共享 Darwin pump+本地认证 WG/H3 收到反向 payload。ordinary child 1 pass/0 fail；root 原网络快照/closure、临时 synthetic sealed vault 与 key 清除，root 1 pass/0 fail，native runner 严格四个新增 marker + 原 IPC/kernel/cleanup marker。
- 原日志确认 `Exact hosted Intel independently authenticated encrypted identity content pin and stale Prepare rejection with local kernel UDP passed; test-only, not generation, production or real Keychain authorization.` 此次真实联合能阻断已编辑内容的旧 pin，与之前 synthetic uint64 generation 分离；仍 **不是单调防 ABA/回放 generation、实际 front 持久 revision、生产可信 vault authority/OS 登录 Keychain 授权、ARM同namespace连续三故障、正式App签名安装或外部真实 Route64/WARP 验收**。测试用 root 仅读取新建独立 synthetic key；正式 root 不应接触真实用户 Keychain/凭据。保持所有生产 gate 关闭，不发布。


### 2026-12-26 21:58 CST — 实持久 generation 原子变更 / ABA / 重建（独立候选）
- [51957745762/job 160643836409](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51957745762/job/160643836409) 标准免费 Linux，提交 `229e372f160ef4b94be829d758d12a8d62a5d221`，独立 patch blob `1560a73d894f2e78663759dff49b0499559d3815`。所有步骤 SUCCESS，ordinary usque-platform compile成功且非test不编入candidate。raw logs parent 1 pass/0 fail，真实独立进程 reopen/edit/restore/rewrite/delete/recreate 各1 pass。既有 packed AccountKeychain 与实际 AES-GCM SealedKeychain 的一个锁内、一个原子密文写入中记录 versioned epoch+counter+active/deleted；test-only opt-in 默认关闭，既有生产 writer 不改。实际 A→B→A 内容恢复后两旧 generation pin 均拒绝，同内容 rewrite 也递增；删除保留 epoch/tombstone，独立重建继续递增（1→6），独立进程 readback持久；overflow拒绝更新且原密文字节不变、sealed篡改拒绝，legacy无generation读不静默生成，显式写才产生独立epoch，临时synthetic vault+key删除。
- 范围：在所有 opt-in writer 参与的同一可信 sealed map 中，不重用 generation；与前一 HMAC内容 pin互补。**不证明恶意整文件旧快照 rollback、已有旧版本writer改写/ABA绕过、真实登录 Keychain、生产实际授权、front profile持久 revision、root旧lease跨进程不可复用、外线或发布**。生产需受信任的当前用户 vault authority，独立 root authentication 不读取真实用户凭据；必须统一所有 identity writer（replace/put/delete/migration/clear/reset）、原子 generation readback、legacy升级与拒绝旧writer机制，并让真实 Agent owner/connection/fence/不可重用进程 nonce绑定generation和exact lease，拒绝 restart 后旧lease即便generation相同。此候选只在上游独立test启用，不能打开正式Route64 gate。


### 2026-12-26 22:34 CST — generation 与跨独立 root 实际 lease 候选（待执行）
- 独立联合候选 `789d6ed6c41018d17db8e61c7e2747a31450c708`，exact content stack + actual generation patch 后加 32处 exact transform、完整 generation+HMAC 同一次锁内鉴权，Prepare 与真实 native outer 授权前/记录后复核，root 独立新session UUID/owner/connection；第一 root 通过真实 synthetic vault A→B→A 后拒旧 generation 即便内容相同，取得本地 UDP lease并清理、保存非密钥旧 owner/connection/fence/lease ID/generation receipt。第二独立 root/ordinary child 用同一持久 generation 新授权，若数值 lease ID 碰撞仍拒旧 owner/connection/fence 的真实 Release handler，保留新 PF 与本地双向 UDP，清理与退役证据；不重复已经过的 H3/utun 或故障循环。静态 1536 guard 组合只有独立 x86_64 generation 模式允许；其它架构/旧模式不变。
- [51959447750/job 160649124255](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51959447750/job/160649124255) raw logs 两个 transform APPLIED、ordinary Engine/Agent release-gated compile 成功，Engine native test compile 成功；Agent test compile E0277，非密钥 `GenerationLeaseEvidence` 未 derive Clone（原 `journal::Evidence: Clone + Serialize + DeserializeOwned` 的要求），不曾实际运行 root/child/lease。最小修正 `c315088c14685a49f6af2a8c31c89c1f74c03693`（transform blob `6c21d49c9be3ac2baa56069247a7a41d32696a8d`）仅补 Clone，不改授权或 native gate；有明确编译根因的一次标准免费 Intel 复验 [51962302845](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51962302845) queued。普通Linux preflight不能替代真实租约生命周期。

- 22:57 CST [51962302845/job160658100476](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51962302845/job/160658100476) 修正后普通+native Engine/Agent/recovery 编译均成功，native x86_64，实际第一root测试在0.10s 进入前置 `NotFound`，不存在的首阶段 sidecar 被错误调用必须已有文件的 `SecureStore::load`；无 grant 执行。修正 `8d2669104b7e5d4fc8790cc0836a6156766336df`（transform blob `486b0f2234596e92cd844ecc228e73118ad6e503`）要求首阶段仅真实不存在可开始，第二必须严格已有有效 receipt，其他I/O拒绝。
- 23:21 CST [51964995589/job160666583998](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51964995589/job/160666583998) raw logs 15:21:31 UTC 已有**第一实际阶段通过**：ordinary compile/native x86_64、独立root读取原 generation、child真实ABA、root在旧generation原内容等同下拒旧 pin，fresh generation真实native socket lease、普通UDP真实双向，child1 pass/root1 pass，确认首进程原物理快照清理且旧lease证据已保存。第二独立root启动0.00s被 `previous native namespace not clean` 文件存在guard阻止（cleared native journal envelope仍保留，并非未恢复）。因此整个双进程 wrapper FAILURE，**没有新root下旧lease重放结果**。下一修正应仅首阶段要求journal不存在；第二不得删除或重建现有journals，要求严格open/validate实际空transaction/native receipts和旧root-owned sidecar、原网络快照后才能进入新授权。


### 2026-12-26 23:50 CST — 实际 generation-bound lease 跨独立 Agent 重启与旧租约拒绝（非发布）
- 根因修正 `b51a95b9151b0d9ca8fcb7e665d2a5929eb43b13`（exact transform blob `b2df2357eda61555e4a3e076af8e2064d5cc3dc6`）：仅 first 阶段初始化 fresh namespace；第二不调用 initialize_state，原 root-owned/private 两份真实 journal 保留，经 root-parent校验和新独占service lock，严格open_state检查实际 empty transaction/native receipts、旧root sidecar、同 generation 和原物理快照，不删除、不重建、不放松授权/生产 gate。
- [51968035708/job 160676266644](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51968035708/job/160676266644) standard hosted Intel macOS-26，全步骤 SUCCESS。raw logs 15:27:48 UTC exact content/generation transforms applied，15:36:28 ordinary Engine/Agent compile release-gated，15:49:56 native Mach-O x86_64。15:50:04 两个**独立真实 root Agent 进程与各自普通 audited Engine child**：
  - 第一root独立读取原实际generation，ordinary child 对同一 synthetic AES-GCM packed identity 做 A→B→A；root实际 Prepare 拒绝旧完整generation，HMAC内容相同（仅generation差异），fresh pin 同一锁内认证，实际 native Outer lease 申请前/记录后复核；ordinary child实际获得 descriptor 并本地 UDP 双向、真实 Release/Disconnect、原物理快照清理；root保存旧非密钥 owner/connection/fence/lease/generation evidence，root/child 各1 pass/0 fail。
  - 第二独立root确认保留 journal 严格空、原物理快照及同一 authenticated persistent generation、新 root-selected session UUID/新 ordinary audit owner与connection；真实 new native lease **数值 ID 实际与旧 lease 相同**。对当前已持有的真实 native lease，旧 owner+旧connection+旧fence、当前owner/connection+旧fence、旧owner+当前connection+新fence、当前owner+旧connection+新fence四个实际 Service::execute Release handler 均拒绝，原新PF permit不变并verify；ordinary child 新 descriptor 仍完成本地UDP双向，当前授权 Release/Disconnect 完成、root原网络清理；旧非密钥 sidecar退役。root/child 各1 pass/0 fail，外部固定sequence清除两进程共用synthetic vault/key。合计4个实际测试通过，未执行旧H3/utun/故障场景冒充本验收。
- 范围：**同一 persistent generation 跨真实 Agent 进程重启、在新 owner/connection/root-selected fence 下，即使数值 lease ID复用，旧授权上下文不能释放当前实际 lease**。fixture 标准实际 native socket/PF 仅本地受控 UDP；并非生产 session/lease协议或完整真实身份权限、旧网络包重放攻击、整库恶意 rollback、真实 OS 登录 Keychain、真实 front profile revision、外部 Route64/WARP、正式App或发布。生产仍需要受信任当前用户 vault authority、所有 writer generation一致/旧writer隔离、generation+plan 冻结与权限实际交接的并发序列化（fixture前/后复核不是全生产TOCTOU保证）；ARM同namespace完整三故障仍待验。保持普通 production gate 关闭。


### 2026-12-27 深夜 — 实际加密 IPv6 front 持久 revision（独立非授权候选）
- [51971910387 Linux job160688557512](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51971910387/job/160688557512) standard hosted Ubuntu，提交 `9278ac054240db63c553597d73f810c3c4179b5f`，独立 exact front gate patch blob `15ce9148d7e9c78c1070ee2c19bcb79569bc5648` + 已审核 IPv6 preflight blob `adc97fcc678568b4587a4202bbbcf29599b0e5f0`，全部步骤 SUCCESS。精确 workflow 硬校验 ordinary Engine compile、actual targeted test parent 1 pass/0 fail、reopen/rename/credential-edit/clear-edit/reimport/delete 6 独立真实子进程各1 pass marker、所有负向与cleanup marker。raw log connector 两次 Transport closed，依据 job/step success + 精确硬门槛确认，未宣称原日志已读取。[ARM job160688557285](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51971910387/job/160688557285) 尚为queued零步骤，不能算Mac验收。
- 独立候选直接使用生产 `ChainProfileStore`+`DesktopProfileCipher` 实际 AES-GCM、文件锁、原子写；仅底层key holder替换为新建临时synthetic mode0600文件。从真实加密IPv6 WireGuard profile导出非密钥独立 `StoredRoute64FrontPin`（profile ID、protocol revision UUID、edit revision UUID、outer/inner）并在 catalogue lock 内 fresh认证读验实际角色/配置/编辑版本/IPv6源/AllowedIPs/选定数值outer+inner/无多余认证；非clone snapshot消费前 fresh读当前明确front选择/operation generation，不复用已过期secret。真实rename保持protocol revision但edit revision变更，旧pin及持有snapshot拒绝；不支持的附加credential edit拒绝、clear后不复活旧rev；新导入选中ID变化即使旧加密对象保留亦拒绝旧选择，删除当前对象不fallback；locked key、ciphertext tamper、wrong role/outer/inner/IPv6/topology/operation拒绝，临时key及加密对象清除。该API是非授权生产形态候选，未被正式Engine/Agent startup调用，当前选择文件仅测试元数据；不能保证其它进程修改发生在锁释放后的生产grant交接。无真实登录Keychain、外部路径、产品启用、安装或发布。旧generation lease fixture未重复。

- 后验核查：该 [ARM job160688557285](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51971910387/job/160688557285) 排队后最终 completed/cancelled，**0 steps**，未运行代码，不能视为Mac编译/测试失败或通过；Linux job 160688557512仍实际 success。不再盲重排；待有新标准ARM容量证据后安排必要的Mac同一 front 分支验证。生产入口仍关闭。


### 2026-12-27 00:35 CST — 非授权完整 identity generation + front revision 联合 scope 候选（测试未完成）
- 独立候选提交 `149cea4b2ee51d306a406fbc656b87356a557eac`，exact scope patch `59ee8a030de552a14b6cd54a15639886cfc26e07`；基于已审核真实 front revision 及独立 packed generation patch，显式 `route64-vault-candidate` feature。完整、唯一、非空 packed identity 原子替换才产生可候选 generation；partial/default/legacy/incomplete/duplicate 不可产生可用 generation，普通 secret 读写保留。联合候选绑定实际加密 front record pin / identity generation / account/provider / operation session/config/network generation，消费时 fresh reread；不是 Agent root 权限，也不调用生产 startup。不能把此候选视为真实 Keychain migration、所有 writer 兼容性或跨 store grant TOCTOU 保证。
- 首次标准 hosted Linux [51975036777/job160698359250](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51975036777/job/160698359250) FAILURE，单步 exit101，raw log transport closed。一次获准独立诊断复验仅改变 workflow/helper（无候选源码变化）提交 `a314921bbb5e1af40140db12ee22c56adce67e91`：[51976293302/job160702304766](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51976293302/job/160702304766) exact patch apply SUCCESS、普通 Engine compile SUCCESS、显式候选 feature Engine compile SUCCESS；实际 compound test step FAILURE、普通 WARP 回归 SKIPPED。raw log transport 仍 closed；公开 annotations 只显示生成 bindgen 源码片段与 bench feature help 等噪音，无可确认的实际失败原因。未确认 test body 执行或任何实际联合拒旧/取消 marker。按故障预算暂停，不再排 CI，不猜测性改源码。待原始错误日志或明确可复现根因后再验证。
- 生产 Route64 entry 和普通 Agent Route64Outer deny 保持不变；未接真实登录 Keychain/凭据、外部线路、用户机器、安装或发布。早前独立 Linux front/generation 及 Intel lease 验收证据保持，但不等于新的联合候选通过。


### 2026-12-27 14:30 CST — ARM64 联合 scope 的真实测试结果（非发布）
- 修正 Linux-only 测试入口及 tempfile 0700 后，Linux [52031994538/job160880433551](https://github.com/Bianbian986/usque-cloud-build/actions/runs/52031994538/job/160880433551) 全步骤 success，raw 尚未读取。Apple Silicon macOS-26 [52057122000/job160961405634](https://github.com/Bianbian986/usque-cloud-build/actions/runs/52057122000/job/160961405634) 提交 `8b4c3d0c7de9a6359e775ad35982369eceb88a30` 全步骤 success，raw 实际确认 host=aarch64-apple-darwin，普通 engine 与显式 candidate feature 编译成功。04:49:25 UTC 实际联合 test 1 passed/0 failed（非零测试），5个 marker 全齐：ordinary default/legacy 不造 generation、partial/incomplete/duplicate invalidation、旧 ABA/wrong provider/account/malformed metadata 拒绝、front edit/reimport/deletion/stale operation/cancellation 拒绝且无 I/O grant、独立 synthetic vault 清理。04:49:35–36 UTC 普通 vault regression `failed_packed_replacement_preserves_old_bytes_and_bulk_delete_stops_on_denial` 与 `background_reads_never_prompt_and_manual_unlock_warms_the_cache` 各1 pass/0 fail。此前52044751763的零测试入口失败已消除。
- 本次只证明固定 synthetic identity/front 加密存储与非授权 scope，第二组测试使用 fake Keychain，不是实际用户登录 Keychain。保持 release gate 关闭。

### 下一项验收：生产授权交接，独立于既有 synthetic scope
- 先把唯一 identity writer / front writer / user selection owner 的真实变更入口列成表（完整替换、partial、删除/清理/重置/迁移、编辑/重导入/更改选择），明确每类在哪个锁/事务内失效旧 generation 或 revision；拒绝旧版本 writer，不允许 legacy/default 自动提升为完整身份。失败的原子写必须保持旧已提交 bytes+generation 一致；读缓存只能作展示，授权检查必须 fresh。
- 普通用户的 trusted authority 与 root Agent 分离；root 不读取用户 Keychain、登录密钥或原始身份。冻结当前授权 scope（account/provider/generation/front revision/selected outer/inner/session and network generation）并绑定真实审计 owner、connection、root-selected nonce 和 lease。授权必经同一变更序列化边界；若在 Prepare/Configure/Open/Commit 或 native grant 的前后发生 edit/delete/reimport/cancel/restart，旧请求不能继续获得 I/O；仅靠两次 fresh check 不证明无 TOCTOU。
- 下一实现验收应加可控制的独立进程 barrier：各写入口在每个 grant boundary 前、更改期间、后分别触发；负向用 wrong owner/connection/front/ABA/expired session，明确 native descriptor/PF/route/journal 无残留或原样；正向仅合成独立凭据和本地授权测试 transport。普通 WARP/OpenVPN/Disconnect 原路回归必须继续通过；不重复已有 synthetic scope 或把 test-only fixture 当 production startup。
- 实际登录 Keychain、外部 Route64 IPv6 WG → authorized WARP endpoint → Cloudflare egress、已签名 App 安装/共存及 macOS12 兼容仍需各自真实环境。用户现用账号、VPN、Keychain、安装不因此被修改。真实外部线路要在隔离授权环境下验证实际速率/UDP/TCP/DNS/恢复与清理，不能用本地 loopback 代替。不发布半成品。


#### 实际固定上游 + exact scope 补丁源码审计（2026-12-27 14:28 CST，静态）
| 实际入口 | 已有序列化与失效边界 | 生产交接仍需验证 |
|---|---|---|
| `usque-engine/src/lib.rs::persist_identity` / `replace_identity_records_locked` | 单次完整 vault replace，先保存上一身份 backup UUID，持久 pending replacement，再写新身份，最后提交 config；recover/rollback 与之后的 remote/local deletion 分开 | 即使新 packed generation 有效，只要 config pending replacement/creation/deletion 或 provider/active account 尚未提交就不能 grant。测试在 staged→new vault→config commit 的每一边界，且 rollback 产生新 generation；backup UUID 不得成为当前选择。 |
| `initial_identity.rs::identity_execution_lease` | `ConfigStore::initial_identity_lease(true)` 跨进程文件 lease；首次注册已有 durable intent；identity replacement、profile deletion、clear-all 等调用此 lease | 现有 lease 可作为统一协调基础，但 front/settings writer 并非全部走它；不要为等待用户 Keychain 交互而持有 root 权限或长期锁；将统一顺序与取消/重启审计先固定。 |
| `lib.rs::delete_profile` / `reap_pending_identity_deletions_locked` / `clear_all_data` | settings_intent 先失效，config 删除当前 profile 后记录 pending，远端清理可能延迟；clear-all 已确认才断连、清库及删除前置加密 key | 当前 config 先失效，即使删除凭据因网络/Keychain 被延迟，旧授权仍必须拒绝；clear-all must revoke in-flight startup before removing either store. |
| `chain_exit.rs::chain_profile_command` → `chain_exit/mod.rs::profile_command` | process mutation_lock → config write/transaction → catalogue lock；import/rename/remove/update_credentials，另有 managed replace_proton；`store.rs::clear_library` 对 chain-profiles 使用同一 catalogue lock；rename 改 edit_revision、credential change 改 edit_revision、managed replace 改 protocol revision | 保留现有锁顺序，保护实际 config 选中 ID+revision，不依赖 caller 传入的 selected pin。跨进程写与用户切换/重导入在 grant 窗口应拒/等待，不得只依据之前导出的 pin。 |
| `lib.rs::set_active_profile` / `update_config` | settings_intent bump，mutation_lock / persisted ConfigStore transaction；cache 不等于授权 config | active provider/front 变更先使未提交 operation 作废；避免 Mac 平台假设 Linux/Windows cancellation path 等同；确认真实选择由 trusted user authority 捕获。 |
| `usque-platform/src/macos_keychain.rs::MacOsKeychainVault::operation` / `sealed.rs::fresh_packed_identity` | 进程缓存互斥跟随 blocking worker，即使 async 被取消仍不提前放锁；fresh path bypass cache 并在 sealed file lock 内解密，但生产 Default constructor 不启用 generation candidate | 不接受 default/legacy opt-out writer 静默保留 ready generation，先明确真实 writer 集合与迁移策略。普通不交互读取/受保护用户 Keychain 和旧版本共存必须保留。 |
| `route64_vault_candidate.rs::prepare_scope/consume_current` / `usque-agent/src/macos/server.rs::execute` | 先 fresh 身份、再 front snapshot、再次 fresh scope/consume，测试候选明确不调用 Agent；普通 Prepare/Resume 仍 RELEASE_APPROVED gate | 同一用户 authority 与真正 root audited connection/fence/lease 的完整一体化尚未存在。在 fresh reads 以后、首次 native grant 以前故意并发修改，作为下一独立验证入口。 |

此审计不执行网络、Keychain 或真实用户配置写入。建议下一补丁只实现非授权、可被所有必要 writer 调用的统一 operation invalidation/transaction boundary 与 barrier 测试；再设计独立 native grant handoff，避免直接移植 fixture 成生产 API。既有 `mutation_lock` 只保证单进程，不能单独解决跨进程; 已有 file execution lease 与 catalogue lock 不应按冲突顺序嵌套。未编译或修改运行代码。
