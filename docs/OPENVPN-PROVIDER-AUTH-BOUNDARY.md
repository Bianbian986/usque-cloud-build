# Standalone provider credentials: scope and acceptance

Pinned source: f0358c5638929e7ad76565fcbdf3a38270498bda. The Mac26 typed startup/recovery CI 51360901467 covers certificate-authenticated local peers, not service-provider account authentication.

## Current source boundary

- `StandaloneOpenVpnProfile::prepare` validates UDP and exact numeric peer. `OpenVpnProfile` holds zeroizing configuration, `requires_auth`, `requires_key_password`, and `client_certificate` metadata. Parsing is not provider login.
- `OpenVpnEndpointUdp::start_imported_session` checks the already protected connected socket peer and rejects either required credential flag before native construction. Preserve this default.
- Upstream `Session::start_with_options` already supports username/password/key password as separate parameters, with bounded zeroizing NUL-terminated native argument buffers and a client-cert-disable flag. Native interop test `password_only_and_split_outputs_preserve_mss_zero_and_reject_wrong_credentials` covers successful and refused synthetic credentials. It is separate from the standalone route.

## Next implementation contract

1. Account secrets belong in the isolated edition's existing credential vault, tied to the validated profile reference/hash and credential generation; never embed them in an imported .ovpn, command line, log, report, GitHub fixture, or generic IPC status.
2. Ordinary Engine obtains the exact selected profile's credential snapshot before Agent Prepare; no credential material enters the root Agent. Reject missing/invalid/locked vault, stale generation, wrong profile/hash or unexpected credential kind before protected socket mutation. Treat the username, password and optional key passphrase as separate zeroizing values; empty required values are errors. Do not permit config references to credential files.
3. Consume that snapshot once in the exact startup attempt; preserve endpoint/fence/operation-local receipt and compare the exact protected connected peer again before invoking the existing native credential API. Respect CLIENT_CERT metadata; no automatic downgrade or alternate endpoint on authentication failure. Keep standalone release gate unchanged until full acceptance.
4. Abort startup and unwind through the same typed retained owner and explicit retry cleanup if auth or push fails; no Connected state until authenticated native readiness, network configuration and actual socket data path are verified. On reconnect re-resolve a fresh authorized vault generation; no reuse of stale credentials.
5. Add controlled local password-only and certificate-plus-password tests, missing/wrong credentials, locked/replaced vault, wrong peer, cancel during auth, two successful application UDP receipts, native authentication refusal, complete DNS/PF/routes/TUN/socket restoration. Assert non-secret error codes, no credential strings in diagnostic output. External provider validation needs authorized private test access; no such account is used here.

The focused regression patch preserves the existing refusal and checks the actual protected socket adapter: an imported password-required profile must refuse before native session construction, send no datagram, retain the exact lease until owner drop, and allow rebinding after release. Independently run the upstream password-only native peer test. These are not end-to-end provider or App acceptance.
