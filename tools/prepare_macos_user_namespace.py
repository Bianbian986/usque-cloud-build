#!/usr/bin/env python3
"""Separate the development edition's macOS client state, without migration."""
import argparse
import pathlib
import subprocess

PINNED = "f0358c5638929e7ad76565fcbdf3a38270498bda"
DATA = b"Library/Application Support/"
OLD_KEYCHAIN = b"io.github.georgexie2333.usque.identity"
NEW_KEYCHAIN = b"org.aetherlink.native.identity"
GUI = "apps/usque_gui/lib/services/desktop_engine_transport.dart"
VAULT = "crates/usque-platform/src/macos_keychain.rs"
FIXTURE = "crates/usque-engine/tests/macos_tun_exit.rs"
PLAN = {
    # The disposable integration test seeds only its synthetic credentials.
    FIXTURE: ((OLD_KEYCHAIN, NEW_KEYCHAIN, 1),),
    GUI: (
        (DATA + b"Usque/config.json", DATA + b"AetherLinkNative/config.json", 1),
        # Keep the directory component the same byte length for sockaddr_un.
        (b"Library/Caches/Usque/engine-", b"Library/Caches/ALink/engine-", 1),
    ),
    VAULT: (
        (DATA + b'Usque"', DATA + b'AetherLinkNative"', 1),
        (OLD_KEYCHAIN, NEW_KEYCHAIN, 2),
    ),
}


def prepare(root):
    head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if head != PINNED:
        raise ValueError("source is not the reviewed upstream commit")
    staged = []
    for relative, changes in PLAN.items():
        path = root / relative
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"unexpected source path: {relative}")
        updated = path.read_bytes()
        for original, replacement, count in changes:
            if updated.count(original) != count or replacement in updated:
                raise ValueError(f"namespace occurrence count changed in {relative}")
            updated = updated.replace(original, replacement)
        staged.append((path, updated))
    for path, updated in staged:
        path.write_bytes(updated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path)
    args = parser.parse_args()
    try:
        prepare(args.source.resolve())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print("Separated macOS GUI config, fallback socket and credential vault; no old data was copied.")
