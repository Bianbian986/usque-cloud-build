#!/usr/bin/env python3
"""Exact combined, separately scoped hosted Agent/Engine fixture gates.

Internal CI entry points: the extended plan supplies the disposable tree.
Only the reviewed OpenVPN kernel-utun or Route64 reverse logical mux
fixture may run on a fresh, isolated hosted Mac of an explicitly selected architecture. No external peer,
production App, arbitrary test selector or package installation is allowed.
"""
import json
import os
from pathlib import Path
import platform
import re
import stat
import subprocess
import sys

HELPER = Path("/Library/PrivilegedHelperTools/com.aetherlink.native.agent")
DATA = Path("/Library/Application Support/AetherLinkNative")
OLD_HELPER = Path("/Library/PrivilegedHelperTools/com.usque.agent")
OLD_DATA = Path("/Library/Application Support/Usque/Agent")
TEST = "macos::server::tests::standalone_openvpn_real_root_agent_engine_dispatch"
PASS = "test result: ok. 1 passed; 0 failed;"
MARKERS = (
    "exact standalone endpoint descriptor and operation-local release receipt acquired together",
    "ordinary Engine verified authenticated OpenVPN IP roundtrip through real utun and Agent cleanup",
    "ordinary application received reversed OpenVPN UDP service reply through kernel utun",
    "root Agent actual dispatcher and Engine authenticated packet closure verified",
)
ROUTE64_TEST = "macos::server::tests::route64_real_root_agent_engine_dispatch"
ROUTE64_MARKERS = (
    "actual selected identity loaded from vault; wrong team, missing pin, locked and cancelled denied before root grant",
    "registered team import pinned exact endpoints; stale, override and cancellation rejected; product gate unchanged",
    "Route64 staged vault read denied interaction-required identity even under interactive caller scope",
    "ordinary Engine accepted exact reverse UDP through owned logical Route64 packet mux",
    "ordinary Engine verified authenticated Route64 WG/H3 IP roundtrip and real Agent cleanup",
    "root Agent actual dispatcher and Engine Route64 closure verified",
)
ROUTE64_BOUNDARY_MARKER = "root Route64 scope rejected valid unstaged WARP finalization; no utun, route or DNS receipt"
ROUTE64_KERNEL_MARKERS = (
    "real root Agent committed exact Route64 kernel network plan",
    "ordinary application received reverse Route64 UDP through kernel utun and shared Darwin pump",
)
ROUTE64_IPC_MARKERS = (
    "real authenticated Route64 Prepare IPC bound exact owner, fence and revision metadata before grant",
    "ordinary Engine sent typed Route64 Prepare with current local vault revisions",
)
ROUTE64_CONTENT_MARKERS = (
    "root independently authenticated original encrypted fixture identity before child edit",
    "ordinary Engine rejected real prior encrypted identity content after authorized fixture edit",
    "root authenticated Prepare rejected independently pinned stale encrypted identity before native authorization",
    "root confirmed isolated synthetic encrypted vault and key removed",
)
ROUTE64_GENERATION_MARKERS = (
    "root independently authenticated generation before ordinary ABA edit",
    "ordinary Engine restored identical packed identity content with a new persistent generation",
    "root rejected genuine older generation at Prepare despite identical current content",
    "root verified same authenticated generation in independently restarted Agent process",
    "actual new lease reused numerical ID but rejected previous owner connection and fence",
    "root generation lease stage first clean",
    "root generation lease stage second clean",
    "new root retired non-secret previous lease evidence",
    "independent sequence removed synthetic vault after both Agent process lifetimes",
)
ROUTE64_GENERATION_UDP_MARKER = "ordinary Engine acquired and exchanged local UDP using generation-bound real lease"
ROUTE64_FAULT_TEST = "macos::server::tests::route64_ipc_fault_lifecycle_real_root_and_engine"
ROUTE64_FAULT_MARKERS = (
    "real Route64 startup cancelled after observed outer handshake and exact grant cleanup",
    "root injected loss by shutting down the single real Route64 outer socket with permit retained",
    "actual Route64 outer socket loss reached data plane; ordinary UDP received no reply",
    "Route64 outer worker failure stayed terminal on repeated owner shutdown",
    "real Route64 outer loss recovered native state with no replacement dial",
    "real Disconnect returned injected route-restore failure with native receipts and protection retained",
    "ordinary Engine observed real disconnect failure and closed owner stream",
    "actual lost-owner handler recovered failed Disconnect and repeated native recovery was idempotent",
    "Route64 actual fault cycle cancel ended with original network snapshot and clean native journal",
    "Route64 actual fault cycle outer-loss ended with original network snapshot and clean native journal",
    "Route64 actual fault cycle disconnect ended with original network snapshot and clean native journal",
    "three consecutive real authenticated Route64 fault cycles reopened the cleaned native namespace",
)
ROUTE64_DISCONNECT_TEST = "macos::server::tests::route64_ipc_disconnect_recovery_real_root_and_engine"
ROUTE64_DISCONNECT_MARKERS = (
    "real Disconnect returned injected route-restore failure with native receipts and protection retained",
    "ordinary Engine observed real disconnect failure and closed owner stream",
    "actual lost-owner handler recovered failed Disconnect and repeated native recovery was idempotent",
    "Route64 actual fault cycle disconnect ended with original network snapshot and clean native journal",
)
ROUTE64_DURABLE_MARKERS = (
    "root non-secret Route64 scope intent durably saved before authenticated Prepare",
    "ordinary Engine acknowledged real committed Route64 kernel scope before abrupt termination",
    "root terminated exact audited ordinary Engine after Commit without release or Disconnect",
    "root process leaving actual active native journals for independent ordinary recovery",
    "ordinary non-test recovery binary completed in a separate process",
    "new root process verified unchanged sidecar and clean native journals before sidecar retirement",
)
PINNED = "f0358c5638929e7ad76565fcbdf3a38270498bda"


