# Independent OpenVPN product status and ownership boundary

Pinned source: GeorgeXie2333/usque-app f0358c5638929e7ad76565fcbdf3a38270498bda.

## Current product boundary

The controlled ordinary Engine + root Agent fixture already authenticated OpenVPN, configured scoped real kernel TUN, verified route/DNS/PF receipts, and received a real reversed UDP service reply in an ordinary application socket. ControlService selection entered that exact controlled lifecycle without WARP identity. No real provider, GUI, shipping configuration, or production feature switch was enabled.

The previous fixture synchronously disconnected itself before returning from ControlService startup. The shared-owner patch instead retains the real worker after readiness and uses the normal ControlService Disconnect/confirmed cleanup queue, with a failure-injection regression proving no owner is removed without a clean proof. This is still compile-time test-only, and it intentionally does **not** publish a connection as HTTP/2 or HTTP/3.

## Why publication is not yet honest or safe

- `crates/usque-core/src/state.rs` defines `Transport { Http3, Http2 }` and `ConnectionPhase { Disconnected, Preparing, ConnectingHttp3, ConnectingHttp2, Connected, Degraded, Reconnecting, Disconnecting, Error }`. There is no independent OpenVPN carrier or neutral connecting phase.
- `StateMachine::mark_connected_with_gate` assigns `snapshot.transport` and uses WARP-oriented `ConnectionPhase::connected_tunnel` to classify address-family availability. A negotiated IPv4-only OpenVPN profile must not be falsely classified as failed/degraded merely because WARP dual stack is absent.
- `crates/usque-engine/src/lib.rs::snapshot_to_proto` serializes only `"h3"` and `"h2"` transport strings and the current protobuf phases. The GUI status decoder and connection label must understand an explicit standalone UDP path before enabling it. The GUI must not confuse an OpenVPN profile with a WARP endpoint or a chain option.
- `crates/usque-engine/src/active_runtime.rs` currently owns WARP `Vpn`, `MacVpn`, proxy, and an injected harness. Its health/path contract requires a `RuntimePath` with a concrete core transport. An unmodified variant would lie about the protocol, traffic readiness, or recovery.
- The actual native worker is thread-confined. A real standalone owner must retain its shutdown operation and exact Agent fence/readback evidence across cancellation, failed cleanup, and reconnect. The shared queue can hold that owner; a worker that died before proof must remain recovery-pending rather than return clean.

## Next ordered product changes

1. Add a dedicated independent OpenVPN UDP carrier and startup phase with explicit expected IPv4/IPv6 capability from negotiated config. Preserve existing WARP transitions, config, and serialization; do not use WARP identity or dummy profile/account. Add exhaustive serialization/round-trip tests, including older UI/client behavior and explicit disabled/unsupported version responses.
2. Add dedicated IPC/profile-mode selection, secure zeroizing import and vault references; use the exact validated numeric endpoint and separate Agent socket purpose. Make GUI controls unavailable unless all production feature prerequisites pass. No default conversion of WARP/chain profiles.
3. Add an actual `ActiveRuntime::StandaloneOpenVpn` with health and truthful path, retained native owner, accurate traffic counters, and rejection of unsupported settings/routing changes. Publish Connected only after authenticated data-plane and negotiated TUN/route/DNS/PF readback readiness. Never publish a dummy protocol or pretend unsupported features are active.
4. Stop via shared retained owner; require worker/descriptor release plus exact Agent Disconnect acknowledgement and clean status/network readback. Distinguish cancelled startup, connected Stop, recovery-pending, stale identity, and retry. A newer logical connection cannot retire the previous owner's evidence. Exercise UI/Engine IPC Connect→status/readiness→Disconnect→clean→reconnect, then failure and cancellation cases on disposable runners.
5. Separate external-provider acceptance, signed installation, macOS12 and macOS26 UI, and user-authorized real-network tests from controlled fixture proof. Keep shipping gate closed until all necessary acceptance is established.

No credentials, user machine, live provider, or production gate changes are included here.
