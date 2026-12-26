#!/usr/bin/env python3
"""Bounded public CI diagnostics for the isolated non-authorizing candidate.

The selected phases are fixed, and never open a native helper or provider.
Suppress bulk build progress while retaining actual errors and exact test marks.
"""
from pathlib import Path
import os
import platform
import re
import subprocess
import sys

PINNED = "f0358c5638929e7ad76565fcbdf3a38270498bda"
PASS = "test result: ok. 1 passed; 0 failed;"
MARKERS = (
    "ordinary default and legacy packed reads preserved; no fabricated complete generation",
    "actual partial packed writes and incomplete or duplicate replace invalidated generation until explicit complete replacement",
    "fresh compound identity rejected old ABA generation wrong provider account and malformed metadata",
    "actual compound front edit reimport deletion stale operation and cancellation rejected without I/O grant",
    "isolated synthetic identity and front vaults removed; non-authorizing scope only",
)
REGRESSIONS = (
    "failed_packed_replacement_preserves_old_bytes_and_bulk_delete_stops_on_denial",
    "background_reads_never_prompt_and_manual_unlock_warms_the_cache",
)

def diagnostic_escape(line):
    return line[:1200].replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")

def run(label, args, required=()):
    result = subprocess.run(["cargo", "+1.97.1", *args], text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=900)
    lines = result.stdout.splitlines()
    print("\n".join(lines[-160:]), flush=True)
    if result.returncode:
        # Public annotation retains the actual compile/test failure even if
        # bulk log transport is unavailable. All test inputs are synthetic.
        selected = [line for line in lines if re.search(
            r"error(?:\[E\d+\])?:|panicked at|assertion|FAILED|cannot|could not|help:|--> crates/",
            line, re.I)]
        for line in selected[-25:] or lines[-12:]:
            print("::error title=Isolated scope " + label + "::" + diagnostic_escape(line), flush=True)
        raise SystemExit(result.returncode)
    if required and (result.stdout.count(PASS) != 1 or any(m not in result.stdout for m in required)):
        print("::error title=Isolated scope marker failure::Expected exact one-pass and all evidence markers", flush=True)
        raise SystemExit(1)
    if required:
        print("Exact isolated scope " + label + " one pass verified", flush=True)

def main():
    if (len(sys.argv) != 2 or platform.system() != "Linux" or os.getuid() == 0
            or os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("USQUE_ROUTE64_VAULT_SCOPE_FIXTURE") != "1" or Path.cwd().name != "upstream"
            or subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() != PINNED):
        raise RuntimeError("not the exact isolated hosted candidate")
    stage = sys.argv[1]
    if stage == "ordinary":
        run(stage, ["check", "--quiet", "--locked", "-p", "usque-engine"])
        print("Ordinary Engine compiled without candidate feature; production startup unchanged.")
    elif stage == "candidate":
        run(stage, ["check", "--quiet", "--locked", "-p", "usque-engine", "--features", "route64-vault-candidate"])
        print("Explicit non-authorizing candidate compiled with no startup entry.")
    elif stage == "compound":
        run(stage, ["test", "--quiet", "--locked", "-p", "usque-engine", "--features", "route64-vault-candidate",
                    "--lib", "route64_vault_candidate::tests::route64_compound_non_authorizing_vault_scope_actual",
                    "--", "--exact", "--nocapture"], MARKERS)
    elif stage == "ordinary-regressions":
        for name in REGRESSIONS:
            run(name, ["test", "--quiet", "--locked", "-p", "usque-platform", "--features", "route64-vault-candidate",
                       "--lib", "macos_keychain::tests::" + name, "--", "--exact", "--nocapture"], (PASS,))
        print("Synthetic complete packed snapshot and non-authorizing compound scope only; ordinary WARP regressions passed, no root authority, real Keychain, network, release or production TOCTOU proof.")
    else:
        raise ValueError("unexpected phase")

if __name__ == "__main__":
    main()