def require_host(architecture="x86_64"):
    if architecture not in ("x86_64", "arm64"):
        raise ValueError("unsupported hosted fixture architecture")
    if (platform.system() != "Darwin" or platform.machine() != architecture
            or os.getuid() == 0
            or os.getenv("GITHUB_ACTIONS") != "true"
            or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("USQUE_DISPOSABLE_MAC") != "1"
            or os.getenv("USQUE_TEST_LIVE_WARP") is not None):
        raise ValueError("only a disposable ordinary-user hosted Mac of the selected architecture is permitted")


def check_fixture_tree(clone, route64=False):
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=clone, text=True).strip()
    if head != PINNED or not clone.name == "upstream" or not clone.parent.name.startswith("native-combination-reconciled-"):
        raise ValueError("not the pinned disposable extended candidate")
    deadline = (clone / "tool/macos_tun_deadline.py").read_text(encoding="utf-8")
    if (str(HELPER / "usque-agent") not in deadline
            or "system/com.aetherlink.native.agent" not in deadline
            or "system/com.usque.agent" in deadline
            or str(OLD_HELPER) in deadline):
        raise ValueError("local timeout supervisor must recover only the isolated helper")
    # The exact fixture has the test-only ordinary child + audited cleanup
    # markers. Fail before privilege if the expected integration is absent.
    engine = (clone / "crates/usque-engine/src/macos_agent/request_tests.rs").read_text(encoding="utf-8")
    agent = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
    if route64:
        selection = (clone / "crates/usque-engine/src/route64_startup_selection.rs").read_text(encoding="utf-8")
        if (engine.count("async fn route64_real_root_agent_child()") != 1
                or agent.count("fn route64_real_root_agent_engine_dispatch()") != 1
                or any(marker not in selection for marker in ROUTE64_MARKERS[:3])
                or any(marker not in engine for marker in ROUTE64_MARKERS[3:5])
                or ROUTE64_MARKERS[5] not in agent
                or "receipt.control_api_candidates.is_empty() && receipt.interface.is_none()" not in agent
                or "assert_eq!(reply.as_ref(), expected);" not in engine
                or "controlled_reverse_udp_peer(peer, inner_local," not in engine):
            raise ValueError("expected exact Route64 reverse logical mux fixture markers missing")
    elif (engine.count("async fn standalone_openvpn_real_root_agent_child()") != 1
            or agent.count("fn standalone_openvpn_real_root_agent_engine_dispatch()") != 1
            or any(marker not in engine for marker in MARKERS[:3])
            or MARKERS[3] not in agent):
        raise ValueError("expected exact kernel-utun fixture markers missing")


