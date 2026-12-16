#!/bin/bash
set -euo pipefail
test "$(uname -s)" = Darwin
test "$GITHUB_ACTIONS" = true
ovpn="$1"
test -x "$ovpn"
sudo -n true
openssl="$(brew --prefix openssl@3)/bin/openssl"
test -x "$openssl"
umask 077
d="$(mktemp -d "$RUNNER_TEMP/openvpn-loopback.XXXXXX")"
cleanup() {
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
cd "$d"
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
sudo -n "$ovpn" --config "$d/server.ovpn" --writepid "$d/server.pid" > server.log 2>&1 &
server_job=$!
for _ in $(seq 1 100); do
  if grep -q 'Initialization Sequence Completed' server.log; then break; fi
  kill -0 "$server_job" || break
  sleep .2
done
grep -q 'Initialization Sequence Completed' server.log
cat "$d/client.ovpn" | sudo -n "$ovpn" --config /dev/stdin --writepid "$d/client.pid" > client.log 2>&1 &
client_job=$!
for _ in $(seq 1 100); do
  if grep -q 'Initialization Sequence Completed' client.log; then break; fi
  kill -0 "$client_job" || break
  sleep .2
done
grep -q 'Initialization Sequence Completed' client.log
client_tun="$(sed -nE 's/.*Opened utun device (utun[0-9]+).*/\1/p' client.log | tail -1)"
test -n "$client_tun"
/sbin/ifconfig "$client_tun" >/dev/null
test "$route_before" = "$(route_identity)"
cleanup
wait "$client_job" || true
wait "$server_job" || true
for _ in $(seq 1 50); do
  if ! /sbin/ifconfig "$client_tun" >/dev/null 2>&1; then break; fi
  sleep .1
done
if /sbin/ifconfig "$client_tun" >/dev/null 2>&1; then exit 1; fi
test "$route_before" = "$(route_identity)"
echo "OpenVPN TLS handshake over loopback, stdin config, and utun cleanup succeeded. Default route unchanged."
