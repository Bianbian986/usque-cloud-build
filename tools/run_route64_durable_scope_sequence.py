#!/usr/bin/env python3
"""Fixed local sequence inside the existing hosted-root deadline supervisor.

Only the selected isolated Route64 test executables may run; never use
this as an arbitrary command runner. The ordinary non-test recovery
binary executes in a separate process even if the intentional crash
stage fails. The enclosing watchdog retries recovery on any failure.
"""
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys

RECOVERY = Path("/Library/PrivilegedHelperTools/com.aetherlink.native.agent/usque-agent")
STAGE = "macos::server::tests::route64_ipc_durable_scope_crash_root"
VERIFY = "macos::server::tests::route64_ipc_durable_scope_verify_after_recovery"

def checked_binary(raw):
    path = Path(raw)
    if not path.is_absolute() or path.is_symlink() or path.name == "usque-agent":
        raise ValueError("unexpected test binary")
    meta = path.stat()
    if not stat.S_ISREG(meta.st_mode) or meta.st_uid != os.getuid() or not meta.st_mode & 0o111:
        raise ValueError("unexpected test binary ownership/mode")
    if not path.is_relative_to(Path.cwd().resolve() / "target"):
        raise ValueError("test binary is outside exact temporary candidate")
    return path

def main():
    if (len(sys.argv) != 3 or platform.system() != "Darwin" or platform.machine() != "x86_64"
            or os.getuid() == 0 or os.getenv("GITHUB_ACTIONS") != "true"
            or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or os.getenv("USQUE_DISPOSABLE_MAC") != "1"
            or os.getenv("USQUE_TEST_LIVE_WARP") is not None):
        raise RuntimeError("only ordinary standard hosted Intel Mac is permitted")
    agent, engine = map(checked_binary, sys.argv[1:])
    meta = RECOVERY.stat()
    if RECOVERY.is_symlink() or not stat.S_ISREG(meta.st_mode) or meta.st_uid != 0 or not meta.st_mode & 0o111:
        raise ValueError("unexpected ordinary recovery executable")
    root_prefix = ["/usr/bin/sudo", "-n", "/usr/bin/env",
                   "USQUE_DISPOSABLE_MAC=1", "GITHUB_ACTIONS=true", "RUNNER_ENVIRONMENT=github-hosted",
                   "USQUE_ROUTE64_PEER_MODE=kernel-ipc", f"USQUE_REAL_ENGINE_TEST_BINARY={engine}", str(agent),
                   "--ignored", "--exact"]
    stage_status = None
    recovery_status = None
    try:
        print("RUN ROUTE64 DURABLE CRASH STAGE", flush=True)
        stage_status = subprocess.run([*root_prefix, STAGE, "--test-threads=1", "--nocapture", "--color=never"]).returncode
    finally:
        # Run outside the terminated root test and ordinary Engine processes.
        # This is the normal installed test-namespace binary, compiled without
        # cfg(test); it does not know the separate sidecar schema.
        print("RUN INDEPENDENT ORDINARY NON-TEST RECOVERY", flush=True)
        recovery_status = subprocess.run(["/usr/bin/sudo", "-n", str(RECOVERY), "--recover-state"],
                                         timeout=45).returncode
        if recovery_status == 0:
            print("ordinary non-test recovery binary completed in a separate process", flush=True)
    if stage_status or recovery_status:
        return 1
    print("RUN INDEPENDENT ROOT SIDECAR READBACK", flush=True)
    return subprocess.run([*root_prefix, VERIFY, "--test-threads=1", "--nocapture", "--color=never"]).returncode

if __name__ == "__main__":
    sys.exit(main())
