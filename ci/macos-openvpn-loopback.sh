#!/bin/bash
set -euo pipefail
test "$(uname -s)" = Darwin
test "$GITHUB_ACTIONS" = true
ovpn="$1"
mode="${2:-modern}"
case "$mode" in
  modern) cipher=AES-128-GCM; auth=SHA256;;
  vpngate) cipher=AES-128-CBC; auth=SHA1;;
  *) exit 2;;
esac
test -x "$ovpn"
sudo -n true
openssl="$(brew --prefix openssl@3)/bin/openssl"
test -x "$openssl"
umask 077
d="$(mktemp -d "$RUNNER_TEMP/openvpn-loopback.XXXXXX")"
probe_ip=198.18.142.17
probe_route_installed=0
capture_pid=
cleanup() {
  if test -n "$capture_pid"; then
    sudo -n /bin/kill -TERM "$capture_pid" 2>/dev/null || true
    capture_pid=
  fi
  if test "$probe_route_installed" = 1; then
    sudo -n /sbin/route -n delete -inet -host "$probe_ip" -interface "$client_tun" >/dev/null 2>&1 || true
    probe_route_installed=0
  fi
  for side in client server; do
    if test -s "$d/$side.pid"; then
      pid="$(sudo -n /bin/cat "$d/$side.pid" 2>/dev/null || true)"
      if [[ "$pid" =~ ^[0-9]+$ ]]; then sudo -n /bin/kill -TERM "$pid" 2>/dev/null || true; fi
    fi
  done
}
finish() {
  code=$?
  if test "$code" != 0; then
    for side in client server; do if test -f "$d/$side.log"; then tail -n 25 "$d/$side.log"; fi; done
  fi
  cleanup
  rm -rf "$d"
}
trap finish EXIT
src="$(cd "$(dirname "$0")" && pwd)"
cd "$d"
xcrun clang -Wall -Wextra -Werror "$src/macos-openvpn-utun-owner.c" -o "$d/utun-owner"
if sudo -n "$d/utun-owner" "$$"; then
  echo "Found an unexpected utun on the test shell"
  exit 1
fi
route_identity() { /sbin/route -n get -inet default | awk '/gateway:|interface:/{print $2}'; }
route_before="$(route_identity)"
test -n "$route_before"
cat > ca.cnf <<'CONF'
[req]
distinguished_name = dn
prompt = no
x509_extensions = ca_ext
[dn]
CN = AetherLink-CI-Only
[ca_ext]
basicConstraints = critical,CA:TRUE,pathlen:0
keyUsage = critical,keyCertSign,cRLSign
subjectKeyIdentifier = hash
CONF
"$openssl" req -x509 -newkey rsa:2048 -nodes -days 1 -keyout ca.key -out ca.crt -config ca.cnf
for role in server client; do
  "$openssl" req -new -newkey rsa:2048 -nodes -keyout "$role.key" -out "$role.csr" -subj "/CN=$role" >/dev/null 2>&1
  printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=%sAuth\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid:always\n' "$role" > "$role.ext"
  "$openssl" x509 -req -in "$role.csr" -CA ca.crt -CAkey ca.key -CAcreateserial -days 1 -out "$role.crt" -extfile "$role.ext" >/dev/null 2>&1
  "$openssl" verify -x509_strict -purpose "ssl$role" -CAfile ca.crt "$role.crt"
  cat > "$role.ovpn" <<'CONF'
dev tun
proto udp4
script-security 0
route-noexec
ifconfig-noexec
tls-version-min 1.2
allow-compression no
suppress-timestamps
verb 3
CONF
  printf 'ca "%s/ca.crt"\n' "$d" >> "$role.ovpn"
  for item in cert key; do
    file="$role.crt"; if test "$item" = key; then file="$role.key"; fi
    { printf '<%s>\n' "$item"; cat "$file"; printf '</%s>\n' "$item"; } >> "$role.ovpn"
  done
done
cat >> server.ovpn <<'CONF'
local 127.0.0.1
port 34587
topology subnet
server 10.247.142.0 255.255.255.0
dh none
remote-cert-tls client
verify-x509-name client name
CONF
cat >> client.ovpn <<'CONF'
client
nobind
remote 127.0.0.1 34587
remote-cert-tls server
verify-x509-name server name
connect-retry 1 1
connect-retry-max 3
CONF
"$ovpn" --genkey secret "$d/tls-auth.key"
for role in server client; do
  printf 'data-ciphers %s\nauth %s\n' "$cipher" "$auth" >> "$role.ovpn"
  if test "$mode" = vpngate; then
    printf 'data-ciphers-fallback AES-128-CBC\n' >> "$role.ovpn"
    continue
  fi
  direction=0; if test "$role" = client; then direction=1; fi
  { printf 'key-direction %s\n<tls-auth>\n' "$direction"; cat "$d/tls-auth.key"; printf '</tls-auth>\n'; } >> "$role.ovpn"
