#!/usr/bin/env python3
"""Ordinary package isolation check on the same disposable combined source tree."""
import json
import os
from pathlib import Path
import platform
import plistlib
import subprocess
import sys

PINNED = "f0358c5638929e7ad76565fcbdf3a38270498bda"
ROOT = Path(__file__).resolve().parents[1]
FLUTTER = "84fc5cbb223bc12f83d65b647ff8a56caf779ffd"

def require_host():
    if (platform.system() != "Darwin" or platform.machine() != "x86_64"
            or os.getuid() == 0 or os.getenv("GITHUB_ACTIONS") != "true"
            or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("USQUE_DISPOSABLE_MAC") is not None):
        raise ValueError("ordinary hosted Intel Mac package check only")

def run(clone):
    require_host()
    if (clone.name != "upstream" or not clone.parent.name.startswith("native-combination-reconciled-")
            or subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=clone, text=True).strip() != PINNED):
        raise ValueError("not the pinned disposable extended candidate")
    sdk = Path(os.environ["RUNNER_TEMP"]) / "flutter"
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=sdk, text=True).strip() != FLUTTER:
        raise ValueError("unexpected Flutter revision")
    env = dict(os.environ, PATH=str(sdk / "bin") + os.pathsep + os.environ["PATH"],
               RUSTUP_TOOLCHAIN="1.97.1", MACOSX_DEPLOYMENT_TARGET="13.0")
    # Normal release binary without fixture features, preview or local root helper.
    subprocess.run(["cargo", "fetch", "--locked", "--target", "x86_64-apple-darwin"],
                   cwd=clone, env=env, check=True, timeout=900)
    subprocess.run(["flutter", "--suppress-analytics", "pub", "get", "--enforce-lockfile"],
                   cwd=clone / "apps/usque_gui", env=env, check=True, timeout=900)
    out = clone.parent / "native-bundle-check"
    subprocess.run([sys.executable, "tool/macos_package.py", "build", "--arch", "x86_64",
                    "--no-dmg", "--output", str(out)], cwd=clone, env=env, check=True, timeout=2400)
    app = out / "AetherLinkNative.app"
    subprocess.run([sys.executable, str(ROOT / "tools/check_macos_app_artifact.py"), str(app),
                    "--bundle-id", "org.aetherlink.native", "--expected-minimum-macos", "13.0"],
                   check=True)
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    if (info.get("CFBundleExecutable") != "AetherLinkNative"
            or info.get("CFBundleDisplayName") != "AetherLink Native"
            or info.get("UsqueTestTunEnabled") is not False):
        raise ValueError("unexpected bundle identity or fixture TUN flag")
    required = ("Contents/MacOS/AetherLinkNative", "Contents/MacOS/usque-engine",
                "Contents/Helpers/usque-agent", "Contents/Helpers/usque-agent-maintenance")
    for relative in required:
        binary = app / relative
        if (not binary.is_file() or binary.is_symlink() or not os.access(binary, os.X_OK)
                or not binary.resolve(strict=True).is_relative_to(app.resolve(strict=True))):
            raise ValueError("missing or non-isolated executable: " + relative)
    inspect = subprocess.check_output([sys.executable, "tool/macos_package.py", "inspect",
                       "--arch", "x86_64", "--app", str(app)], cwd=clone, text=True)
    rows = json.loads(inspect)
    by_path = {row["path"]: row for row in rows}
    for relative in required:
        if relative not in by_path or by_path[relative].get("architecture") != "x86_64":
            raise ValueError("missing exact Intel slice: " + relative)
    for relative in required[1:3]:
        if by_path[relative].get("test_tun_enabled") is not False:
            raise ValueError("missing or enabled embedded test flag: " + relative)
    subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(app)], check=True)
    signature = subprocess.run(["/usr/bin/codesign", "-dv", "--verbose=4", str(app)],
                               text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True).stdout
    if "Signature=adhoc" not in signature.splitlines():
        raise ValueError("expected ad-hoc CI signature, not Developer ID delivery")
    if list(out.glob("*.dmg")):
        raise ValueError("unexpected disk image")
    print("Exact combined ordinary Intel app built, isolated metadata and Mach-O helper flags verified, ad-hoc signature validated; no DMG, install, launch, credential, provider, ARM or release acceptance.", flush=True)
