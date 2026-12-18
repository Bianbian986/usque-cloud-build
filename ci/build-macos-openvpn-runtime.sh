#!/bin/bash
# Build an arm64 test runtime from pinned upstream release archives.
# Keep third-party libraries static: the installed helper must not load from Homebrew.
set -euo pipefail
test "$(uname -s)" = Darwin
test "$(uname -m)" = arm64
test "${GITHUB_ACTIONS:-}" = true
if [[ $# != 1 || "$1" != "$RUNNER_TEMP/"* ]]; then
  echo "Usage: $0 <new output directory under RUNNER_TEMP>" >&2
  exit 2
fi
out="$1"
mkdir "$out"
src="$(mktemp -d "$RUNNER_TEMP/openvpn-build.XXXXXX")"
trap 'rm -rf "$src"' EXIT
cd "$src"

fetch() {
  local url="$1" name="$2" digest="$3"
  [[ "$digest" =~ ^[a-f0-9]{64}$ ]] || { echo "Invalid upstream digest for $name" >&2; exit 2; }
  curl --proto '=https' --proto-redir '=https' --tlsv1.2 --fail --silent \
    --show-error --location --retry 2 -o "$name" "$url"
  printf '%s  %s\n' "$digest" "$name" | /usr/bin/shasum -a 256 -c -
  /usr/bin/tar -xzf "$name"
}

fetch https://github.com/openssl/openssl/releases/download/openssl-3.5.10/openssl-3.5.10.tar.gz \
  openssl-3.5.10.tar.gz 809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03
fetch https://github.com/OpenVPN/openvpn/releases/download/v2.7.10/openvpn-2.7.10.tar.gz \
  openvpn-2.7.10.tar.gz 0584613ade97a5ab67bf3e7b99feaaf6a70d50f8a2600a66cc32ed2458d64d63

export CC="$(xcrun -f clang)" MACOSX_DEPLOYMENT_TARGET=13.0
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
test -d "$SDKROOT/usr/include"
jobs="$(sysctl -n hw.logicalcpu)"
prefix="$src/ssl"
(
  cd openssl-3.5.10
  CFLAGS="-O2 -isysroot $SDKROOT" LDFLAGS="-isysroot $SDKROOT" /usr/bin/perl ./Configure darwin64-arm64-cc no-shared no-module no-tests \
    --prefix="$prefix" --openssldir=/etc/ssl --libdir=lib
  /usr/bin/make -j "$jobs" >/dev/null
  /usr/bin/make install_sw >/dev/null
)
test -s "$prefix/lib/libssl.a"
test -s "$prefix/lib/libcrypto.a"
(
  cd openvpn-2.7.10
  OPENSSL_CFLAGS="-I$prefix/include" \
    OPENSSL_LIBS="$prefix/lib/libssl.a $prefix/lib/libcrypto.a" \
    CFLAGS="-O2 -isysroot $SDKROOT" LDFLAGS="-isysroot $SDKROOT" \
    ./configure --with-crypto-library=openssl --disable-lzo --disable-lz4 \
      --disable-dco --disable-plugins --disable-plugin-auth-pam --disable-plugin-down-root \
      --disable-pkcs11 --disable-management --disable-unit-tests --disable-dns-updown-by-default
  /usr/bin/make -j "$jobs" >/dev/null
  /usr/bin/install -m 0755 src/openvpn/openvpn "$out/openvpn"
  /usr/bin/install -m 0644 COPYING "$out/OpenVPN-COPYING.txt"
)
install -m 0644 openssl-3.5.10/LICENSE.txt "$out/OpenSSL-LICENSE.txt"

xcrun lipo "$out/openvpn" -verify_arch arm64
deps="$(xcrun otool -L "$out/openvpn")"
printf '%s\n' "$deps"
# Allow only absolute Apple system libraries. Reject @rpath, @loader_path,
# Homebrew/user libraries, malformed output, and an empty dependency list.
printf '%s\n' "$deps" | awk '
  NR == 1 { next }
  NF && $1 !~ /^\/usr\/lib\// && $1 !~ /^\/System\/Library\/Frameworks\// { exit 1 }
  NF { count++ }
  END { if (!count) exit 1 }'
/usr/bin/codesign --force --sign - "$out/openvpn"
/usr/bin/codesign --verify --strict "$out/openvpn"
version="$("$out/openvpn" --version)"
printf '%s\n' "$version"
grep -q '^OpenVPN 2\.7\.10 ' <<<"$version"
grep -q 'OpenSSL 3\.5\.10 ' <<<"$version"
(cd "$out"; /usr/bin/shasum -a 256 openvpn >SHA256SUMS.txt)
