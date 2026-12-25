#!/usr/bin/env python3
"""One exact combined OpenVPN Agent/Engine kernel-utun regression.

Internal CI entry point: the extended plan supplies the disposable tree.
This never runs a production app or external provider. Only the already
reviewed ignored Agent/Engine fixture may run on an isolated hosted Mac.
"""
import json
import os
from pathlib import Path
import platform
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
PINNED = "f0358c5638929e7ad76565fcbdf3a38270498bda"


def require_host():
    if (platform.system() != "Darwin" or platform.machine() != "x86_64"
            or os.getuid() == 0
            or os.getenv("GITHUB_ACTIONS") != "true"
            or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("USQUE_DISPOSABLE_MAC") != "1"
            or os.getenv("USQUE_TEST_LIVE_WARP") is not None):
        raise ValueError("only a disposable ordinary-user hosted Intel Mac is permitted")


def check_fixture_tree(clone):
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
    if (engine.count("async fn standalone_openvpn_real_root_agent_child()") != 1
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


def run(clone):
    require_host()
    check_fixture_tree(clone)
    for path in (OLD_HELPER, OLD_DATA, HELPER, DATA):
        absent(path)
    env = dict(os.environ, CARGO_TARGET_DIR=str(clone / "target"), CARGO_PROFILE_TEST_DEBUG="0")
    # The compile and invocation both use the same exact 91-patch disposable
    # tree; a previously built or ordinary-production test is not accepted.
    engine = build(clone, "usque-engine", "macos-test-tun,wireguard", env)
    agent = build(clone, "usque-agent", "macos-test-tun", env)
    subprocess.run(["cargo", "+1.97.1", "build", "--locked", "-p", "usque-agent",
                    "--features", "macos-test-tun", "--bin", "usque-agent"],
                   cwd=clone, env=env, check=True, timeout=1200)
    recovery = checked_executable(clone / "target/debug/usque-agent", clone / "target")
    # Fresh disposable namespace for the local administrator-recovery
    # supervisor; this is NOT a launchd installation. Never install a package.
    for path in (OLD_HELPER, OLD_DATA, HELPER, DATA):
        absent(path)
    for path, mode in ((HELPER, "0755"), (DATA, "0755"), (DATA / "Agent", "0700")):
        subprocess.run(["/usr/bin/sudo", "-n", "/usr/bin/install", "-d", "-o", "root", "-g",
                        "wheel", "-m", mode, str(path)], check=True)
    subprocess.run(["/usr/bin/sudo", "-n", "/usr/bin/install", "-o", "root", "-g", "wheel", "-m",
                    "0755", str(recovery), str(HELPER / "usque-agent")], check=True)
    cmd = [sys.executable, str(clone / "tool/macos_tun_deadline.py"), "/usr/bin/sudo", "-n", "/usr/bin/env",
           "USQUE_DISPOSABLE_MAC=1", "GITHUB_ACTIONS=true", "RUNNER_ENVIRONMENT=github-hosted",
           f"USQUE_REAL_ENGINE_TEST_BINARY={engine}", str(agent),
           "--ignored", "--exact", TEST, "--test-threads=1", "--nocapture", "--color=never"]
    print("RUN EXACT COMBINED HOSTED INTEL KERNEL UTUN " + TEST, flush=True)
    # The already-reviewed, namespace-adjusted deadline supervisor keeps
    # local recovery independent of the Actions control connection.
    result = subprocess.run(cmd, cwd=clone, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = result.stdout
    print(log, end="", flush=True)
    for path in (OLD_HELPER, OLD_DATA, HELPER / "control.sock"):
        absent(path)
    if result.returncode or log.count(PASS) != 2 or any(marker not in log for marker in MARKERS):
        raise RuntimeError("exact root Agent and ordinary Engine kernel-utun acceptance not proved")
    print("Exact combined Intel hosted kernel-utun and local OpenVPN fixture passed; "
          "Apple Silicon, production App, external provider and package acceptance remain required.", flush=True)
