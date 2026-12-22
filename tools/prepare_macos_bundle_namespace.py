#!/usr/bin/env python3
"""Separate reviewed native bundle surfaces in a disposable upstream tree.

This is not a release gate by itself: Xcode extension entitlements, updater feeds,
and runtime coexistence still require separate verification.
"""
import argparse
import pathlib
import subprocess

PINNED = "f0358c5638929e7ad76565fcbdf3a38270498bda"
OLD_ID = b"io.github.georgexie2333.usque"
NEW_ID = b"org.aetherlink.native"
OLD_APP = b"Usque.app"
NEW_APP = b"AetherLinkNative.app"
PLAN = {
    "apps/usque_gui/macos/Runner/Configs/AppInfo.xcconfig": (
        (OLD_ID, NEW_ID, 1),
        (b"PRODUCT_NAME = Usque", b"PRODUCT_NAME = AetherLinkNative", 1),
    ),
    "apps/usque_gui/macos/NetworkExtensions/Shared/Identity.swift": (
        (OLD_ID, NEW_ID, 2),
    ),
    "apps/usque_gui/macos/Runner.xcodeproj/project.pbxproj": (
        (OLD_ID, NEW_ID, 3),
        (b"usque.app", NEW_APP, 7),
        (b"/$(BUNDLE_EXECUTABLE_FOLDER_PATH)/usque",
         b"/$(BUNDLE_EXECUTABLE_FOLDER_PATH)/AetherLinkNative", 3),
    ),
    "apps/usque_gui/macos/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme": (
        (b"usque.app", NEW_APP, 5),
    ),
    "tool/macos_package.py": (
        (OLD_ID, NEW_ID, 1),
        (OLD_APP, NEW_APP, 4),
        # required_files() checked the original GUI executable even after
        # the Xcode PRODUCT_NAME was changed. Preserve the integrity gate
        # with the exact isolated executable and report specific missing paths.
        (b'"MacOS/Usque"', b'"MacOS/AetherLinkNative"', 1),
        (
            b'    if not all(path.is_file() for path in required):\n'
            b'        raise ValueError("macOS development bundle is incomplete")',
            b'    missing = [str(path.relative_to(app)) for path in required if not path.is_file()]\n'
            b'    if missing:\n'
            b'        raise ValueError("macOS development bundle is incomplete: " + ", ".join(missing))',
            1,
        ),
        (
            b'    if info.get("CFBundleIdentifier") != IDENTIFIER or info.get("LSMinimumSystemVersion") != "13.0":',
            b'    if info.get("CFBundleExecutable") != "AetherLinkNative":\n'
            b'        raise ValueError("Unexpected isolated application executable")\n'
            b'    if info.get("CFBundleIdentifier") != IDENTIFIER or info.get("LSMinimumSystemVersion") != "13.0":',
            1,
        ),
    ),
    "tool/macos-maintenance/Maintenance.swift": (
        (OLD_ID, NEW_ID, 1), (OLD_APP, NEW_APP, 3),
        (b".usque-update", b".aetherlink-native-update", 1),
    ),
}


def prepare(root):
    head = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if head != PINNED:
        raise ValueError("source is not the reviewed upstream commit")

    # Validate every input and replacement before writing any file.
    changes = []
    for relative, edits in PLAN.items():
        path = root / relative
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"unexpected source path: {relative}")
        updated = path.read_bytes()
        for before, after, count in edits:
            if updated.count(before) != count or after in updated:
                raise ValueError(f"bundle namespace occurrence count changed in {relative}")
            updated = updated.replace(before, after)
        if relative.endswith(".py"):
            compile(updated, relative, "exec")
        changes.append((path, updated))
    for path, updated in changes:
        path.write_bytes(updated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path)
    args = parser.parse_args()
    try:
        prepare(args.source.resolve())
    except (OSError, ValueError, SyntaxError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print("Prepared separate native bundle name and ID on the reviewed surfaces.")
