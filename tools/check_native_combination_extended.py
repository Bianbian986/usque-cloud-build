#!/usr/bin/env python3
"""Extended TEST-ONLY combination of pending and independently checked patch stacks.

The base 72-patch plan remains unchanged. Apply 19 exact additional patch
blobs in dependency order plus a separately pinned quiet-vault correction;
no native or external-service acceptance implied.
The default and ordinary compile modes never run a helper or install a package.
Each explicit hosted architecture-specific root fixture mode requires independent host and
namespace checks, with the reviewed local deadline recovery supervisor.
"""
from pathlib import Path
import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile

from check_native_combination_plan import (
    ROOT, MANIFEST, PINNED, git, validate, checked_file,
)

ROUTE_PATCH = "macos-route64-root-engine.patch"
REMOVE_BEFORE = "macos-openvpn-real-utun-closure.patch"
RESTORE_AFTER = "macos-openvpn-shared-darwin-pump.patch"
SOURCE = "crates/usque-engine/src/macos_agent/request_tests.rs"
OPENVPN_PENDING = (
    ("macos-openvpn-owned-endpoint-receipt.patch", "a6829b2616eb7c644f1651f9105a86a0d477103b"),
    ("macos-openvpn-owned-startup-cleanup.patch", "5a82fb24787bac05b3176c289a473f1e31ae5eea"),
    ("macos-openvpn-retained-attempt-typed-cleanup.patch", "1bba27a5aa9ff0f826bf1861143b3a111e678a84"),
    ("macos-openvpn-provider-auth-failclosed.patch", "d62edcab5bbe388e46fb24672e5d1d5ac1a26db3"),
    ("macos-openvpn-synthetic-password-owner.patch", "2288333f982383b491efd47a24c128cd34fdb02f"),
    ("standalone-openvpn-vault-snapshot.patch", "f7d8b8bae12cf437fd725c4d9f84ed47882c703e"),
    ("standalone-openvpn-vault-revalidate.patch", "2a732daa61d09cc557078499c3a64b69335025c8"),
    ("standalone-openvpn-vault-native-entry.patch", "ea3408684c265179f94ae5bdb463be97b05eb550"),
    ("standalone-openvpn-vault-control-selection.patch", "b5f439e83b242fbb3964fa2327c5284fd38ba99e"),
    ("standalone-openvpn-vault-fence-stress.patch", "ccef536ec6c20cb1fc9b403b8f70b4ff1e58e194"),
    ("standalone-openvpn-vault-unix-fixture.patch", "3cd56a0c331fd70c97963da0fa9ee1da1da54ee9"),
    ("standalone-openvpn-vault-owner-publication.patch", "0ec811d3a91476bbdefea32e9c26f8941c6b3411"),
)
ROUTE64_PENDING = (
    ("macos-route64-registered-startup-closure.patch", "735d61cfaf2038c43bf7d41f97f2d3d98bc601ed"),
    ("macos-route64-vault-startup-closure.patch", "e119eefa10d25ff042c32d4e28171ab48d244d2f"),
    ("macos-route64-owned-data-plane-fixture.patch", "08f0838d0ad0495e1764c7db47a89eb9a802b36f"),
    ("macos-route64-reverse-udp-fixture-vectors.patch", "bd781dc91c33869d30660cfa72446700c7646b30"),
    ("macos-route64-reverse-peer-mode.patch", "7dbb277dee846303acea323dcb147f91e44f9fa7"),
    ("route64-immutable-profile-fence.patch", "a61564904d5264324496ba7c12da700431c6af9e"),
    ("macos-route64-owned-mux-fence-regression.patch", "9548e0176b61445d2f206a1631267901d751b2d1"),
)
# Preserve all 91 previously reviewed exact blobs. The real hosted Route64
# negative test exposed an inherited interactive task-local default; apply a
# separate, exact test-only security correction after the full Route64 stack.
ROUTE64_QUIET_CORRECTION = (
    "macos-route64-quiet-vault-read.patch", "5918d4a29db6ef7fd7a65027ec9bc2a44759b05e",
)
ROUTE64_BOUNDARY = ("macos-route64-kernel-boundary-regression.patch", "b95923d95fd3563f0ee067904bafd20ee06f495f")
ROUTE64_KERNEL = ("macos-route64-kernel-positive-fixture.patch", "1799c465b5954620c7f317ca726c21694ee562c5")
ROUTE64_TYPED = ("route64-typed-plan-scope.patch", "de76d1597150ace54dfc9439b0927dc9104e6ed0")
ROUTE64_IPC = ("macos-route64-typed-ipc-prepare-fixture.patch", "a1f761f8c283aa98a6a8a0c02e5ac49373ca2b14")
ROUTE64_FAULTS = ("macos-route64-ipc-fault-lifecycle-fixture.patch", "741a9c0970000e14efa40af77f3423e2e64005ae")
ROUTE64_DISCONNECT = ("macos-route64-ipc-intel-disconnect-target.patch", "765233d84dc46ec5c33b51747f79ba578a7aa599")
ROUTE64_DURABLE = ("macos-route64-durable-scope-recovery-fixture.patch", "8ecc188efef7f62c4afdfc30a3f65de5667d4754")
MARKER = (
    '+\n+#[cfg(all(feature = "macos-test-tun", feature = "wireguard"))]\n'
    '+#[tokio::test]\n'
    '+#[ignore = "spawned solely by root-owned hosted Route64 Agent fixture"]\n'
)


