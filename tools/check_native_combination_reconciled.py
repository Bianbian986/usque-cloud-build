#!/usr/bin/env python3
"""Combination-only reconciliation; original independently tested blobs are unchanged.

Git applies EOF hunks at EOF. Route64 appended an independent test module
function after the OpenVPN test block. Later OpenVPN patches also append after
the old EOF. Temporarily project only the exact, hash-validated Route64
suffix out of the source file, then restore it verbatim after OpenVPN hunks.
This is a distinct combination candidate, not a passed native build.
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
    ROOT, MANIFEST, PINNED, git, validate,
)

ROUTE_PATCH = "macos-route64-root-engine.patch"
REMOVE_BEFORE = "macos-openvpn-real-utun-closure.patch"
RESTORE_AFTER = "macos-openvpn-shared-darwin-pump.patch"
SOURCE = "crates/usque-engine/src/macos_agent/request_tests.rs"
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


def run(upstream, compile_candidate=False, compile_linux_portable=False):
    if compile_candidate and compile_linux_portable:
        raise ValueError("choose exactly one compile platform")
    if compile_linux_portable and (os.getenv("GITHUB_ACTIONS") != "true" or
                                    os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or
                                    platform.system() != "Linux" or os.getuid() == 0):
        raise ValueError("portable compile is restricted to ordinary user on hosted Linux")
    if compile_candidate and (os.getenv("GITHUB_ACTIONS") != "true" or
                              os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or
                              platform.system() != "Darwin" or platform.machine() != "arm64" or
                              os.getuid() == 0):
        raise ValueError("compile is restricted to ordinary user on hosted Apple Silicon Mac")
    patches, prepare = validate(ROOT, json.loads(MANIFEST.read_text()))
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
                data = target.read_bytes()
                if not projected or restored or suffix in data or not data.endswith(b"\n"):
                    raise ValueError("unexpected projection state at restore")
                target.write_bytes(data + suffix)
                if not target.read_bytes().endswith(suffix):
                    raise ValueError("Route64 suffix restoration failed")
                restored = True
                print("RESTORE identical Route64 suffix after OpenVPN EOF append stack", flush=True)
        if not restored or target.read_bytes().count(suffix) != 1:
            raise ValueError("missing or modified Route64 suffix")
        for script in prepare:
            subprocess.run([sys.executable, str(script), str(clone)], check=True)
        git("add", "-N", ".", cwd=clone)
        git("diff", "--check", cwd=clone)
        print(f"Reconciled {len(patches)} exact patch blobs, preserved Route64 suffix once.", flush=True)
        if compile_candidate:
            # Same restricted ordinary check as the original combination plan.
            subprocess.run(["cargo", "+1.97.1", "check", "--locked",
                            "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
            print("Combined ordinary Rust check passed; no runtime, installation, package or release acceptance.", flush=True)
        elif compile_linux_portable:
            subprocess.run(["cargo", "+1.97.1", "check", "--locked",
                            "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
            print("Combined portable Linux ordinary Rust check passed; Mac-only code and runtime NOT verified.", flush=True)
        else:
            print("No combined compilation or runtime acceptance.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("--compile", action="store_true", help="hosted Mac CI ordinary Rust check only")
    parser.add_argument("--compile-linux-portable", action="store_true", help="hosted Linux CI ordinary Rust check only; no Mac acceptance")
    args = parser.parse_args()
    run(args.upstream, compile_candidate=args.compile, compile_linux_portable=args.compile_linux_portable)