def artifact_path(lines, name, target_root):
    paths = []
    for line in lines:
        obj = json.loads(line)
        if obj.get("reason") != "compiler-artifact":
            continue
        target = obj.get("target", {})
        if ("lib" in target.get("kind", [])
                and target.get("name") in (name, name.replace("_", "-"))
                and obj.get("profile", {}).get("test") and obj.get("executable")):
            paths.append(Path(obj["executable"]))
    if len(paths) != 1:
        raise ValueError(f"expected one {name} test executable, got {len(paths)}")
    return checked_executable(paths[0], target_root)


def checked_executable(path, target_root):
    if (not path.is_absolute() or path.is_symlink()
            or not path.resolve(strict=True).is_relative_to(target_root.resolve(strict=True))):
        raise ValueError("executable must be a regular file in candidate target directory")
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or not info.st_mode & 0o111:
        raise ValueError("unexpected test executable ownership or mode")
    return path.resolve()


def absent(path):
    # Also reject dangling symlinks; no existing install must be touched.
    for flag in ("-e", "-L"):
        r = subprocess.run(["/usr/bin/sudo", "-n", "/bin/test", "!", flag, str(path)], check=False)
        if r.returncode:
            raise RuntimeError("unexpected existing namespace: " + str(path))


def build(clone, package, features, env):
    cmd = ["cargo", "+1.97.1", "test", "--locked", "-p", package,
           "--features", features, "--lib", "--no-run", "--message-format=json-render-diagnostics"]
    result = subprocess.run(cmd, cwd=clone, env=env, text=True, stdout=subprocess.PIPE, timeout=1800)
    if result.returncode:
        print(result.stdout, end="", flush=True)
        raise RuntimeError("test executable build failed: " + package)
    return artifact_path(result.stdout.splitlines(), package.replace("-", "_"), clone / "target")