done
sudo -n "$ovpn" --config "$d/server.ovpn" --writepid "$d/server.pid" > server.log 2>&1 &
server_job=$!
for _ in $(seq 1 100); do
  if grep -q 'Initialization Sequence Completed' server.log; then break; fi
  sleep .2
done
grep -q 'Initialization Sequence Completed' server.log
cat "$d/client.ovpn" | sudo -n "$ovpn" --config /dev/stdin --writepid "$d/client.pid" > client.log 2>&1 &
client_job=$!
for _ in $(seq 1 100); do
  if grep -q 'Initialization Sequence Completed' client.log; then break; fi
  sleep .2
done
grep -q 'Initialization Sequence Completed' client.log
grep -Fq "Data Channel: cipher '$cipher'" client.log
echo "Verified negotiated cipher: $cipher"
client_pid="$(sudo -n /bin/cat "$d/client.pid")"
server_pid="$(sudo -n /bin/cat "$d/server.pid")"
client_tun="$(sudo -n "$d/utun-owner" "$client_pid")"
server_tun="$(sudo -n "$d/utun-owner" "$server_pid")"
test "$client_tun" = "$(sed -nE 's/.*Opened utun device (utun[0-9]+).*/\1/p' client.log | tail -1)"
test "$server_tun" = "$(sed -nE 's/.*Opened utun device (utun[0-9]+).*/\1/p' server.log | tail -1)"
/sbin/ifconfig "$client_tun" >/dev/null
test "$route_before" = "$(route_identity)"
# Install only a synthetic /32 on this ephemeral runner, never a default route.
# Observe the ICMP request on the peer's utun, not on the sender, so a green
# test proves payload forwarding and not merely an installed route.
[[ "$server_tun" =~ ^utun[0-9]+$ && "$client_tun" =~ ^utun[0-9]+$ ]]
test "$server_tun" != "$client_tun"
route_probe() { /sbin/route -n get -inet "$probe_ip" 2>/dev/null | awk '/gateway:|interface:/{print $2}'; }
probe_before="$(route_probe)"
sudo -n /sbin/ifconfig "$client_tun" inet 10.247.142.2 10.247.142.253 netmask 255.255.255.255 up
sudo -n /sbin/ifconfig "$server_tun" inet 10.247.142.1 10.247.142.254 netmask 255.255.255.255 up
sudo -n /sbin/route -n add -inet -host "$probe_ip" -interface "$client_tun"
probe_route_installed=1
test "$(/sbin/route -n get -inet "$probe_ip" | awk '/interface:/{print $2}')" = "$client_tun"
# Capture only the CI fixture packet and stop after one match.
sudo -n /bin/sh -c 'echo "$$" > "$1"; exec /usr/sbin/tcpdump -n -i "$2" -c 1 -l "icmp and src host 10.247.142.2 and dst host $3"' \
  sh "$d/capture.pid" "$server_tun" "$probe_ip" > payload.log 2>&1 &
capture_job=$!
for _ in $(seq 1 25); do
  if test -s "$d/capture.pid" && grep -q 'listening on' payload.log; then break; fi
  sleep .2
done
if test -s "$d/capture.pid"; then
  pid="$(sudo -n /bin/cat "$d/capture.pid")"
  if [[ "$pid" =~ ^[0-9]+$ ]]; then capture_pid="$pid"; fi
fi
test -n "$capture_pid"
grep -q 'listening on' payload.log
/sbin/ping -S 10.247.142.2 -c 1 -t 2 "$probe_ip" >/dev/null 2>&1 || true
for _ in $(seq 1 20); do
  if grep -q 'ICMP echo request' payload.log; then break; fi
  sleep .1
done
grep 'ICMP echo request' payload.log
wait "$capture_job"
capture_pid=
sudo -n /sbin/route -n delete -inet -host "$probe_ip" -interface "$client_tun"
probe_route_installed=0
test "$probe_before" = "$(route_probe)"
cleanup
wait "$client_job" || true
wait "$server_job" || true
if sudo -n "$d/utun-owner" "$client_pid" || sudo -n "$d/utun-owner" "$server_pid"; then
  echo "A closed OpenVPN fixture process still appears to own a utun"
  exit 1
fi
for _ in $(seq 1 50); do
  if ! /sbin/ifconfig "$client_tun" >/dev/null 2>&1; then break; fi
  sleep .1
done
if /sbin/ifconfig "$client_tun" >/dev/null 2>&1; then exit 1; fi
test "$route_before" = "$(route_identity)"
echo "OpenVPN forwarded a fixture packet across both kernel-attested utun interfaces, removed its test route, and closed the tunnel. Default route unchanged."
