from pathlib import Path
import sys,json,subprocess
r=Path(__file__).resolve().parent
repo=r.parents[1]
sys.path.insert(0,str(repo/"tools"))
import check_native_combination_extended as e
from check_native_combination_plan import validate,checked_file
root=repo/"upstream"
patches,prepare=validate(repo,json.loads((repo/"docs/native-combination-test-plan.json").read_text()))
extra_openvpn=[checked_file(repo,"patches/"+n,sha) for n,sha in e.OPENVPN_PENDING]
extra_route64=[checked_file(repo,"patches/"+n,sha) for n,sha in e.ROUTE64_PENDING]
quiet=checked_file(repo,"patches/"+e.ROUTE64_QUIET_CORRECTION[0],e.ROUTE64_QUIET_CORRECTION[1])
def apply(p):
    print("CHECK+APPLY",p.name,flush=True)
    subprocess.run(["git","apply","--check",str(p)],cwd=root,check=True)
    subprocess.run(["git","apply",str(p)],cwd=root,check=True)
def replace(p,a,b):
    s=p.read_bytes()
    if s.count(a)!=1:raise ValueError(f"anchor changed {p}")
    p.write_bytes(s.replace(a,b,1))
target=root/e.SOURCE
suffix=e.exact_suffix(patches)
for patch in patches:
    if patch.name==e.REMOVE_BEFORE:
        s=target.read_bytes()
        assert s.endswith(suffix) and s.count(suffix)==1
        target.write_bytes(s[:-len(suffix)])
    apply(patch)
    if patch.name==e.RESTORE_AFTER:
        socket=root/"crates/usque-engine/src/macos_socket.rs"
        route=b"let completion = if matches!(purpose, p::MacosSocketPurpose::OpenVpnEndpoint | p::MacosSocketPurpose::Route64Outer) {"
        old=b"let completion = if purpose == p::MacosSocketPurpose::OpenVpnEndpoint {"
        owned=b"let completion = if purpose == p::MacosSocketPurpose::OpenVpnEndpoint && completion.is_none() {"
        combined=b"let completion = if matches!(purpose, p::MacosSocketPurpose::OpenVpnEndpoint | p::MacosSocketPurpose::Route64Outer) && completion.is_none() {"
        replace(socket,route,old)
        for p in extra_openvpn:apply(p)
        replace(socket,owned,combined)
        data=target.read_bytes();assert suffix not in data and data.endswith(b"\n")
        target.write_bytes(data+suffix)
        for p in extra_route64:apply(p)
        apply(quiet)
nested=(b"    let protector = std::sync::Arc::new(crate::macos_socket::MacSocketProtector::new(\n"
b"        client.clone(), fence.clone(), &network, vec![], None,\n" b"    ).unwrap());\n")
single=(b"    let protector = crate::macos_socket::MacSocketProtector::new(\n"
b"        client.clone(), fence.clone(), &network, vec![], None,\n" b"    ).unwrap();\n")
replace(root/e.SOURCE,nested,single)
print("EXACT 72+19+1 stack rebuilt; test-only reconciliation exact",flush=True)
apply(repo/"patches/agent-authority-dispatch-exact92-combined.patch")
apply(r/"engine-process-exit-lease-candidate.patch")
for script in prepare:
    subprocess.run([sys.executable,str(script),str(root)],check=True)
import hashlib,shutil
pins = {
    "crates/usque-engine/src/main.rs": "b295c62a27f55d9ebbe33e83fba98fbad69a37966881f73560e4fb603c16d050",
    "crates/usque-engine/src/macos_ipc.rs": "c71b086ab4654086fbb1ff828c0d2b74d7b28b1c4c43479239e83b87f6c688ca",
    "crates/usque-engine/src/macos_ipc/process_exit_lease.rs": "36a3e266b4d19941619d900f52b70a5b83c45f2844ee0ebe25e998e8a0978bba",
    "crates/usque-agent/src/macos/server.rs": "64bb2646467a2c0235ce5411a2edad9d79ca72f2e1978615b2c82dcd0831902e",
    "crates/usque-agent/src/macos/backend.rs": "760a770b50267bb2850d13ac590a5aff250e8238060b84772b403bb860d70b9b",
    "crates/usque-agent/src/macos/mod.rs": "0967f0390354c3d40d3ff74dbe9e9cb8c8d19b29bb8fb85d4ebf8df86100bd47",
    "crates/usque-agent/src/macos/authority_gate.rs": "193d0a5f7d06aff8473fe5bfc3c271cf276dfdcc9883ddd1f2def07472cf20ee",
}
for name,sha in pins.items():
    if hashlib.sha256((root/name).read_bytes()).hexdigest()!=sha:
        raise RuntimeError(name)
    print(sha,name)
dest=root/"crates/usque-engine/examples"
dest.mkdir(exist_ok=True)
shutil.copyfile(r/"lease_probe.rs",dest/"lease_probe.rs")
shutil.copyfile(r/"verify.py",root/"verify.py")
subprocess.run(["git","add","-N","."],cwd=root,check=True)
subprocess.run(["git","diff","--check"],cwd=root,check=True)
