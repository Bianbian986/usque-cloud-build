# Native combination plan — TEST ONLY

This is a staged integration audit, **not** the candidate package authorization.
The existing DMG integrity workflow must first pass independently.

The ordered manifest `native-combination-test-plan.json` records exact successful
GitHub job IDs, source commit IDs and Git blob hashes for 72 distinct patches:
49 baseline application patches, 40 OpenVPN shared Darwin pump stack patches,
36 controlled Route64 root/Engine stack patches, and 2 Route64 staged selector
patches (with overlap deduplicated).

Order matters. Applying OpenVPN before the Route64 root fixture mismatches
`crates/usque-agent/src/macos/server.rs` and
`crates/usque-engine/src/macos_agent/request_tests.rs` exact hunk anchors.
Use the controlled Route64 root stack, then its staged selector, then the
OpenVPN stack's remainder, then the baseline-only patches. Every listed patch
blob was compared with the corresponding successful CI checkout. A local
exact-context, nearest-offset reconstruction covered all 70 touched files
and found no unmatched hunks in this order. That simulation does **not** replace
a real `git apply --check`, compilation, or combined runtime acceptance.

The following newer changes remain explicitly excluded pending their own
exact evidence: registered and vault startup closures for Route64, and the
OpenVPN owned-endpoint receipt. Do not auto-add them when pulling the branch.

## Independent verification (no package build)

From this repository on a disposable development machine:

1. `python3 tools/check_native_combination_plan.py --validate-only`
   verifies order, 72 pinned patch blobs and four pinned namespace script blobs.
2. `python3 tools/check_native_combination_plan.py --upstream /path/to/local/pinned/upstream`
   clones the already-local clean pinned checkout into a temporary directory;
   checks/applies each patch in exact order, runs the guarded namespace scripts
   and checks Git whitespace. No fetch, compile, connection, install or release.

Only after the existing DMG baseline passes and the actual combined check
passes should a separate hosted compile/test workflow be considered. Keep
the production gate disabled, do not enable the macOS test TUN feature in
a package, and require real controlled combined mode-switch/cleanup testing
plus separately authorized provider and app/installation acceptance. No
user computer is required for this checker.