def exact_suffix(patches):
    patch = next(p for p in patches if p.name == ROUTE_PATCH)
    raw = patch.read_text(encoding="utf-8")
    if raw.count(MARKER) != 1:
        raise ValueError("unexpected Route64 suffix marker")
    start = raw.index(MARKER)
    end = raw.find("\ndiff --git ", start)
    lines = raw[start:end if end >= 0 else len(raw)].splitlines()
    if not lines or any(not line.startswith("+") for line in lines):
        raise ValueError("Route64 suffix is not an exact pure insertion")
    return ("\n".join(line[1:] for line in lines) + "\n").encode()


def run(upstream, compile_candidate=False, compile_linux_portable=False, compile_mac_intel=False, verify_mac_arm=False, verify_mac_intel_utun=False, verify_mac_intel_route64=False, verify_mac_intel_bundle=False, verify_mac_arm_bundle=False, verify_mac_arm_utun=False, verify_mac_arm_route64=False, verify_mac_arm_route64_boundary=False, verify_mac_arm_route64_kernel=False, verify_route64_typed_scope=False, verify_mac_arm_route64_ipc=False, verify_mac_arm_route64_faults=False, verify_mac_intel_route64_disconnect=False, verify_mac_intel_route64_durable=False, verify_mac_intel_route64_content=False, verify_mac_intel_route64_generation=False):
    if sum((compile_candidate, compile_linux_portable, compile_mac_intel, verify_mac_arm, verify_mac_intel_utun, verify_mac_intel_route64, verify_mac_intel_bundle, verify_mac_arm_bundle, verify_mac_arm_utun, verify_mac_arm_route64, verify_mac_arm_route64_boundary, verify_mac_arm_route64_kernel, verify_route64_typed_scope, verify_mac_arm_route64_ipc, verify_mac_arm_route64_faults, verify_mac_intel_route64_disconnect, verify_mac_intel_route64_durable, verify_mac_intel_route64_content, verify_mac_intel_route64_generation)) > 1:
        raise ValueError("choose exactly one compile platform")
    if verify_mac_intel_bundle or verify_mac_arm_bundle:
        from run_native_combined_intel_bundle import require_host
        require_host("arm64" if verify_mac_arm_bundle else "x86_64")
    if verify_mac_intel_utun or verify_mac_intel_route64 or verify_mac_arm_utun or verify_mac_arm_route64 or verify_mac_arm_route64_boundary or verify_mac_arm_route64_kernel or verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation:
        from run_native_combined_openvpn_utun import require_host
        require_host('arm64' if (verify_mac_arm_utun or verify_mac_arm_route64 or verify_mac_arm_route64_boundary or verify_mac_arm_route64_kernel or verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults) else 'x86_64')
    if verify_route64_typed_scope and (os.getenv("GITHUB_ACTIONS") != "true" or
            os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or os.getuid() == 0 or
            os.getenv("USQUE_TEST_LIVE_WARP") is not None or
            not (platform.system() == "Linux" or (platform.system() == "Darwin" and platform.machine() == "arm64"))):
        raise ValueError("typed scope check requires ordinary standard hosted Linux or native ARM64 Mac")
    if compile_linux_portable and (os.getenv("GITHUB_ACTIONS") != "true" or
                                    os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or
                                    platform.system() != "Linux" or os.getuid() == 0):
        raise ValueError("portable compile is restricted to ordinary user on hosted Linux")
    if compile_candidate and (os.getenv("GITHUB_ACTIONS") != "true" or
                              os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or
                              platform.system() != "Darwin" or platform.machine() != "arm64" or
                              os.getuid() == 0):
        raise ValueError("compile is restricted to ordinary user on hosted Apple Silicon Mac")
    if compile_mac_intel and (os.getenv("GITHUB_ACTIONS") != "true" or
                             os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or
                             platform.system() != "Darwin" or platform.machine() != "x86_64" or
                             os.getuid() == 0):
        raise ValueError("Intel compile check is restricted to an ordinary user on hosted x86_64 Mac")
    if verify_mac_arm and (os.getenv("GITHUB_ACTIONS") != "true" or
                           os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or
                           platform.system() != "Darwin" or platform.machine() != "arm64" or
                           os.getuid() == 0):
        raise ValueError("ARM verification is restricted to ordinary user on hosted Apple Silicon Mac")
    patches, prepare = validate(ROOT, json.loads(MANIFEST.read_text()))
    extra_openvpn = [checked_file(ROOT, "patches/" + name, sha) for name, sha in OPENVPN_PENDING]
    extra_route64 = [checked_file(ROOT, "patches/" + name, sha) for name, sha in ROUTE64_PENDING]
    quiet_name, quiet_sha = ROUTE64_QUIET_CORRECTION
    quiet_route64 = checked_file(ROOT, "patches/" + quiet_name, quiet_sha)
    all_names = [p.name for p in patches + extra_openvpn + extra_route64 + [quiet_route64]]
    if len(all_names) != len(set(all_names)):
        raise ValueError("unexpected duplicate base/extension patch")
    source = upstream.resolve(strict=True)
    if git("rev-parse", "HEAD", cwd=source, capture=True) != PINNED or git("status", "--porcelain", cwd=source, capture=True):
        raise ValueError("upstream must be clean and pinned")
    suffix = exact_suffix(patches)
    projected = restored = False
    with tempfile.TemporaryDirectory(prefix="native-combination-reconciled-") as tmp:
        clone = Path(tmp) / "upstream"
        git("clone", "--local", "--no-hardlinks", "--no-checkout", "--", source, clone)
        git("checkout", "--detach", PINNED, cwd=clone)
        target = clone / SOURCE
        for patch in patches:
            if patch.name == REMOVE_BEFORE:
                data = target.read_bytes()
                if projected or not data.endswith(suffix) or data.count(suffix) != 1:
                    raise ValueError("exact Route64 suffix not present once at EOF")
                target.write_bytes(data[:-len(suffix)])
                projected = True
                print("PROJECT exact Route64 suffix before OpenVPN EOF append stack", flush=True)
            print(f"CHECK+APPLY {patch.name}", flush=True)
            git("apply", "--check", patch, cwd=clone)
            git("apply", patch, cwd=clone)
            if patch.name == RESTORE_AFTER:
                # macos-route64-root-engine added Route64 to the test-only
                # observer predicate; the OpenVPN receipt patch expects the
                # original predicate. Project exactly that line, apply the
                # unmodified OpenVPN stack, then restore both guards.
                socket_source = clone / "crates/usque-engine/src/macos_socket.rs"
                route_predicate = b"let completion = if matches!(purpose, p::MacosSocketPurpose::OpenVpnEndpoint | p::MacosSocketPurpose::Route64Outer) {"
                original_predicate = b"let completion = if purpose == p::MacosSocketPurpose::OpenVpnEndpoint {"
                owned_predicate = b"let completion = if purpose == p::MacosSocketPurpose::OpenVpnEndpoint && completion.is_none() {"
                combined_predicate = b"let completion = if matches!(purpose, p::MacosSocketPurpose::OpenVpnEndpoint | p::MacosSocketPurpose::Route64Outer) && completion.is_none() {"
                socket_data = socket_source.read_bytes()
                if socket_data.count(route_predicate) != 1:
                    raise ValueError("exact shared test observer predicate changed")
                socket_source.write_bytes(socket_data.replace(route_predicate, original_predicate, 1))
                print("PROJECT test-only Route64 observer predicate before exact receipt extension", flush=True)
                for extra in extra_openvpn:
                    print(f"EXTENSION CHECK+APPLY OPENVPN {extra.name}", flush=True)
                    git("apply", "--check", extra, cwd=clone)
                    git("apply", extra, cwd=clone)
                socket_data = socket_source.read_bytes()
                if socket_data.count(owned_predicate) != 1 or route_predicate in socket_data:
                    raise ValueError("unexpected owned receipt predicate after OpenVPN extension")
                socket_source.write_bytes(socket_data.replace(owned_predicate, combined_predicate, 1))
                print("RECONCILE Route64 test observer + operation-local receipt non-overwrite guard", flush=True)
                data = target.read_bytes()
                if not projected or restored or suffix in data or not data.endswith(b"\n"):
                    raise ValueError("unexpected projection state at restore")
                target.write_bytes(data + suffix)
                if not target.read_bytes().endswith(suffix):
                    raise ValueError("Route64 suffix restoration failed")
                restored = True
                print("RESTORE identical Route64 suffix after OpenVPN extension stack", flush=True)
                if target.read_bytes().count(suffix) != 1:
                    raise ValueError("duplicate restored Route64 suffix")
                for extra in extra_route64:
                    print(f"EXTENSION CHECK+APPLY ROUTE64 {extra.name}", flush=True)
                    git("apply", "--check", extra, cwd=clone)
                    git("apply", extra, cwd=clone)
                print(f"SECURITY CORRECTION CHECK+APPLY ROUTE64 {quiet_route64.name}", flush=True)
                git("apply", "--check", quiet_route64, cwd=clone)
                git("apply", quiet_route64, cwd=clone)
        if not restored:
            raise ValueError("missing or modified Route64 suffix")
        # The Intel macOS feature-gated compile exposed E0277 in the
        # Route64 test fixture: the pinned constructor returns Arc<Self>,
        # so the original fixture's extra Arc::new creates Arc<Arc<Self>>.
        # Keep all exact patch blobs intact and normalize only this test
        # fixture constructor, with an exact single-occurrence guard.
        nested_protector = (
            b"    let protector = std::sync::Arc::new(crate::macos_socket::MacSocketProtector::new(\n"
            b"        client.clone(), fence.clone(), &network, vec![], None,\n"
            b"    ).unwrap());\n"
        )
        single_protector = (
            b"    let protector = crate::macos_socket::MacSocketProtector::new(\n"
            b"        client.clone(), fence.clone(), &network, vec![], None,\n"
            b"    ).unwrap();\n"
        )
        fixture_bytes = target.read_bytes()
        if fixture_bytes.count(nested_protector) != 1:
            raise ValueError("exact Route64 test fixture nested Arc changed")
        target.write_bytes(fixture_bytes.replace(nested_protector, single_protector, 1))
        print("RECONCILE Route64 test fixture constructor already returns Arc<Self>", flush=True)
        if verify_mac_arm_route64_boundary:
            name, sha = ROUTE64_BOUNDARY
            boundary = checked_file(ROOT, "patches/" + name, sha)
            print(f"BOUNDARY CHECK+APPLY {name}", flush=True)
            git("apply", "--check", boundary, cwd=clone)
            git("apply", boundary, cwd=clone)
        if verify_mac_arm_route64_kernel or verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation:
            name, sha = ROUTE64_KERNEL
            kernel = checked_file(ROOT, "patches/" + name, sha)
            print(f"KERNEL CHECK+APPLY {name}", flush=True)
            git("apply", "--check", kernel, cwd=clone)
            git("apply", kernel, cwd=clone)
        if verify_route64_typed_scope or verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation:
            name, sha = ROUTE64_TYPED
            typed = checked_file(ROOT, "patches/" + name, sha)
            print(f"TYPED CHECK+APPLY {name}", flush=True)
            git("apply", "--check", typed, cwd=clone)
            git("apply", typed, cwd=clone)
        if verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation:
            name, sha = ROUTE64_IPC
            ipc = checked_file(ROOT, "patches/" + name, sha)
            print(f"IPC CHECK+APPLY {name}", flush=True)
            git("apply", "--check", ipc, cwd=clone)
            git("apply", ipc, cwd=clone)
        if verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable:
            name, sha = ROUTE64_FAULTS
            faults = checked_file(ROOT, "patches/" + name, sha)
            print(f"FAULT CHECK+APPLY {name}", flush=True)
            git("apply", "--check", faults, cwd=clone)
            git("apply", faults, cwd=clone)
        if verify_mac_intel_route64_content or verify_mac_intel_route64_generation:
            script = checked_file(ROOT, "tools/apply_route64_persistent_content_ipc_fixture.py", "06afd467a86c4396bd5b04694f93642053836c9c")
            subprocess.run([sys.executable, str(script), str(clone)], check=True)
        if verify_mac_intel_route64_generation:
            generation = checked_file(ROOT, "patches/macos-route64-identity-generation-candidate.patch", "1560a73d894f2e78663759dff49b0499559d3815")
            print("GENERATION CHECK+APPLY " + generation.name, flush=True)
            git("apply", "--check", generation, cwd=clone)
            git("apply", generation, cwd=clone)
            transform = checked_file(ROOT, "tools/apply_route64_generation_lease_fixture.py", "4114cfd7ae72c80d384c02f2c6562fca1bde3acf")
            checked_file(ROOT, "tools/run_route64_generation_lease_sequence.py", "19da89afbc42f1009cf66b7115cf093dafcbb21f")
            subprocess.run([sys.executable, str(transform), str(clone)], check=True)
        if verify_mac_intel_route64_disconnect:
            name, sha = ROUTE64_DISCONNECT
            target = checked_file(ROOT, "patches/" + name, sha)
            print(f"DISCONNECT CHECK+APPLY {name}", flush=True)
            git("apply", "--check", target, cwd=clone)
            git("apply", target, cwd=clone)
        if verify_mac_intel_route64_durable:
            name, sha = ROUTE64_DURABLE
            durable = checked_file(ROOT, "patches/" + name, sha)
            print(f"DURABLE CHECK+APPLY {name}", flush=True)
            git("apply", "--check", durable, cwd=clone)
            git("apply", durable, cwd=clone)
        for script in prepare:
            subprocess.run([sys.executable, str(script), str(clone)], check=True)
        git("add", "-N", ".", cwd=clone)
        git("diff", "--check", cwd=clone)
        print(f"Extended candidate: {len(patches)} base + {len(extra_openvpn)+len(extra_route64)} exact extension blobs + 1 quiet-vault correction applied. No production gate change.", flush=True)
        if verify_mac_intel_bundle or verify_mac_arm_bundle:
            from run_native_combined_intel_bundle import run as run_bundle
            run_bundle(clone, "arm64" if verify_mac_arm_bundle else "x86_64")
        elif verify_mac_intel_utun or verify_mac_intel_route64 or verify_mac_arm_utun or verify_mac_arm_route64 or verify_mac_arm_route64_boundary or verify_mac_arm_route64_kernel or verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation:
            from run_native_combined_openvpn_utun import run as run_hosted_fixture
            if verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation:
                subprocess.run(["cargo", "+1.97.1", "check", "--locked",
                                "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
                print("Ordinary Engine and Agent compile with new Route64 Prepare still release-gated.", flush=True)
            run_hosted_fixture(clone, route64=(verify_mac_intel_route64 or verify_mac_arm_route64 or verify_mac_arm_route64_boundary or verify_mac_arm_route64_kernel or verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation), architecture='arm64' if (verify_mac_arm_utun or verify_mac_arm_route64 or verify_mac_arm_route64_boundary or verify_mac_arm_route64_kernel or verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults) else 'x86_64', route64_boundary=verify_mac_arm_route64_boundary, route64_kernel=(verify_mac_arm_route64_kernel or verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation), route64_ipc=(verify_mac_arm_route64_ipc or verify_mac_arm_route64_faults or verify_mac_intel_route64_disconnect or verify_mac_intel_route64_durable or verify_mac_intel_route64_content or verify_mac_intel_route64_generation), route64_faults=verify_mac_arm_route64_faults, route64_disconnect_only=verify_mac_intel_route64_disconnect, route64_durable=verify_mac_intel_route64_durable, route64_content=(verify_mac_intel_route64_content or verify_mac_intel_route64_generation), route64_generation_restart=verify_mac_intel_route64_generation)
        elif verify_route64_typed_scope:
            subprocess.run(["cargo", "+1.97.1", "check", "--locked",
                            "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
            tests = [
                ("usque-core", "route64_plan_scope::tests::route64_typed_scope_rejects_profile_network_and_recursion", []),
                ("usque-core", "route64_plan_scope::tests::route64_typed_scope_rejects_physical_escape_and_mixed_context", []),
                ("usque-core", "route64_plan_scope::tests::route64_typed_scope_orders_handoff_and_retirement", []),
            ]
            if platform.system() == "Darwin":
                tests.extend([
                    ("usque-engine", "route64_startup_selection::tests::route64_release_gate_and_cancel_leave_startup_state_unchanged",
                     ["--features", "macos-test-tun,wireguard"]),
                    ("usque-agent", "macos::backend::tests::route64_typed_scope_does_not_open_ordinary_agent_outer_authorization", []),
                ])
            for package, name, features in tests:
                print(f"RUN TYPED ROUTE64 {platform.system()} {package}::{name}", flush=True)
                result = subprocess.run(["cargo", "+1.97.1", "test", "--locked", "-p", package,
                    *features, "--lib", name, "--", "--exact", "--test-threads=1", "--nocapture"],
                    cwd=clone, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
                print(result.stdout, end="", flush=True)
                if result.returncode or result.stdout.count("test result: ok. 1 passed; 0 failed;") != 1:
                    raise RuntimeError(f"typed scope exact one-pass requirement missing: {name}")
            print(f"Typed Route64 non-authorizing {platform.system()} scope and {len(tests)} exact regressions passed; no production handoff, socket, external provider, kernel or release.", flush=True)
        elif compile_candidate:
            # Same restricted ordinary check as the original combination plan.
            subprocess.run(["cargo", "+1.97.1", "check", "--locked",
                            "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
            print("Combined ordinary Rust check passed; no runtime, installation, package or release acceptance.", flush=True)
        elif compile_mac_intel or verify_mac_arm:
            architecture = "ARM64" if verify_mac_arm else "Intel"
            # Different GitHub-hosted capacity pool: compile the actual macOS
            # branches and fixtures, then allowlisted ordinary-user IPC tests.
            # Never use sudo, install, or promote this to Apple Silicon acceptance.
            subprocess.run(["cargo", "+1.97.1", "check", "--locked",
                            "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
            print(f"{architecture} macOS ordinary Engine and Agent typecheck passed.", flush=True)
            subprocess.run(["cargo", "+1.97.1", "check", "--locked", "--tests",
                            "-p", "usque-engine", "--features", "macos-test-tun,wireguard"], cwd=clone, check=True)
            subprocess.run(["cargo", "+1.97.1", "check", "--locked", "--tests",
                            "-p", "usque-agent", "--features", "macos-test-tun"], cwd=clone, check=True)
            print(f"{architecture} macOS feature-gated test targets typechecked; no root Agent/TUN runtime acceptance.", flush=True)
            # Only disposable current-user Unix sockets and a transient
            # accept error simulation. These are normal non-ignored upstream
            # tests; no helper, external provider, TUN, or sudo is used.
            ipc_tests = (
                "event_socket_failure_rolls_back_only_the_new_control_socket",
                "transient_accept_failures_skip_one_client_without_ending_the_service",
                "owned_socket_round_trips_events_and_rejects_a_second_engine",
                "stale_recovery_never_replaces_a_regular_file_or_live_listener",
            )
            for name in ipc_tests:
                qualified = "macos_ipc::tests::" + name
                print(f"RUN {architecture} MACOS CURRENT-USER IPC {qualified}", flush=True)
                result = subprocess.run(
                    ["cargo", "+1.97.1", "test", "--locked", "-p", "usque-engine",
                     "--lib", qualified, "--", "--exact", "--test-threads=1", "--nocapture"],
                    cwd=clone, text=True, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, timeout=900,
                )
                print(result.stdout, end="", flush=True)
                if (result.returncode != 0 or
                        result.stdout.count("test result: ok. 1 passed; 0 failed;") != 1):
                    raise RuntimeError(f"{architecture} current-user IPC regression did not prove exactly one pass: {qualified}")
            # Exercise the actual combined macOS owner state machine without
            # a privileged helper: cancellation of a cleanup waiter must
            # retain the worker; a failed worker must never report clean.
            owner_tests = (
                "standalone_health_never_revives_after_terminal_worker_exit",
                "standalone_owner_retains_worker_when_cleanup_waiter_cancelled",
                "standalone_owner_panicked_worker_cannot_claim_clean",
            )
            for name in owner_tests:
                qualified = "standalone_openvpn_owner::tests::" + name
                print(f"RUN {architecture} MACOS OWNER LIFECYCLE {qualified}", flush=True)
                result = subprocess.run(
                    ["cargo", "+1.97.1", "test", "--locked", "-p", "usque-engine",
                     "--lib", qualified, "--", "--exact", "--test-threads=1", "--nocapture"],
                    cwd=clone, text=True, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, timeout=900,
                )
                print(result.stdout, end="", flush=True)
                if (result.returncode != 0 or
                        result.stdout.count("test result: ok. 1 passed; 0 failed;") != 1):
                    raise RuntimeError(f"{architecture} owner lifecycle regression did not prove exactly one pass: {qualified}")
            # Run the exact Route64 reverse-vector test from its real feature-
            # gated module, rather than only typechecking or extracting it.
            # It is a pure in-memory test: no peer actor, network, or helper.
            qualified = "route64_fixture::reverse_udp_fixture_tests::route64_reverse_peer_exact_reply_and_rejection"
            print(f"RUN {architecture} MACOS ROUTE64 EXACT REVERSE VECTOR {qualified}", flush=True)
            result = subprocess.run(
                ["cargo", "+1.97.1", "test", "--locked", "-p", "usque-transport",
                 "--features", "route64-fixture,usque-openvpn/interop-test", "--lib", qualified,
                 "--", "--exact", "--test-threads=1", "--nocapture"],
                cwd=clone, text=True, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, timeout=900,
            )
            print(result.stdout, end="", flush=True)
            if (result.returncode != 0 or
                    result.stdout.count("test result: ok. 1 passed; 0 failed;") != 1):
                raise RuntimeError(f"{architecture} Route64 reverse fixture did not prove exactly one pass: {qualified}")
            # Exercise the embedded OpenVPN data and authentication layer on
            # the exact macOS combination as well as the portable Linux target.
            # These are non-ignored synthetic fixtures bound only to loopback.
            for name in (
                "authenticated_openvpn_udp_uses_loopback_sockets_without_warp",
                "authenticated_openvpn_udp_uses_loopback_sockets_without_warp_ipv6",
                "password_only_and_split_outputs_preserve_mss_zero_and_reject_wrong_credentials",
            ):
                qualified = "interop_tests::" + name
                print(f"RUN {architecture} MACOS COMBINED NATIVE OPENVPN {qualified}", flush=True)
                result = subprocess.run(
                    ["cargo", "+1.97.1", "test", "--locked", "-p", "usque-openvpn",
                     "--features", "interop-test", "--lib", qualified, "--",
                     "--exact", "--test-threads=1", "--nocapture"],
                    cwd=clone, text=True, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, timeout=900,
                )
                print(result.stdout, end="", flush=True)
                if (result.returncode != 0 or
                        result.stdout.count("test result: ok. 1 passed; 0 failed;") != 1):
                    raise RuntimeError(f"{architecture} native OpenVPN regression did not prove exactly one pass: {qualified}")
            print(f"{architecture} macOS: four current-user IPC, three synthetic owner lifecycle, one Route64 reverse vector and three native OpenVPN loopback/auth regressions passed; no root Agent, TUN or provider acceptance.", flush=True)
        elif compile_linux_portable:
            subprocess.run(["cargo", "+1.97.1", "check", "--locked",
                            "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
            print("Combined portable Linux ordinary Rust check passed; Mac-only code and runtime NOT verified.", flush=True)
            # Compile all portable test targets on the exact combined tree, without running them.
            # This catches cross-stack test-only symbols and signatures while remaining unprivileged.
            subprocess.run(["cargo", "+1.97.1", "check", "--locked", "--tests",
                            "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
            print("Combined portable Linux test-target typecheck passed; running explicit safe synthetic allowlist.", flush=True)
            # Run a strict allowlist of existing synthetic, non-privileged regression
            # tests against the *same* temporary 91-patch tree plus one correction. Never run the
            # whole suite or ignored hosted root/TUN/provider tests.
            portable_tests = (
                ("usque-core", "standalone_password_snapshot_binds_encrypted_record_and_operation", ()),
                ("usque-core", "route64_registered_profile_snapshot_rejects_mutated_effective_configuration", ()),
                ("usque-core", "route64_bound_profile_rejects_mixed_generations_before_handoff", ()),
                ("usque-engine", "standalone_vault_registration_owns_current_operation_and_exact_profile",
                 ("immutable encrypted standalone IPC registration and worker-owned operation fence verified",
                  "encrypted IPC malformed identities, concurrent operation fencing and exhaustion verified")),
                ("usque-engine", "standalone_vault_ipc_release_gate_refuses_before_mutation",
                 ("encrypted standalone IPC production release gate remained closed",)),
            )
            for package, name, markers in portable_tests:
                print(f"RUN PORTABLE SYNTHETIC REGRESSION {package}::{name}", flush=True)
                result = subprocess.run(
                    ["cargo", "+1.97.1", "test", "--locked", "-p", package,
                     "--lib", name, "--", "--test-threads=1", "--nocapture"],
                    cwd=clone, text=True, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, timeout=900,
                )
                print(result.stdout, end="", flush=True)
                if (result.returncode != 0 or
                        result.stdout.count("test result: ok. 1 passed; 0 failed;") != 1 or
                        any(marker not in result.stdout for marker in markers)):
                    raise RuntimeError(f"portable regression did not prove exactly one pass: {name}")
            # Verify the embedded OpenVPN implementation on the exact combined
            # tree, using only synthetic credentials and actual loopback UDP.
            # The IPv4 and IPv6 tests each assert 72 packet round trips,
            # renewed TLS data keys and post-shutdown rejection.
            native_tests = (
                "authenticated_openvpn_udp_uses_loopback_sockets_without_warp",
                "authenticated_openvpn_udp_uses_loopback_sockets_without_warp_ipv6",
                "password_only_and_split_outputs_preserve_mss_zero_and_reject_wrong_credentials",
            )
            for name in native_tests:
                qualified = "interop_tests::" + name
                print(f"RUN COMBINED NATIVE OPENVPN {qualified}", flush=True)
                result = subprocess.run(
                    ["cargo", "+1.97.1", "test", "--locked", "-p", "usque-openvpn",
                     "--features", "interop-test", "--lib", qualified, "--",
                     "--exact", "--test-threads=1", "--nocapture"],
                    cwd=clone, text=True, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, timeout=900,
                )
                print(result.stdout, end="", flush=True)
                if (result.returncode != 0 or
                        result.stdout.count("test result: ok. 1 passed; 0 failed;") != 1):
                    raise RuntimeError(f"combined native OpenVPN regression did not prove exactly one pass: {qualified}")
            print("Five portable plus three combined native OpenVPN synthetic loopback/auth regressions passed; Mac-native and external/provider acceptance NOT verified.", flush=True)
        else:
            print("No combined compilation or runtime acceptance.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("--compile", action="store_true", help="hosted Mac CI ordinary Rust check only")
    parser.add_argument("--compile-linux-portable", action="store_true", help="hosted Linux CI ordinary Rust check and bounded synthetic regressions; no Mac acceptance")
    parser.add_argument("--compile-mac-intel", action="store_true", help="hosted Intel macOS compilation and seven ordinary IPC/owner tests, exact reverse-vector and three native loopback/auth regressions; no ARM or TUN acceptance")
    parser.add_argument("--verify-mac-arm", action="store_true", help="hosted Apple Silicon compilation and seven ordinary IPC/owner tests, exact reverse-vector and three native loopback/auth regressions; no root or TUN acceptance")
    parser.add_argument("--verify-mac-intel-utun", action="store_true", help="one isolated hosted Intel root Agent / ordinary Engine local OpenVPN kernel-utun fixture; no external provider or release acceptance")
    parser.add_argument("--verify-mac-arm-utun", action="store_true", help="one isolated hosted native ARM64 root Agent / ordinary Engine local OpenVPN kernel-utun fixture; no external provider or release acceptance")
    parser.add_argument("--verify-mac-intel-route64-generation", action="store_true", help="isolated two actual Intel root process generation-bound lease lifetimes; no kernel TUN/provider acceptance")
    parser.add_argument("--verify-mac-intel-route64-content", action="store_true", help="isolated audited real Prepare with independent synthetic encrypted record pin, stale rejection and local UDP")
    parser.add_argument("--verify-mac-intel-route64-durable", action="store_true", help="standard Intel isolated root crash, separate ordinary recovery and root sidecar readback")
    parser.add_argument("--verify-mac-intel-route64-disconnect", action="store_true", help="one independent standard Intel disconnect-recovery case only; not ARM lifecycle acceptance")
    parser.add_argument("--verify-mac-arm-route64-faults", action="store_true", help="hosted native ARM64 three consecutive authenticated local fault cycles; no production acceptance")
    parser.add_argument("--verify-mac-arm-route64-ipc", action="store_true", help="hosted ARM64 isolated audited actual Route64 Prepare IPC and local kernel UDP; no production")
    parser.add_argument("--verify-route64-typed-scope", action="store_true", help="ordinary hosted pure plan/scope tests and existing production deny boundaries; no I/O grant")
    parser.add_argument("--verify-mac-arm-route64-kernel", action="store_true", help="hosted ARM64 exact root Agent and ordinary UDP kernel-utun fixture; no live provider or release")
    parser.add_argument("--verify-mac-arm-route64-boundary", action="store_true", help="hosted ARM64 root Route64 kernel finalization negative boundary; no kernel utun or production acceptance")
    parser.add_argument("--verify-mac-arm-route64", action="store_true", help="one isolated hosted native ARM64 root Agent / ordinary Engine Route64 reverse logical packet mux; no kernel utun, external WARP or release acceptance")
    parser.add_argument("--verify-mac-intel-route64", action="store_true", help="one isolated hosted Intel root Agent / ordinary Engine Route64 reverse logical packet mux; no kernel utun, external WARP or release acceptance")
    parser.add_argument("--verify-mac-intel-bundle", action="store_true", help="ordinary isolated hosted Intel Mac app build and metadata/signature inspection, never install, launch, or publish")
    parser.add_argument("--verify-mac-arm-bundle", action="store_true", help="ordinary isolated hosted Apple Silicon native app build and deployment floor audit; no install, launch, or publish")
    args = parser.parse_args()
    run(args.upstream, compile_candidate=args.compile, compile_linux_portable=args.compile_linux_portable, compile_mac_intel=args.compile_mac_intel, verify_mac_arm=args.verify_mac_arm, verify_mac_intel_utun=args.verify_mac_intel_utun, verify_mac_intel_route64=args.verify_mac_intel_route64, verify_mac_intel_bundle=args.verify_mac_intel_bundle, verify_mac_arm_bundle=args.verify_mac_arm_bundle, verify_mac_arm_utun=args.verify_mac_arm_utun, verify_mac_arm_route64=args.verify_mac_arm_route64, verify_mac_arm_route64_boundary=args.verify_mac_arm_route64_boundary, verify_mac_arm_route64_kernel=args.verify_mac_arm_route64_kernel, verify_route64_typed_scope=args.verify_route64_typed_scope, verify_mac_arm_route64_ipc=args.verify_mac_arm_route64_ipc, verify_mac_arm_route64_faults=args.verify_mac_arm_route64_faults, verify_mac_intel_route64_disconnect=args.verify_mac_intel_route64_disconnect, verify_mac_intel_route64_durable=args.verify_mac_intel_route64_durable, verify_mac_intel_route64_content=args.verify_mac_intel_route64_content, verify_mac_intel_route64_generation=args.verify_mac_intel_route64_generation)
