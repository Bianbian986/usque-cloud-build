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

def require_host(architecture="x86_64"):
    if architecture not in ("x86_64", "arm64"):
        raise ValueError("unsupported native bundle architecture")
    if (platform.system() != "Darwin" or platform.machine() != architecture
            or os.getuid() == 0 or os.getenv("GITHUB_ACTIONS") != "true"
            or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or os.getenv("USQUE_DISPOSABLE_MAC") is not None):
        raise ValueError("ordinary hosted architecture-matched Mac package check only")


def audit_macho_minimums(app, required, architecture):
    """Record declared binary targets, not proof of runtime compatibility."""
    # Xcode otool on the actual ordinary app and embedded frameworks.
    # Report independent 12.x and 13.0 floor conflicts; never edit load commands.
    magic = {b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf",
             b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xce",
             b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca",
             b"\xca\xfe\xba\xbf", b"\xbf\xba\xfe\xca"}
    def minimums(raw):
        result = []
        command = None
        for line in raw.splitlines():
            fields = line.strip().split()
            if len(fields) < 2:
                continue
            if fields[0] == "cmd":
                command = fields[1]
            elif ((command == "LC_BUILD_VERSION" and fields[0] == "minos")
                  or (command == "LC_VERSION_MIN_MACOSX" and fields[0] == "version")):
                result.append(fields[1])
                command = None
        return result
    assert minimums("cmd LC_BUILD_VERSION\n minos 13.0\n sdk 26.0") == ["13.0"]
    assert minimums("cmd LC_VERSION_MIN_MACOSX\n version 12.0\n sdk 13.0") == ["12.0"]
    assert minimums("cmd LC_LOAD_DYLIB\n version 99.0") == []
    def version(value):
        components = tuple(int(part) for part in value.split("."))
        return (components + (0, 0, 0))[:3]
    rows = {}
    for binary in sorted(app.rglob("*")):
        if not binary.is_file() or binary.is_symlink():
            continue
        with binary.open("rb") as f:
            if f.read(4) not in magic:
                continue
        kind = subprocess.check_output(["/usr/bin/file", "-b", str(binary)], text=True)
        if "Mach-O" not in kind:
            continue
        relative = binary.relative_to(app).as_posix()
        output = subprocess.check_output(["/usr/bin/otool", "-arch", architecture, "-l", str(binary)],
                                         text=True, timeout=60)
        values = minimums(output)
        rows[relative] = values
        print("MACHO_MINIMUM", relative, ",".join(values) if values else "not declared", flush=True)
    if any(not rows.get(p) for p in required):
        raise ValueError("missing required Mach-O deployment target")
    higher13 = sorted(p for p, values in rows.items() if any(version(v) > (13, 0, 0) for v in values))
    higher12 = sorted(p for p, values in rows.items() if any(version(v) >= (13, 0, 0) for v in values))
    undeclared = sorted(p for p, values in rows.items() if not values)
    print("MACHO_MINIMUM_AUDIT", json.dumps({"total": len(rows), "above_13_0": higher13,
          "requires_13_or_later": higher12, "undeclared": undeclared}, sort_keys=True), flush=True)
    print("Static minimum-system audit only; macOS 12.x and 13.x runtime/API compatibility not established.", flush=True)
    if higher13:
        raise ValueError("embedded binary deployment target exceeds declared macOS 13.0")


def run(clone, architecture="x86_64"):
    require_host(architecture)
    target = {"x86_64": "x86_64-apple-darwin", "arm64": "aarch64-apple-darwin"}[architecture]
    if (clone.name != "upstream" or not clone.parent.name.startswith("native-combination-reconciled-")
            or subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=clone, text=True).strip() != PINNED):
        raise ValueError("not the pinned disposable extended candidate")
    sdk = Path(os.environ["RUNNER_TEMP"]) / "flutter"
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=sdk, text=True).strip() != FLUTTER:
        raise ValueError("unexpected Flutter revision")
    env = dict(os.environ, PATH=str(sdk / "bin") + os.pathsep + os.environ["PATH"],
               RUSTUP_TOOLCHAIN="1.97.1", MACOSX_DEPLOYMENT_TARGET="13.0")
    # Normal release binary without fixture features, preview or local root helper.
    subprocess.run(["cargo", "fetch", "--locked", "--target", target],
                   cwd=clone, env=env, check=True, timeout=900)
    subprocess.run(["flutter", "--suppress-analytics", "pub", "get", "--enforce-lockfile"],
                   cwd=clone / "apps/usque_gui", env=env, check=True, timeout=900)
    out = clone.parent / "native-bundle-check"
    subprocess.run([sys.executable, "tool/macos_package.py", "build", "--arch", architecture,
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
                       "--arch", architecture, "--app", str(app)], cwd=clone, text=True)
    rows = json.loads(inspect)
    by_path = {row["path"]: row for row in rows}
    for relative in required:
        if relative not in by_path or by_path[relative].get("architecture") != architecture:
            raise ValueError("missing exact native slice: " + relative)
    for relative in required[1:3]:
        if by_path[relative].get("test_tun_enabled") is not False:
            raise ValueError("missing or enabled embedded test flag: " + relative)
    subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(app)], check=True)
    signature = subprocess.run(["/usr/bin/codesign", "-dv", "--verbose=4", str(app)],
                               text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True).stdout
    if "Signature=adhoc" not in signature.splitlines():
        raise ValueError("expected ad-hoc CI signature, not Developer ID delivery")
    audit_macho_minimums(app, required, architecture)
    if list(out.glob("*.dmg")):
        raise ValueError("unexpected disk image")
    print(f"Exact combined ordinary {architecture} app built, isolated metadata and Mach-O helper flags verified, ad-hoc signature validated; no DMG, install, launch, credential, provider, runtime or release acceptance.", flush=True)
