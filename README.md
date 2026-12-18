# USQUE native edition — development baseline only

Upstream is [USQUE App] (MIT) at f0358c5638929e7ad76565fcbdf3a38270498bda. Upstream notices and third-party notices must accompany distributed builds. This branch does not contain a new app package and does not deploy to any user device.

## Release gates

- **TUN must work on macOS**: prove actual traffic via TUN, regular disconnect, interrupted-process recovery, and DNS/routing restoration. The current runner initially checks the DNS regression and real utun creation/handoff/release only.
- **OpenVPN**: preserve file import and WARP → OpenVPN; OpenVPN-only is an independent implementation, not a renamed chain. Validate UDP handshake, authenticated data transfer, egress, no silent bypass, and cleanup. Use synthetic test credentials; never upload real profiles, certificates, tokens, or user logs to CI.
- **Smart split**: preserve default routing; verify client login and messages separately from web-only checks. Compare with observed previous Gemini behavior, not blanket Google-domain tunneling. Only authorized test networks and test accounts.
- **Full UI redesign**: adopt a new name/icon, redesign home/routes/profiles/settings/recovery. Keep version, app identity, background service, settings and credentials isolated; verify coexistence before distributing any build.
- **Additional providers**: only verified official free third-party access; don't collect account passwords or put them in source, server logs or Actions. Keep unverified provider options out of the release.

[USQUE App]: https://github.com/GeorgeXie2333/usque-app
