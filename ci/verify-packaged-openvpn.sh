#!/bin/bash
# Test the installed-runtime gate in an ephemeral macOS CI machine.
# Uses local authenticated API, not a VPN account or the machine's network routes.
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
test "$(uname -m)" = arm64
test "$#" = 1
helpers="$1/Contents/Helpers"
test -x "$helpers/guardian"
test -x "$helpers/openvpn"
base='/Library/Application Support/AetherLink'
# Never touch an existing installation, including a dangling symlink.
test ! -e "$base" && test ! -L "$base"
state="$(mktemp -d "$RUNNER_TEMP/aether-guard-verify.XXXXXX")"
state="$state/service"
pid=
created_base=0
cleanup() {
  if test -n "$pid"; then sudo -n /bin/kill -TERM "$pid" 2>/dev/null || true; fi
  if test "$created_base" = 1; then sudo -n /bin/rm -rf -- "$base"; fi
  sudo -n /bin/rm -rf -- "${state%/*}"
}
trap cleanup EXIT
sudo -n /bin/mkdir -m 0755 "$base"
created_base=1
sudo -n /bin/mkdir -m 0755 "$base/bin"
sudo -n /usr/bin/install -o root -g wheel -m 0755 "$helpers/openvpn" "$base/bin/openvpn"
sudo -n /usr/bin/codesign --verify --strict "$base/bin/openvpn"
test "$(shasum -a 256 "$helpers/openvpn" | awk '{print $1}')" = "$(shasum -a 256 "$base/bin/openvpn" | awk '{print $1}')"
routes() { /sbin/route -n get -inet default | awk '/gateway:|interface:/{print $2}'; }
before="$(routes)"
test -n "$before"
capability() {
  local expected="$1" addr token
  for _ in $(seq 1 80); do
    if sudo -n /bin/test -s "$state/api-addr"; then break; fi
    /bin/sleep .2
  done
  addr="$(sudo -n /bin/cat "$state/api-addr")"
  token="$(sudo -n /bin/cat "$state/api-token")"
  [[ "$addr" =~ ^127\.0\.0\.1:[0-9]+$ && "$token" =~ ^[a-f0-9]{64}$ ]]
  /usr/bin/curl --noproxy '*' --fail --silent --max-time 5 \
    -H "Authorization: Bearer $token" "http://$addr/v1/openvpn/capability" |
    jq -e --argjson expected "$expected" '.enabled == $expected'
  /usr/bin/curl --noproxy '*' --fail --silent --max-time 5 \
    -H "Authorization: Bearer $token" -X POST "http://$addr/v1/shutdown" >/dev/null || true
}
once() {
  local expected="$1"
  sudo -n /bin/sh -c 'echo "$$" > "$1"; exec "$2" serve -state-dir "$3"' \
    sh "${state%/*}/pid" "$helpers/guardian" "$state" >"${state%/*}/daemon.log" 2>&1 &
  local job="$!"
  for _ in $(seq 1 60); do
    if test -s "${state%/*}/pid"; then break; fi
    /bin/sleep .1
  done
  pid="$(cat "${state%/*}/pid")"
  [[ "$pid" =~ ^[0-9]+$ ]]
  capability "$expected"
  wait "$job"
  pid=
  sudo -n /bin/rm -f "${state%/*}/pid"
}
once true
# Removing a pinned helper must disable only OpenVPN and leave Guardian available.
sudo -n /bin/mv "$base/bin/openvpn" "$base/bin/openvpn.not-installed"
once false
test "$(routes)" = "$before"
echo "Verified installed Mac helper digest, fail-closed capability, and no default-route change."
