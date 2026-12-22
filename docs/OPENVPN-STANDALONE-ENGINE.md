# Standalone OpenVPN: Engine integration boundary

Pinned source: GeorgeXie2333/usque-app f0358c5638929e7ad76565fcbdf3a38270498bda. This is an integration specification, not a claim of working product support.

## Existing entry point and gap

- GUI Connect IPC reaches `ControlService::connect_with_startup_lock` in `crates/usque-engine/src/lib.rs`.
- The current path first waits for disconnect cleanup, rejects conflicting active profiles, handles pending identity replacement, loads the runtime profile, and enters Preparing. Preserve those ownership and cancellation checks.
- It then unconditionally calls `load_warp_identity(profile_id)` and constructs `MasqueTlsIdentity`, a WARP-specific pin refresher, and transport state. Standalone OpenVPN cannot pass through this path with no WARP identity. Do not make a dummy WARP identity, skip account checks in WARP, or reinterpret the existing WARP-chain exit setting.
- The macOS native branch calls `macos_agent_runtime::MacAgentRuntime::start` with a WARP identity and subsequently publishes `ActiveRuntime::Vpn`. An independent OpenVPN runtime must use the same session generation and exclusive cleanup lifecycle, but must not start MASQUE or a WARP endpoint authorization.
- Profile and vault schema, explicit selection, runtime creation, health publication, and repeatable teardown need to be connected before enabling the UI. No default conversion of existing WARP profiles or credentials.

## Proposed narrow integration sequence

1. Validate an explicit independent profile and resolve exactly its configured UDP peer before any Agent grant. Keep strict import errors distinct from protocol/authorization errors and keep secrets in the existing secure storage boundary. Until the new runtime is available, reject the mode without acquiring any resource.
2. At the native connect entry, branch on the independent mode before WARP identity loading, after common startup/cleanup gates. One cancellation token and generation own the whole attempt. Use the existing Agent prepare operation with exact profile UUID, session fence, and numeric UDP endpoint; never use the generic WARP socket purpose.
3. Own the Agent-acquired bound UDP descriptor and its lease together with the native OpenVPN session. A successful transport handshake, validated negotiated network configuration, and actual TUN packet transfer are separate readiness gates. Before publishing Connected, verify the session is current and both traffic directions work through the selected path.
4. On stop, failed start, or replacement: stop packet producers, stop/join the native worker, close the descriptor, acknowledge the specific lease release, issue Disconnect using the retained fence, then re-read clean Agent state and network evidence. Do not report success from an IPC acknowledgement alone. If cleanup is uncertain, preserve the recovery record and block the next start.
5. Exercise the same connect/disconnect control-service path for a controlled isolated endpoint through the real Agent and TUN; prove that a missing WARP identity does not prevent the standalone path, that ordinary WARP profiles still enforce their identity, and that cancel/failure cannot leave an old owner or report Connected. Validate the actual product with an explicitly authorized endpoint separately.

## Verification boundary

- Imported synthetic certificate-authenticated UDP packet roundtrip (controlled fixture) has passed in Mac15/26 and Ubuntu run 50902483202.
- Root Agent real PF grant/revoke and local UDP descriptor exchange previously passed as a separate fixture; this is not full independent App/TUN connectivity.
- Actual combined root dispatcher / ordinary Engine fixture reached compilation, but run 51083821816 failed at connecting the client to the scoped root socket with errno 13. The fixture-only correction a33d9ccd5a63a4acfb120c944fdf537bbd7a81b3 preserves exact audit identity and mode 0660; rerun 51109507491 job 157919243665 remains unverified at this checkpoint.
- No production profile path, live provider, GUI readiness, TUN transfer/recovery, or installer acceptance is established by these fixture tests.
