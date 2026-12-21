#!/usr/bin/env python3
"""Read-only preflight for a built native macOS application before installation."""
import argparse
from pathlib import Path
import plistlib
import re
import sys

APP = "AetherLinkNative.app"
OLD = re.compile(r"io\.github\.georgexie2333\.usque(?:\b|\.)|\bcom\.usque\.agent\b", re.I)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    parser.add_argument("--bundle-id", required=True, help="Exact ID from the reviewed packaging configuration")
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
    print("Bundle metadata preflight passed; signature and real installation still required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
