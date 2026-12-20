# Independent OpenVPN UDP and clean disconnect
This is a development verification plan, not a statement of current support.

## Keep the two routes distinct
- Chained: application → WARP → OpenVPN server → destination.
- Independent: application → OpenVPN server → destination. WARP must not be started, and its account must not be required.
- Only the selected OpenVPN server's transport may use the pre-tunnel network in independent mode. Application traffic, including tunnel DNS, must wait for authenticated OpenVPN and verified route ownership. No implicit direct or WARP fallback.

## Use the existing OpenVPN engine
The pinned project's OpenVPN engine already exposes a transport event and packet interface in `crates/usque-openvpn/src/lib.rs`. The chain adapter is in `crates/usque-transport/src/chain_session.rs`. Keep the profile allowlist and server authentication. Reuse the session and its shutdown API; supply an explicit independent UDP transport rather than adding an external client or dropping certificate checks. Record the owner of any added endpoint escape route, and preserve foreign routes even when they match the destination. No downloaded provider profiles or credentials in fixtures.

## Gate 1: disposable authenticated UDP peer
1. With no WARP credentials or session, import a private fixture profile, connect, and transfer test packets through the expected OpenVPN egress.
2. Send a test request before authentication completes. It must neither reach the simulated destination directly nor fall back to WARP.
3. Stop while handshaking and while connected. Check worker exit and actual owned route and DNS restoration; repeat disconnect to prove it is safe.
4. While cleanup is deliberately incomplete, a requested mode change must not start the next connection; surface the failing resource and allow retry.
5. Repeat the same fixture in chain mode and assert the endpoint opens through the WARP transport, not through the physical interface.

## Gate 2: macOS packaged integration
Test the same package users install on macOS 15 and 26, including imported profile, endpoint reachability, verified routing, and the UI's explicit disconnect and safe switch. Test with an authorized real provider only after the fixture passes. Host updates and route cleanup tests must not change a user's live machine.

### Prove that packets crossed the intended macOS interface
On a disposable worker, reserve a synthetic destination and snapshot its route and both default routes before startup. Verify the agent reports ownership of the interface it created; do not infer ownership from an interface number or mere log text. Send a unique payload and require receipt on the controlled peer, not just on the sending interface. Confirm the endpoint socket remains outside the new interface, while the synthetic destination uses it. After a second Disconnect, re-read routes and DNS against the original snapshot and verify the app created no surviving interface or socket. Do not reuse the older standalone smoke test's external OpenVPN CLI as evidence for the embedded engine.

## macOS Agent integration boundary

At the pinned upstream revision, `crates/usque-engine/src/macos_socket.rs` maps transport socket purposes to existing Agent purposes; it has no standalone OpenVPN purpose. Do not reuse `Masque`, `Direct`, `Control`, or `EndpointProbe` to bring this feature up. Add a distinct UDP-only Agent request purpose scoped to the selected OpenVPN endpoint in the current session and physical network generation. An older helper that cannot recognize this purpose must reject the mode before dial or route takeover.

Before supplying that socket to the in-process OpenVPN worker, test Agent rejection of a different address, port, protocol, or stale session or network generation. The authorized socket must remain owned by the same connection and be closed on cancellation before releasing its route permit. Existing WARP and chain mode behavior must remain unchanged. Keep profile selection and authentication separate from authorizing endpoint traffic: the endpoint permit is not authorization to release application traffic before peer authentication and TUN verification.
