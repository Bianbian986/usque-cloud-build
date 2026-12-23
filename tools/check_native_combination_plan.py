#!/usr/bin/env python3
"""Check the staged TEST-ONLY combination plan in a disposable local clone.

Default checks use no network or build. Explicit --compile runs an ordinary\nlocked Rust check only on a hosted Mac CI runner; never launches or installs.
With --validate-only, only checks the manifest order and exact local Git blob hashes.
"""
import argparse
import hashlib
import json
import os
import platform
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/native-combination-test-plan.json"
PINNED = "f0358c5638929e7ad76565fcbdf3a38270498bda"
GROUPS = ("route64", "route64_selection", "openvpn", "baseline")
SCRIPTS = (
    "tools/prepare_macos_agent_namespace.py",
    "tools/prepare_macos_user_namespace.py",
    "tools/prepare_macos_bundle_namespace.py",
    "tools/prepare_macos_native_brand.py",
)
PATCH = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.patch\Z")
SHA1 = re.compile(r"[0-9a-f]{40}\Z")


def git_blob_sha1(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def git(*args, cwd=None, capture=False):
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", *map(str, args)],
        cwd=cwd, check=True, text=True,
        stdout=subprocess.PIPE if capture else None,
    )
    return result.stdout.strip() if capture else None


def checked_file(root, relative, expected):
    path = root / relative
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
        raise ValueError(f"not an ordinary repository file: {relative}")
    if not SHA1.fullmatch(expected) or git_blob_sha1(path.read_bytes()) != expected:
        raise ValueError(f"changed Git blob; update exact evidence before using: {relative}")
    return path.resolve()


def validate(root, manifest):
    if manifest["schema"] != 1 or manifest["upstream_commit"] != PINNED:
        raise ValueError("unexpected schema or pinned upstream")
    if manifest["title"] != "Native combined patch plan — TEST ONLY":
        raise ValueError("only the explicitly staged test plan is accepted")
    expected_order = []
    evidence = manifest["evidence"]
    if set(evidence) != set(GROUPS):
        raise ValueError("unexpected evidence group")
    for group in GROUPS:
        item = evidence[group]
        if not SHA1.fullmatch(item["repo_commit"]) or any(
            type(item[k]) is not int or item[k] <= 0 for k in ("run_id", "job_id")
        ):
            raise ValueError(f"invalid exact source/run evidence: {group}")
        for name in item["patches"]:
            if not PATCH.fullmatch(name):
                raise ValueError(f"invalid patch name: {name!r}")
            if name not in expected_order:
                expected_order.append(name)
    rows = manifest["candidate_patches"]
    names = [row["name"] for row in rows]
    if names != expected_order or len(names) != len(set(names)):
        raise ValueError("candidate is not the exact ordered union of passed source stacks")
    if set(names).intersection(manifest["excluded_pending"]):
        raise ValueError("pending patch in candidate")
    patches = [checked_file(root, "patches/" + row["name"], row["git_blob_sha1"]) for row in rows]
    scripts = manifest["namespace_scripts"]
    if tuple(row["path"] for row in scripts) != SCRIPTS:
        raise ValueError("unexpected namespace order")
    prepare = [checked_file(root, row["path"], row["git_blob_sha1"]) for row in scripts]
    return patches, prepare


def verify_disposable(upstream, patches, prepare, compile_candidate=False):
    if compile_candidate and (os.getenv("GITHUB_ACTIONS") != "true" or
                              os.getenv("RUNNER_ENVIRONMENT") != "github-hosted" or
                              platform.system() != "Darwin" or platform.machine() != "arm64" or
                              os.getuid() == 0):
        raise ValueError("compile is restricted to ordinary user on hosted Apple Silicon Mac")
    source = upstream.resolve(strict=True)
    if git("rev-parse", "HEAD", cwd=source, capture=True) != PINNED:
        raise ValueError("local upstream checkout is not the pinned revision")
    if git("status", "--porcelain", cwd=source, capture=True):
        raise ValueError("local upstream checkout must be clean")
    with tempfile.TemporaryDirectory(prefix="native-test-combination-") as tmp:
        clone = Path(tmp) / "upstream"
        git("clone", "--local", "--no-hardlinks", "--no-checkout", "--", source, clone)
        git("checkout", "--detach", PINNED, cwd=clone)
        if git("rev-parse", "HEAD", cwd=clone, capture=True) != PINNED:
            raise ValueError("disposable clone is not pinned")
        for patch in patches:
            print(f"CHECK+APPLY {patch.name}", flush=True)
            git("apply", "--check", patch, cwd=clone)
            git("apply", patch, cwd=clone)
        for script in prepare:
            print(f"NAMESPACE {script.name}", flush=True)
            subprocess.run([sys.executable, str(script), str(clone)], check=True)
        # Intent-to-add covers new patch and generated text files as well.
        git("add", "-N", ".", cwd=clone)
        git("diff", "--check", cwd=clone)
        print("Disposable exact patch/namespace checks passed.", flush=True)
        if compile_candidate:
            # No macos-test-tun or preview flag, no root/helper install, no package.
            subprocess.run(["cargo", "+1.97.1", "check", "--locked",
                            "-p", "usque-engine", "-p", "usque-agent"], cwd=clone, check=True)
            print("Combined ordinary Rust check passed; no runtime, installation, package or release acceptance.", flush=True)
        else:
            print("No combined compilation or runtime acceptance.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--validate-only", action="store_true")
    mode.add_argument("--upstream", type=Path, help="already-local clean checkout at exact pinned upstream")
    parser.add_argument("--compile", action="store_true", help="hosted Mac CI ordinary Rust check only")
    args = parser.parse_args()
    if args.compile and args.upstream is None:
        parser.error("--compile requires --upstream")
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        patches, prepare = validate(ROOT, manifest)
        print(f"TEST ONLY: {len(patches)} exact patch blobs and {len(prepare)} namespace script blobs verified.")
        if args.upstream is not None:
            verify_disposable(args.upstream, patches, prepare, compile_candidate=args.compile)
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"Combination preflight failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
