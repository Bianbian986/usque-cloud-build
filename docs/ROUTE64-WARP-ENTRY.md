# Route64 → Cloudflare WARP (macOS)

This is an optional WireGuard **upstream transport**, not an exit profile and not a WARP endpoint override. Keep the normal WARP and WARP→chain-exit modes unchanged. No automatic fallback from this mode to an ordinary physical WARP dial. No claim or policy about egress country; the final exit belongs to Cloudflare.

## Startup and ownership

1. Import Route64 using the existing WireGuard parser and secure storage. Validate that the peer is separate from the selected, already-authorized WARP IPv6 endpoint; the tunnel must have a usable IPv6 source and AllowedIPs covering that endpoint. Do not silently ignore arbitrary file directives.
2. Establish the outer WireGuard session over an explicitly authorized physical transport. Publish no app routes yet. Send the existing authenticated WARP handshake to the selected Cloudflare endpoint through the first session, not through physical WARP sockets. Do not widen destination grants, change WARP auth, or advertise WARP readiness based on WireGuard alone.
3. Keep the existing Zero Trust enrollment and policy. If the authorized WARP endpoint or network changes, restart through the same checks. Keep control-plane requirements explicit: a successful data-plane test is not evidence that organization enrollment or management-plane requests use the front transport.
4. Stop WARP before the parent transport, revoke owned handles, restore and read back any settings this session changed. Leave unrelated tunnels, Wi-Fi, DNS and routes alone. Keep a recoverable error if an owned change cannot be restored.

## Acceptance before enabling

- Disposable tests with synthetic configuration: outer endpoint reachable only physically; exact authorized WARP peer reachable only via the parent transport; reject wrong peer, missing IPv6 source, missing AllowedIPs, recursion and stale route/lease.
- Independently observe both legs in a controlled integration test, exchange traffic, tear down, and verify original routes/DNS restored. Verify outer loss, cancellation, clean switch in both directions, and repeated disconnect. No direct application traffic or physical WARP dial if the front transport fails.
- Separately test with approved real configuration and macOS. Check actual IPv4 and IPv6 destinations once WARP is up. Route64 DNS64/NAT64 is not a requirement for dialing a native IPv6 WARP peer and must not leak into direct DNS policy.
- The readiness gate remains closed until these checks pass; do not expose an unusable connection switch or promise a fixed exit location.
