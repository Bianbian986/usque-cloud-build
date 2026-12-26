#!/usr/bin/env python3
"""Two actual root Agent process lifetimes with the same dedicated synthetic vault.

The enclosing local watchdog still performs ordinary native recovery on failure.
No arbitrary test selector, real Keychain, installation or external peer.
"""
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys
import tempfile

TESTS = (
    "macos::server::tests::route64_generation_lease_first_process",
    "macos::server::tests::route64_generation_lease_second_process",
)

def checked_test(raw):
    path = Path(raw)
    if not path.is_absolute() or path.is_symlink() or path.name == "usque-agent":
        raise ValueError("unexpected test executable")
    meta = path.stat()
    if (not stat.S_ISREG(meta.st_mode) or meta.st_uid != os.getuid() or not meta.st_mode & 0o111
            or not path.resolve(strict=True).is_relative_to(Path.cwd().resolve() / "target")):
        raise ValueError("test executable outside isolated candidate")
    return path

def main():
    if (len(sys.argv) != 3 or platform.system() != "Darwin" or platform.machine() != "x86_64"
            or os.getuid() == 0 or os.getenv("GITHUB_ACTIONS") != "true"
            or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or os.getenv("USQUE_DISPOSABLE_MAC") != "1"
            or os.getenv("USQUE_TEST_LIVE_WARP") is not None):
        raise ValueError("only standard hosted ordinary Intel Mac is permitted")
    agent, engine = map(checked_test, sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="route64-content-", dir="/private/tmp") as raw:
        vault = Path(raw)
        meta = vault.stat()
        if vault.parent != Path("/private/tmp") or meta.st_uid != os.getuid() or stat.S_IMODE(meta.st_mode) != 0o700:
            raise ValueError("unexpected isolated synthetic vault")
        prefix = ["/usr/bin/sudo", "-n", "/usr/bin/env",
                  "USQUE_DISPOSABLE_MAC=1", "GITHUB_ACTIONS=true", "RUNNER_ENVIRONMENT=github-hosted",
                  "USQUE_ROUTE64_PEER_MODE=kernel-ipc", "USQUE_ROUTE64_GENERATION_LEASE=1",
                  f"USQUE_ROUTE64_CONTENT_VAULT_DIR={vault}", f"USQUE_REAL_ENGINE_TEST_BINARY={engine}",
                  str(agent), "--ignored", "--exact"]
        for test in TESTS:
            print("RUN INDEPENDENT ACTUAL ROOT GENERATION LEASE " + test, flush=True)
            result = subprocess.run([*prefix, test, "--test-threads=1", "--nocapture", "--color=never"], timeout=100)
            if result.returncode:
                return 1
    if vault.exists():
        raise RuntimeError("isolated synthetic vault not removed")
    print("independent sequence removed synthetic vault after both Agent process lifetimes", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
