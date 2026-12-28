from pathlib import Path
import platform,os,subprocess,sys,tempfile,signal,select
clone=Path(__file__).resolve().parent
os.chdir(clone)
if sys.platform!='darwin' or platform.machine()!='arm64' or os.getuid()==0 or not sys.flags.optimize==0:
    sys.exit("Requires unprivileged native Apple Silicon Python without -O")
os.environ['CARGO_TARGET_DIR']=str(clone/'target')
def build(pkg,*flags):
    subprocess.run(['cargo','+1.97.1','build','--locked','-p',pkg,*flags],check=True,timeout=1800)
    exe=clone/'target/debug'/('examples' if flags[0]=='--example' else '')/flags[1]
    assert subprocess.check_output(['lipo','-archs',exe],text=True).strip()=='arm64'
    print(exe.name,'ARM64_PASS',flush=True)
    return exe
def exits():
    exe=build('usque-engine','--example','lease_probe')
    for how in ['normal','killed']:
        with tempfile.TemporaryDirectory(dir='/private/tmp') as d:
            path=Path(d)/'engine-v1.sock'
            p=subprocess.Popen([exe,'owner',path],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
            try:
                assert select.select([p.stdout],[],[],10)[0] and p.stdout.readline()==b'READY\n'
                ino=(path.parent/'engine.lock').stat().st_ino
                subprocess.run([exe,'blocked',path],check=True,timeout=10)
                assert p.poll() is None
                if how=='normal':
                    p.communicate(b'exit\n',timeout=10)
                    assert p.returncode==0
                else:
                    p.kill()
                    assert p.wait(timeout=10)==-signal.SIGKILL
                subprocess.run([exe,'restart',path],check=True,timeout=10)
                assert (path.parent/'engine.lock').stat().st_ino==ino
                print(how,'SAME_NAMESPACE_PASS',flush=True)
            finally:
                if p.poll() is None:
                    p.kill()
                    p.wait()
def regression():
    cases = [
        ("macos::authority_gate::tests", 4, None, False),
        ("macos::transaction::tests", 21, None, False),
        ("macos::server::tests::checked_dispatch_rechecks_under_lock_and_fails_closed", 1, "CHECKED_DISPATCH_SERIALIZED_GUARD_DENY_AND_ALLOW_PASS", True),
        ("macos::server::tests::standalone_openvpn_wire_dispatch_denies_missing_state_and_replay", 1, None, True),
    ]
    for name, count, marker, exact in cases:
        args = ["cargo", "+1.97.1", "test", "--locked", "-p", "usque-agent", "--lib", "--no-default-features", name, "--", "--nocapture"]
        if exact:
            args.append("--exact")
        result = subprocess.run(args, cwd=clone, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
        print(result.stdout, flush=True)
        if result.returncode or result.stdout.count(f"test result: ok. {count} passed; 0 failed; 0 ignored") != 1 or (marker and marker not in result.stdout):
            raise RuntimeError("actual combined regression failed: " + name)
    print("ACTUAL_ARM64_COMBINED_AUTHORITY_27_REGRESSIONS_PASS", flush=True)
tasks={'engine':lambda:build('usque-engine','--bin','usque-engine'),
       'agent':lambda:build('usque-agent','--bin','usque-agent'),
       'exit':exits,'regression':regression}
failed=[]
for name in sys.argv[1:] or tasks:
    try: tasks[name]()
    except Exception as e:
        print(name,repr(e),flush=True)
        failed.append(name)
if failed: sys.exit(str(failed))
