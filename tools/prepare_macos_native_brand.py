#!/usr/bin/env python3
"""Prepare isolated Mac identity on the pinned upstream checkout only."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import zlib

PINNED = "f0358c5638929e7ad76565fcbdf3a38270498bda"
GUI = "apps/usque_gui/"
ICON = GUI + "macos/Runner/Assets.xcassets/AppIcon.appiconset/"
ART = "assets/branding/aetherlink-native.png"

# Rounded-square blue/teal badge, with the two strokes of a connected A and
# a small mint junction. Original artwork, no external assets or dependencies.
def pixel(x, y):
    dx = max(abs(x - .5) - .29, 0)
    dy = max(abs(y - .5) - .29, 0)
    if dx*dx + dy*dy > .185**2:
        return (0, 0, 0, 0)
    t = min(1, max(0, .65*y + .35*x))
    c = tuple(round(a+(b-a)*t) for a,b in zip((14,53,105),(20,126,147)))
    def near(ax, ay, bx, by, radius):
        vx, vy = bx-ax, by-ay
        u = min(1,max(0,((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy)))
        return (x-ax-u*vx)**2+(y-ay-u*vy)**2 <= radius**2
    if near(.28,.72,.50,.28,.052) or near(.50,.28,.72,.72,.052):
        c = (241,249,255)
    if near(.36,.57,.64,.57,.045):
        c = (113,235,216)
    if (x-.50)**2+(y-.28)**2 < .032**2:
        c = (113,235,216)
    return (*c,255)

def png(size):
    # 2x supersampling keeps the mark legible at small Dock sizes; 1024px
    # has sufficient native resolution without expensive supersampling.
    offsets = ((.25,.25),(.75,.25),(.25,.75),(.75,.75)) if size <= 256 else ((.5,.5),)
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            samples = [pixel((x+a)/size,(y+b)/size) for a,b in offsets]
            alpha = sum(p[3] for p in samples)
            if alpha:
                rows.extend(round(sum(p[i]*p[3] for p in samples)/alpha) for i in range(3))
                rows.append(round(alpha/len(samples)))
            else:
                rows.extend((0,0,0,0))
    def chunk(tag, data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">2I5B",size,size,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b"")

EDITS = {
    "pubspec.yaml": [
        ("    - assets/branding/usque-ui-icon-dark.png\n", "    - assets/branding/usque-ui-icon-dark.png\n    - "+ART+"\n"),
    ],
    "lib/widgets/usque_logo.dart": [
        ("import 'package:flutter/material.dart';", "import 'package:flutter/foundation.dart';\nimport 'package:flutter/material.dart';\n\nString get nativeBrandName => defaultTargetPlatform == TargetPlatform.macOS\n    ? 'AetherLink Native' : 'Usque';"),
        ("      brightness == Brightness.dark ? darkAsset : lightAsset;", "      defaultTargetPlatform == TargetPlatform.macOS\n          ? '"+ART+"'\n          : brightness == Brightness.dark ? darkAsset : lightAsset;"),
    ],
    "lib/core/app_strings.dart": [
        ("  String get(String key, {TargetPlatform? platform}) {\n    final text = _raw(key);", "  String get(String key, {TargetPlatform? platform}) {\n    if (key == 'app_name' && (platform ?? defaultTargetPlatform) == TargetPlatform.macOS) {\n      return 'AetherLink Native';\n    }\n    final text = _raw(key);"),
    ],
    "lib/app.dart": [
        ("import 'widgets/window_titlebar.dart';", "import 'widgets/window_titlebar.dart';\nimport 'widgets/usque_logo.dart';"),
        ("title: 'Usque',", "title: nativeBrandName,"),
    ],
    "lib/screens/shell_screen.dart": [
        ("                'Usque',\n", "                nativeBrandName,\n"),
    ],
    "lib/screens/onboarding_screen.dart": [
        ("                                'Usque',\n", "                                nativeBrandName,\n"),
    ],
    "lib/widgets/window_titlebar.dart": [
        ("strings.get('app_name'),", "macOS ? nativeBrandName : strings.get('app_name'),"),
    ],
    "macos/Runner/Info.plist": [
        ("\t<key>CFBundleName</key>", "\t<key>CFBundleDisplayName</key>\n\t<string>AetherLink Native</string>\n\t<key>CFBundleName</key>"),
    ],
}

TEST = """import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:usque/widgets/usque_logo.dart';

void main() {
  testWidgets('native badge and name match platform identity', (tester) async {
    final mac = ThemeData().platform == TargetPlatform.macOS;
    // The platform variant configures defaultTargetPlatform.
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: const UsqueLogo(size: 32))));
    final asset = tester.widget<Image>(find.byType(Image)).image as AssetImage;
    if (mac) {
      expect(nativeBrandName, 'AetherLink Native');
      expect(asset.assetName, 'assets/branding/aetherlink-native.png');
      expect(UsqueLogo.assetFor(Brightness.dark), asset.assetName);
    } else {
      expect(nativeBrandName, 'Usque');
      expect(asset.assetName, UsqueLogo.lightAsset);
      expect(UsqueLogo.assetFor(Brightness.dark), UsqueLogo.darkAsset);
    }
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
  }, variant: const TargetPlatformVariant({TargetPlatform.macOS, TargetPlatform.windows}));
}
"""

def run(root):
    if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!=PINNED:
        raise ValueError("not the reviewed upstream commit")
    changes={}
    for relative, edits in EDITS.items():
        path=root/GUI/relative
        if not path.is_file() or path.is_symlink():
            raise ValueError("unexpected path "+relative)
        data=path.read_text()
        for before,after in edits:
            if data.count(before)!=1 or after in data:
                raise ValueError("unexpected identity anchor "+relative)
            data=data.replace(before, after)
        changes[path]=data.encode()
    catalog=json.loads((root/ICON/"Contents.json").read_text())
    expected={f'app_icon_{s}.png':s for s in (16,32,64,128,256,512,1024)}
    actual={item["filename"]:int(item["size"].split("x")[0])*int(item["scale"][0]) for item in catalog["images"]}
    if actual!=expected: raise ValueError("unexpected macOS icon catalog")
    for filename,size in expected.items():
        path=root/ICON/filename
        if not path.is_file() or path.is_symlink(): raise ValueError("missing icon "+filename)
        changes[path]=png(size)
    art=root/GUI/ART
    test=root/GUI/"test/native_macos_brand_test.dart"
    for path in (art,test):
        if path.exists() or path.is_symlink(): raise ValueError("identity already prepared")
    changes[art]=changes[root/ICON/"app_icon_256.png"]
    changes[test]=TEST.encode()
    for path,data in changes.items(): path.write_bytes(data)
    for path in [art,*[root/ICON/name for name in expected]]:
        print(path.relative_to(root), hashlib.sha256(path.read_bytes()).hexdigest())

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    args=parser.parse_args()
    run(args.root.resolve())