def run(clone, *, route64=False, architecture="x86_64", route64_boundary=False, route64_kernel=False, route64_ipc=False, route64_faults=False, route64_disconnect_only=False, route64_durable=False, route64_content=False, route64_generation_restart=False):
    if type(route64) is not bool:
        raise ValueError("fixture selection is a fixed boolean")
    if type(route64_boundary) is not bool or (route64_boundary and (not route64 or architecture != "arm64")):
        raise ValueError("Route64 boundary requires the explicit native ARM64 fixture")
    if type(route64_disconnect_only) is not bool or (route64_disconnect_only and (not route64_ipc or route64_faults or architecture != "x86_64")):
        raise ValueError("targeted disconnect recovery requires explicit isolated Intel-only mode")
    if type(route64_durable) is not bool or (route64_durable and (not route64_ipc or route64_faults or route64_disconnect_only or architecture != "x86_64")):
        raise ValueError("durable scope recovery requires explicit isolated Intel-only mode")
    if type(route64_kernel) is not bool or (route64_kernel and (not route64 or route64_boundary or (architecture != "arm64" and not (route64_disconnect_only or route64_durable or route64_content)))):
        raise ValueError("Route64 kernel requires explicit ARM64 fixture, except distinct Intel recovery or content targets")
    if type(route64_ipc) is not bool or (route64_ipc and not route64_kernel):
        raise ValueError("Route64 IPC requires explicit isolated kernel mode")
    if type(route64_faults) is not bool or (route64_faults and not route64_ipc):
        raise ValueError("fault lifecycle requires explicit isolated Route64 IPC mode")
    if type(route64_content) is not bool or (route64_content and (not route64_ipc or route64_faults or route64_disconnect_only or route64_durable or architecture != "x86_64")):
        raise ValueError("persistent content must use independent standard Intel IPC mode")
    if type(route64_generation_restart) is not bool or (route64_generation_restart and (not route64_content or not route64_ipc or not route64_kernel or not route64 or route64_boundary or route64_faults or route64_disconnect_only or route64_durable or architecture != "x86_64")):
        raise ValueError("generation lease restart requires only distinct Intel content IPC fixture")
    require_host(architecture)
    check_fixture_tree(clone, route64=route64)
    if route64_generation_restart:
        agent_source = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
        engine_source = (clone / "crates/usque-engine/src/macos_agent/request_tests.rs").read_text(encoding="utf-8")
        if any(agent_source.count("fn " + name + "()") != 1 for name in ("route64_generation_lease_first_process", "route64_generation_lease_second_process")) or engine_source.count("async fn route64_generation_lease_ordinary_child()") != 1:
            raise ValueError("exact two-process generation lease fixture targets missing")
    if route64_content:
        selection = (clone / "crates/usque-engine/src/route64_startup_selection.rs").read_text(encoding="utf-8")
        server = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
        if selection.count(ROUTE64_CONTENT_MARKERS[1]) != 1 or any(server.count(marker) != 1 for marker in (ROUTE64_CONTENT_MARKERS[0], *ROUTE64_CONTENT_MARKERS[2:])):
            raise ValueError("exact persistent content fixture markers missing")
    if route64_durable:
        source = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
        if any(source.count("fn " + name + "()") != 1 for name in ("route64_ipc_durable_scope_crash_root", "route64_ipc_durable_scope_verify_after_recovery")):
            raise ValueError("expected exact separate durable scope tests missing")
    if route64_disconnect_only:
        source = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
        if source.count("fn route64_ipc_disconnect_recovery_real_root_and_engine()") != 1:
            raise ValueError("expected exact Intel Disconnect target missing")
    if route64_faults:
        source = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
        if source.count("fn route64_ipc_fault_lifecycle_real_root_and_engine()") != 1:
            raise ValueError("expected exact Route64 fault lifecycle entry missing")
    if route64_ipc:
        engine = (clone / "crates/usque-engine/src/macos_agent/request_tests.rs").read_text(encoding="utf-8")
        agent = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
        if agent.count(ROUTE64_IPC_MARKERS[0]) != 1 or engine.count(ROUTE64_IPC_MARKERS[1]) != 1:
            raise ValueError("expected exact authenticated Route64 Prepare markers missing")
    if route64_kernel:
        engine = (clone / "crates/usque-engine/src/macos_agent/request_tests.rs").read_text(encoding="utf-8")
        agent = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
        if agent.count(ROUTE64_KERNEL_MARKERS[0]) != 1 or engine.count(ROUTE64_KERNEL_MARKERS[1]) != 1:
            raise ValueError("expected exact Route64 kernel positive markers missing")
    if route64_boundary:
        source = (clone / "crates/usque-agent/src/macos/server.rs").read_text(encoding="utf-8")
        if source.count(ROUTE64_BOUNDARY_MARKER) != 1:
            raise ValueError("expected exact Route64 kernel boundary regression missing")
    for path in (OLD_HELPER, OLD_DATA, HELPER, DATA):
        absent(path)
    env = dict(os.environ, CARGO_TARGET_DIR=str(clone / "target"), CARGO_PROFILE_TEST_DEBUG="0")
    # The compile and invocation both use the same exact 91 base/extension patches plus one tested correction in a disposable
    # tree; a previously built or ordinary-production test is not accepted.
    engine = build(clone, "usque-engine", "macos-test-tun,wireguard", env)
    agent = build(clone, "usque-agent", "macos-test-tun", env)
    subprocess.run(["cargo", "+1.97.1", "build", "--locked", "-p", "usque-agent",
                    "--features", "macos-test-tun", "--bin", "usque-agent"],
                   cwd=clone, env=env, check=True, timeout=1200)
    recovery = checked_executable(clone / "target/debug/usque-agent", clone / "target")
    for executable in (engine, agent, recovery):
        arches = subprocess.check_output(["/usr/bin/lipo", "-archs", str(executable)], text=True).split()
        if arches != [architecture]:
            raise ValueError(f"unexpected fixture Mach-O architecture: {arches}")
    print(f"Native fixture test binaries and recovery: {architecture}", flush=True)
    # Fresh disposable namespace for the local administrator-recovery
    # supervisor; this is NOT a launchd installation. Never install a package.
    for path in (OLD_HELPER, OLD_DATA, HELPER, DATA):
        absent(path)
    for path, mode in ((HELPER, "0755"), (DATA, "0755"), (DATA / "Agent", "0700")):
        subprocess.run(["/usr/bin/sudo", "-n", "/usr/bin/install", "-d", "-o", "root", "-g",
                        "wheel", "-m", mode, str(path)], check=True)
    subprocess.run(["/usr/bin/sudo", "-n", "/usr/bin/install", "-o", "root", "-g", "wheel", "-m",
                    "0755", str(recovery), str(HELPER / "usque-agent")], check=True)
    test = ROUTE64_DISCONNECT_TEST if route64_disconnect_only else ROUTE64_FAULT_TEST if route64_faults else ROUTE64_TEST if route64 else TEST
    markers = ROUTE64_MARKERS if route64 else MARKERS
    if route64_boundary:
        markers += (ROUTE64_BOUNDARY_MARKER,)
    if route64_kernel:
        markers = tuple(m for m in markers if m != ROUTE64_MARKERS[3]) + ROUTE64_KERNEL_MARKERS
    if route64_ipc:
        markers += ROUTE64_IPC_MARKERS
    if route64_content:
        markers += ROUTE64_CONTENT_MARKERS
    if route64_faults:
        markers = ROUTE64_FAULT_MARKERS
    if route64_disconnect_only:
        markers = ROUTE64_DISCONNECT_MARKERS + ROUTE64_IPC_MARKERS + (ROUTE64_KERNEL_MARKERS[0],)
    if route64_durable:
        markers = ROUTE64_DURABLE_MARKERS + ROUTE64_IPC_MARKERS + (ROUTE64_KERNEL_MARKERS[0],)
    if route64_generation_restart:
        markers = ROUTE64_GENERATION_MARKERS
    # Explicitly select reverse IPv4 UDP/IP payload over the local WG/IPv6/H3
    # fixture; this is the logical packet mux, never a kernel utun claim.
    mode = ["USQUE_ROUTE64_PEER_MODE=kernel-ipc" if route64_ipc else "USQUE_ROUTE64_PEER_MODE=kernel" if route64_kernel else "USQUE_ROUTE64_PEER_MODE=reverse"] if route64 else []
    cmd = [sys.executable, str(clone / "tool/macos_tun_deadline.py"), "/usr/bin/sudo", "-n", "/usr/bin/env",
           "USQUE_DISPOSABLE_MAC=1", "GITHUB_ACTIONS=true", "RUNNER_ENVIRONMENT=github-hosted",
           f"USQUE_REAL_ENGINE_TEST_BINARY={engine}", *mode, str(agent),
           "--ignored", "--exact", test, "--test-threads=1", "--nocapture", "--color=never"]
    if route64_durable:
        # The independent local watchdog encloses the entire crash/recover/readback
        # sequence, not just the crash stage. Failure/timeout still invokes its
        # existing administrator recovery path without Actions network access.
        sequence = Path(__file__).resolve().with_name("run_route64_durable_scope_sequence.py")
        cmd = [sys.executable, str(clone / "tool/macos_tun_deadline.py"), sys.executable, str(sequence), str(agent), str(engine)]
    if route64_generation_restart:
        sequence = Path(__file__).resolve().with_name("run_route64_generation_lease_sequence.py")
        cmd = [sys.executable, str(clone / "tool/macos_tun_deadline.py"), sys.executable, str(sequence), str(agent), str(engine)]
    label = ("ROUTE64 INTEL REAL GENERATION LEASE ACROSS ROOT PROCESS RESTART" if route64_generation_restart else
             "ROUTE64 INTEL ENCRYPTED IDENTITY CONTENT PIN PREPARE" if route64_content else
             "ROUTE64 INTEL DURABLE SCOPE PROCESS RECOVERY" if route64_durable else
             "ROUTE64 INTEL TARGETED DISCONNECT RECOVERY" if route64_disconnect_only else
             "ROUTE64 AUTHENTICATED IPC FAULT LIFECYCLE" if route64_faults else
             "ROUTE64 AUTHENTICATED PREPARE IPC KERNEL UDP" if route64_ipc else
             "ROUTE64 KERNEL POSITIVE UDP" if route64_kernel else
             "ROUTE64 KERNEL NEGATIVE BOUNDARY" if route64_boundary else
             "ROUTE64 REVERSE LOGICAL MUX" if route64 else "KERNEL UTUN")
    print("RUN EXACT COMBINED HOSTED " + architecture + " " + label + " " + test, flush=True)
    # The already-reviewed, namespace-adjusted deadline supervisor keeps
    # local recovery independent of the Actions control connection.
    result = subprocess.run(cmd, cwd=clone, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = result.stdout
    print(log, end="", flush=True)
    for path in (OLD_HELPER, OLD_DATA, HELPER / "control.sock"):
        absent(path)
    expected_passes = 4 if (route64_faults or route64_generation_restart) else 2
    if (result.returncode or log.count(PASS) != expected_passes
            or any(log.count(marker) != 1 for marker in markers)):
        raise RuntimeError("exact root Agent and ordinary Engine " + label + " acceptance not proved")
    if route64:
        if route64_generation_restart:
            if log.count(ROUTE64_GENERATION_UDP_MARKER) != 2 or any(m in log for m in ROUTE64_KERNEL_MARKERS + ROUTE64_FAULT_MARKERS + ROUTE64_DURABLE_MARKERS + ROUTE64_CONTENT_MARKERS):
                raise RuntimeError("generation lease restart must prove two real local socket roundtrips without repeating other fixtures")
        if route64_durable:
            before = re.findall(r"ROUTE64_SCOPE_BEFORE_CRASH_SHA256=([0-9a-f]{64})", log)
            after = re.findall(r"ROUTE64_SCOPE_AFTER_ORDINARY_RECOVERY_SHA256=([0-9a-f]{64})", log)
            if len(before) != 1 or before != after or ROUTE64_KERNEL_MARKERS[1] in log or any(m in log for m in ROUTE64_FAULT_MARKERS):
                raise RuntimeError("durable scope did not prove byte-identical cross-process sidecar and independent native cleanup")
        if route64_disconnect_only:
            if ROUTE64_KERNEL_MARKERS[1] in log or any(m in log for m in ROUTE64_FAULT_MARKERS[:5]):
                raise RuntimeError("targeted Disconnect verification must not repeat other fault or success UDP cases")
        if route64_faults:
            if (any(log.count(marker) != 3 for marker in ROUTE64_IPC_MARKERS)
                    or log.count(ROUTE64_KERNEL_MARKERS[0]) != 2
                    or ROUTE64_KERNEL_MARKERS[1] in log):
                raise RuntimeError("fault lifecycle did not prove three distinct Prepare, two real commits, and no repeated success UDP")
        if route64_boundary:
            print("Root-owned Route64 protection-only grant demonstrably cannot finalize a WARP plan or issue a kernel utun; the positive kernel gate remains open.", flush=True)
        # A stale/echo child may not masquerade as the explicitly selected
        # reverse fixture, nor can an unrelated OpenVPN TUN marker count.
        if any(marker in log for marker in MARKERS):
            raise RuntimeError("unexpected OpenVPN fixture ran with Route64")
        if route64_generation_restart:
            print("Exact hosted Intel generation-bound actual lease restart and stale owner/connection/fence rejection passed; same persistent generation, no production or external acceptance.", flush=True)
        elif route64_content:
            print("Exact hosted Intel independently authenticated encrypted identity content pin and stale Prepare rejection with local kernel UDP passed; test-only, not generation, production or real Keychain authorization.", flush=True)
        elif route64_durable:
            print("Exact hosted Intel durable non-secret Route64 scope sidecar and separate ordinary native recovery passed; no production scope replay or external acceptance.", flush=True)
        elif route64_disconnect_only:
            print("Exact hosted Intel targeted Disconnect recovery passed; ARM64 consecutive lifecycle acceptance still separate.", flush=True)
        elif route64_faults:
            print(f"Exact combined {architecture} three consecutive authenticated Route64 fault lifecycle cases passed; no production, external or release acceptance.", flush=True)
        elif route64_ipc:
            print(f"Exact combined {architecture} hosted audited typed Route64 Prepare IPC and kernel local UDP passed; ordinary production endpoint/prepare remains release-gated.", flush=True)
        elif route64_kernel:
            print(f"Exact combined {architecture} hosted Route64 real Agent kernel utun and ordinary local UDP passed; external WARP, product App and package acceptance remain required.", flush=True)
        else:
            print(f"Exact combined {architecture} hosted Route64 reverse logical mux, registered selection, "
                  "real Agent ownership and local cleanup passed; no kernel utun, external WARP, "
                  "product App or package acceptance.", flush=True)
    else:
        print(f"Exact combined {architecture} hosted kernel-utun and local OpenVPN fixture passed; "
              "production App, external provider and formal package acceptance remain required.", flush=True)
