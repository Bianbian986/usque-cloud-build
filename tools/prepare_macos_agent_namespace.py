#!/usr/bin/env python3
"""Prepare only the macOS helper namespace in a disposable pinned checkout."""
import argparse
import pathlib
import subprocess

UPSTREAM = "f0358c5638929e7ad76565fcbdf3a38270498bda"
REPLACEMENTS = {
    b"com.usque.agent": b"com.aetherlink.native.agent",
    b"Application Support/Usque/Agent": b"Application Support/AetherLinkNative/Agent",
}
FILES = {
    "apps/usque_gui/lib/services/desktop_engine_transport.dart": (1, 0),
    "apps/usque_gui/macos/Runner/AgentMaintenance.swift": (1, 0),
    "crates/usque-agent/src/macos/command.rs": (1, 0),
    "crates/usque-agent/src/macos/mod.rs": (4, 3),
    "crates/usque-agent/src/macos/server.rs": (0, 2),
    "crates/usque-agent/src/macos/system_proxy.rs": (0, 1),
    "crates/usque-engine/src/macos_agent.rs": (4, 0),
    "crates/usque-engine/tests/macos_tun_exit.rs": (1, 1),
    "tool/macos-agent/Maintenance.swift": (6, 1),
    "tool/macos_package.py": (1, 0),
    "tool/macos_tun_deadline.py": (2, 0),
    "tool/macos_tun_engine.sh": (2, 1),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path)
    args = parser.parse_args()
    root = args.source.resolve()
    head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if head != UPSTREAM:
        parser.error("source is not the reviewed upstream commit")
    pending = []
    for relative, expected in FILES.items():
        path = root / relative
        if path.resolve() != path or not path.is_file():
            parser.error(f"not a regular source file: {relative}")
        before = path.read_bytes()
        actual = tuple(before.count(old) for old in REPLACEMENTS)
        if actual != expected:
            parser.error(f"reviewed occurrence counts changed in {relative}: {actual} != {expected}")
        after = before
        for old, new in REPLACEMENTS.items():
            after = after.replace(old, new)
        pending.append((path, after))
    for path, after in pending:
        path.write_bytes(after)
    print(f"Prepared {len(pending)} helper paths; GUI bundle and user vault are not yet isolated.")


if __name__ == "__main__":
    main()
