# configs/ — B 路线测试配置（随 B workflow 一起打包）

来源：`~/workspace/usque-rebuild/phase2-macos-day2/filled/` 的实测版配置
（2026-12-10 生成），复制时未改动内容。

- `sing-box-route-b.json`：B 路线 sing-box 配置。主 Endpoint 已填
  `162.159.197.2:443`（IPv4），回环排除 `162.159.197.2/32 → direct`；
  分流优先级：局域网 / EasyTier 10.144.144.0/24 → Endpoint 直连 →
  CN 直连 → 默认走 SOCKS5（usque）。
- `usque-route-b-config.json`：B 路线 usque 配置。`endpoint_v4` /
  `endpoint_h2_v4` 为 `162.159.197.2:443`，`endpoint_v6` /
  `endpoint_h2_v6` 为 `2606:4700:102::2:443`；**不含 `license` 字段**
  （Go `Config` 结构体无该字段，写了会被静默丢弃）。

## 仍为占位符、须在测试机上替换（不要把真实值发给任何人）

`usque-route-b-config.json` 中的 `<WARP_ACCESS_TOKEN>`、
`<USQUE_PRIVATE_KEY>`、`<WARP_DEVICE_ID>`、`<ENDPOINT_PUBLIC_KEY>`、
`<WARP_TUNNEL_IPV4>`、`<WARP_TUNNEL_IPV6>` 仍为占位符，由用户本人在
测试机上用测试账号的注册信息替换；替换前先封存原始配置并记录 SHA256。

## SNI

SNI `speed.cloudflare.com` 不是 Go usque `config.json` 的字段，而是启动
参数 `-s`。B 路线启动 usque 时加 `-s speed.cloudflare.com`。
