#!/usr/bin/env python3
"""Read-only preflight for a built native macOS application before installation."""
import argparse
from pathlib import Path
import plistlib
import re
import sys

APP = "AetherLinkNative.app"
OLD = re.compile(r"io\.github\.georgexie2333\.usque(?:\b|\.)|\bcom\.usque\.agent\b", re.I)


def macos_version(value):
    """Compare Apple version components numerically (no lexicographic ordering)."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,3}){0,2}", value):
        raise ValueError(f"invalid macOS version: {value!r}")
    parts = [int(part) for part in value.split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def check_version_floor(info, host=None, expected=None):
    """Check the declared floor, not runtime compatibility or installation."""
    if host is None and expected is None:
        return None
    declared = info.get("LSMinimumSystemVersion")
    if declared is None:
        raise ValueError("missing LSMinimumSystemVersion; cannot check compatibility")
    floor = macos_version(declared)
    if expected is not None and floor != macos_version(expected):
        raise ValueError(f"declared macOS minimum {declared} differs from reviewed floor {expected}")
    if host is not None:
        if macos_version(host) < floor:
            raise ValueError(f"macOS {host} is below this bundle's declared minimum {declared}; do not install")
        return f"macOS {host} meets declared minimum {declared}; runtime compatibility is not established."
    return f"Declared macOS minimum {declared} matches the reviewed floor; runtime compatibility is not established."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    parser.add_argument("--bundle-id", required=True, help="Exact ID from the reviewed packaging configuration")
    parser.add_argument("--host-macos", help="Version of the intended host, for a read-only minimum-version check")
    parser.add_argument("--expected-minimum-macos", help="Reviewed package deployment floor")
    args = parser.parse_args()

    def fail(reason):
        print(f"Package preflight failed: {reason}", file=sys.stderr)
        return 1

    try:
        app = args.app
        if app.name != APP or not app.is_dir() or app.is_symlink():
            return fail(f"expected a real {APP} directory")
        root = app.resolve(strict=True)
        contents = root / "Contents"
        with (contents / "Info.plist").open("rb") as stream:
            info = plistlib.load(stream)
        if info.get("CFBundleIdentifier") != args.bundle_id or OLD.search(args.bundle_id):
            return fail("bundle identity does not match the isolated packaging configuration")
        compatibility = check_version_floor(info, args.host_macos, args.expected_minimum_macos)
        executable = info.get("CFBundleExecutable")
        if not isinstance(executable, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", executable):
            return fail("invalid application executable name")
        binary = (contents / "MacOS" / executable).resolve(strict=True)
        if not binary.is_relative_to(root) or not binary.is_file():
            return fail("application executable missing or references a file outside the bundle")
        for path in sorted(contents.rglob("Info.plist")):
            target = path.resolve(strict=True)
            if not target.is_relative_to(root):
                return fail(f"external plist reference: {path.relative_to(root)}")
            with target.open("rb") as stream:
                bundle_id = plistlib.load(stream).get("CFBundleIdentifier", "")
            if not isinstance(bundle_id, str) or OLD.search(bundle_id):
                return fail(f"original or invalid identity in {path.relative_to(root)}")
    except (OSError, RuntimeError, AttributeError, ValueError, plistlib.InvalidFileException) as exc:
        return fail(str(exc))
    if compatibility is not None:
        print(compatibility)
    print("Bundle metadata preflight passed; signature and real installation still required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
