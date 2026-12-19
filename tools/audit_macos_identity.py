#!/usr/bin/env python3
"""Find original USQUE macOS identities in a candidate source tree.

Use --baseline to check a pinned upstream checkout. The default gate fails
closed on missing inputs or when a release candidate still contains old IDs.
No software is installed and no files in the source tree are changed.
"""
import argparse
import pathlib
import re
import sys

ROOTS = ("apps/usque_gui/lib", "apps/usque_gui/macos", "crates", "tool")
REQUIRED = (
    "apps/usque_gui/macos/Runner/Configs/AppInfo.xcconfig",
    "crates/usque-agent/src/macos/mod.rs",
    "crates/usque-platform/src/macos_keychain.rs",
    "tool/macos-agent/Maintenance.swift",
    "tool/macos_package.py",
)
EXTENSIONS = {
    ".rs", ".swift", ".dart", ".m", ".mm", ".h", ".py", ".sh",
    ".plist", ".entitlements", ".xcconfig", ".pbxproj",
}
PATTERNS = {
    "bundle/signing/keychain": re.compile(r"io\.github\.georgexie2333\.usque\b", re.I),
    "original application bundle name": re.compile(r"\bUsque\.app\b", re.I),
    "agent/launchd/socket": re.compile(r"\bcom\.usque\.agent\b", re.I),
    "application data": re.compile(r"Application Support/Usque(?=[/\"']|$)", re.I),
    "upstream updater": re.compile(
        r"(?:github\.com|api\.github\.com)(?:/repos)?/GeorgeXie2333/usque-app",
        re.I,
    ),
}


def scan(root):
    missing = [name for name in (*ROOTS, *REQUIRED) if not (root / name).exists()]
    if missing:
        raise ValueError("missing source inputs: " + ", ".join(missing))
    hits = []
    for base in ROOTS:
        for path in sorted((root / base).rglob("*")):
            if not path.is_file() or path.is_symlink() or path.suffix not in EXTENSIONS:
                continue
            relative = path.relative_to(root)
            if set(relative.parts) & {"build", "Pods", "target", ".dart_tool"}:
                continue
            for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for label, pattern in PATTERNS.items():
                    if pattern.search(line):
                        hits.append((label, relative.as_posix(), line_no))
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path)
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    try:
        hits = scan(args.source)
    except (UnicodeError, OSError, ValueError) as exc:
        print(f"Cannot audit candidate source: {exc}", file=sys.stderr)
        return 2
    for label, path, line_no in hits:
        print(f"{label}: {path}:{line_no}")
    if args.baseline:
        expected = {"bundle/signing/keychain", "agent/launchd/socket", "application data"}
        if not expected <= {label for label, _, _ in hits}:
            print("Pinned baseline is missing expected identity surfaces.", file=sys.stderr)
            return 2
        print(f"Baseline audit: {len(hits)} references found; not coexistence approval.")
        return 0
    if hits:
        print("Release gate blocked: original USQUE identifiers remain.", file=sys.stderr)
        return 1
    print("No matching original identifiers in audited source; runtime coexistence still required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
