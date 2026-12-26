## Route64 owned-runtime follow-up (fixture only, not an acceptance result)

Linux run 51432322877 validated all 40 prerequisite patches, plus the
portable transport's ordinary compilation. It did not compile the owner seam:
`Route64DataPlaneFixture`, `DataPlaneRuntime::start_over_route64_fixture`,
the controlled peer module, and root Agent/ordinary Engine test are guarded by
`target_os = "macos"` and explicit fixture features. The fixture requires
`USQUE_DISPOSABLE_MAC=1`, `GITHUB_ACTIONS=true`, and hosted runner environment.
Do not relax these guards just to obtain a green Linux test.

The existing peer echoes the complete H3 datagram byte-for-byte. The existing
root test compares the same original IP packet and stops the FrontSlot. This is
not an application socket reverse reply or a mux test. The next test should use
the root-owned exact descriptor and generation already exercised by that
fixture:

1. Keep the original echo/FrontSlot case intact. Create a second separately
   fenced fixture cycle, with the existing synthetic selected-team identity,
   already verified physical grant, and independently owned Route64FrontSession.
   Attach H3 before giving ownership to Route64DataPlaneFixture::start.
2. Use a default ConnectIp Profile with chain disabled and TUN frontend enabled,
   other frontends/system proxy disabled. Pass the operation's existing
   MacSocketProtector via Arc. First attempt with a stale generation and recover
   the returned original owner; confirm no pump was started.
3. On correct generation attach DataPlaneRuntime::attach_tun, then send a
   deterministic IPv4 UDP request through the actual TunPacketIo. Peer must
   parse both QUIC varints (quarter-stream and context), verify stream/context,
   packet version, IHL, exact lengths, addresses, ports, payload, IPv4 checksum,
   and UDP pseudoheader checksum. Generate a new UDP packet with source and
   destination swapped, different payload, and recomputed checksums; preserve
   the original H3 stream/context prefix. Do not echo the bytes.
4. Require exact reverse reply from TunPacketIo.receive_packet with timeout.
   Compare source, destination, ports, payload, and both checksums. Confirm
   no stale/unrelated input accepted, and verify ingress/egress counters.
   That proves managed packet mux delivery, not real kernel application
   receive: use the existing bounded Darwin utun reader/writer pump and
   ordinary UDP socket in a separate Mac fixture before claiming that proof.
5. Detach TunPacketIo, reject stale generation on owned shutdown, then call
   correct shutdown twice. Verify packet pump join completes before H3 driver
   shutdown and WG/Agent lease release; await the existing exact release
   acknowledgment, then verify socket rebind and exact original network
   snapshot. No new physical dial; no policy or production gate change.
6. Only after the current Mac identity fixture compiles and runs, apply the
   staged data plane owner patch and compile manual workflow. Then run this
   separately scoped test on disposable hosted Mac. Never interpret Linux
   portable compilation or helper tests as Mac owner, live provider, or
   production release acceptance.

### Portable proof and staged next Mac gate

- Linux CI 51473804801, job 159069330125, completed success: the exact
  41-patch stack (including `macos-route64-reverse-udp-fixture-vectors.patch`),
  ordinary and WireGuard-enabled portable transport compilation, and the pure
  callback test extracted from the *actual patched source*. The step requires
  the Rust test's one-pass/zero-failure result. It covers both checksums, the
  reversed payload and endpoints, all 8,415 one-byte substitutions, every
  truncation, trailing bytes and overlong stream/context encodings. It is not a
  macOS owner or packet-mux result; no physical socket or service was contacted.
- The separate `macos-route64-reverse-peer-mode.patch` stages the fixed callback
  in the existing hosted-only QUIC fixture. It leaves the original echo
  wrapper intact, provides an explicit reverse-only wrapper, rejects unrelated
  datagrams without a response, and checks the existing hosted environment and
  connected descriptor. Static reconstruction verified its two exact hunks;
  this patch has not been compiled/run on macOS.
- The manual-only owned data-plane compile workflow now applies both patches,
  but is still deferred until the registered identity/Agent Mac gate succeeds.
  No production guard, authorization, routing, external provider or release
  status was changed. The subsequent separate root-owned actual packet mux
  and then ordinary kernel UDP socket regression are still required.

### Immutable selected profile and actual hosted fence handoff (staged)

Linux 51492404110/job 159131175696 passed all 43 exact patches, two core
selection/fence equality regressions, ordinary portable WireGuard/default
compilation, and the strict reverse callback test. The selection now freezes
both the registered account metadata and complete effective Profile rather
than only provider and endpoint. Pending identity operations, unapproved
registration overrides/subscriptions, stale account/peer/scope, and changes to
DNS, frontend selection, MTU, bypass settings and other effective fields are
rejected. Scope/session/configuration/network equality is a local comparison
only, not authorization or automatic revocation; the existing real Agent
handshake/authorization independently controls the descriptor and cleanup.

The 44th patch stages an opt-in `reverse` mode for the same explicitly
hosted-only root Agent fixture. Default `echo` remains separate, and both
reuse a single exact Agent descriptor. The reverse mode binds the verified
synthetic vault identity and TUN-only effective settings to the actual Agent
session/configuration/network tuple, denies stale owner start/shutdown without
releasing the correct owner, and checks the existing logical TunPacketIo mux
for exact reverse IPv4/UDP bytes plus statistics. The alternate fixed probe
has valid IPv4 and UDP checksums but is outside the admitted request vector;
the peer must count that specific probe and not reply. The final expected
peer counts are one admitted reply and one known rejected probe. The existing
real ReleaseSocket acknowledgement, PF baseline, and disconnect receipts
remain required. Recoverable errors retain the existing root recovery path.

The initial 44-patch run 51493139649 identified missing trailing context in
a test-only request hunk; 158f5b58 corrected it. The exact corrected Linux
run 51493343317/job 159134280506 completed SUCCESS for every step: all 44
exact patches apply/check, two immutable registered profile/fence tests,
portable WireGuard/default builds, and the exact pure reverse datagram test
(including the valid-checksum nonmatching probe). That is not a Mac
compilation or logical mux execution. The manual owned-data
plane workflow now typechecks the Mac fixture, Engine tests and Agent tests
only. It must remain deferred until the earlier registered identity/Agent Mac
gate is green; no new Mac job requested in this stage. The eventual reverse
mode needs a fresh isolated hosted root fixture run, separate from echo, then
a separate ordinary kernel UDP socket result. Production connection and
external provider remain gated; no user device, credential or external
endpoint was used.


### Native ARM64 kernel boundary follow-up (staged, not acceptance)

The exact 92-blob ARM64 logical reverse fixture succeeded in run
51897271523 (job 160452255491) with the pinned upstream, quiet vault,
authenticated WG/H3, reverse logical packet mux and root/child cleanup.
It did **not** obtain a kernel utun. The real root backend's Route64
stage installs a protection-only transaction and one exact outer UDP
grant; `plan` remains absent. In contrast, the ordinary WARP finalizer
requires a previously staged deferred plan, and the hosted standalone
OpenVPN finalizer only handles its own distinct scope. The existing
fixed reverse vectors also cannot admit genuine kernel-created
packets unchanged (IPv4 ID, TTL, and source port may differ).

The new opt-in hosted ARM64 negative regression adds only one exact
test-only patch to the independent 92-blob stack. After the ordinary
Engine receives an audited exact Route64 outer descriptor, the actual
root backend runs the same two finalizer calls used by Configure on
a syntactically validated ordinary WARP plan with synthetic addresses.
It requires standalone finalization to decline, ordinary finalization
to reject with its precise unavailable reason, the utun descriptor
lookup to fail, no interface/DNS/route/control candidates in the
durable receipt, and unchanged verified protection rules. Then the
existing authenticated reverse logical mux and bounded cleanup still
have to pass. The runner requires the new marker once as well as
both one-pass root and ordinary-child results. This is a negative
backend boundary, not a full intentional-error IPC request or
positive kernel data test; the direct backend calls avoid poisoning
the active IPC transaction. No synthetic address is dialed, no
user device, credential, package, release, or external provider is used.

The next positive fixture requires a separately fenced Route64 plan
hand-off that preserves the already authorized outer peer independently
from the inner WARP destination, then exact Agent Configure/OpenTun/
Commit and the shared Darwin packet pump. The controlled peer must
validate the fixed application tuple, payload, lengths and IPv4/UDP
checksums without requiring the kernel-generated ID/TTL byte vector;
invalid tuples must not get a reply. Require an ordinary bound UDP
socket to receive independently constructed reverse payload, then
exact grant/utun/route/DNS cleanup. Keep the existing fixed logical
vector and production denial gates intact.

The first run 51909576523/job 160491493762 applied all exact patches,
compiled the actual ARM64 test and entered the real root fixture. It
failed on the test input parser's `SplitDnsServers` error before reaching
the intended negative finalization. The ordinary plan's IPv4 split DNS
must be the Engine-owned literal `198.18.0.1` (upstream plan validator and
its existing test), not the Route64 service address. The fixture corrects
only that literal and its exact blob pin; no product behavior changes.
The deadline supervisor invoked administrator recovery after failure.
The corrected boundary must pass a fresh single hosted run before any
claim of boundary verification.

Corrected native ARM64 run [51910559243/job 160494617654](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51910559243/job/160494617654)
at 5ae607a57c4f4532243708cfb516edb83dc2ea61 completed SUCCESS, all job
steps successful. Decoded log proves the exact boundary patch applied,
native arm64 Mach-O test and recovery binaries, the exact root negative
finalization marker, quiet-vault check, strict reverse logical UDP
mux, root and ordinary-child one pass/zero failures each, and final
Agent cleanup. This confirms the missing kernel plan hand-off, not
the positive kernel-utun gate. External WARP, installed App, formal
release, and actual kernel application UDP remain unverified; no
production gate was modified.


### Hosted positive kernel fixture (staged)

An independent opt-in kernel mode preserves the previously checked 92
blobs and negative boundary mode. The fixture-only finalizer accepts a
single immutable IPv4 plan only after the exact audited Route64 outer
UDP lease, matching fence/session, fresh no-interface state, and verified
protection. It separately rejects a changed MTU and stale fence with
otherwise exact plan. In this disposable test the profile field is a
synthetic fence-session identifier, not a production account registration
identifier. The plan's only physical candidate is the previously
approved outer peer; the synthetic registered inner IPv6 endpoint stays
within authenticated WireGuard and is never dialed directly. No release
authorization or production plan acceptance is changed.

The actual ordinary Engine then sends Configure/OpenTun/Commit to the
root Agent, verifies the kernel descriptor, and attaches the same
owned Route64 packet mux to the bounded shared Darwin pump. The pump
filters all packets except the two fixed local application probes
before they reach the carrier. The peer requires exact IPv4/UDP lengths,
tuple, checksums and no fragmentation, allows kernel-generated ID/TTL
and DF variation, and returns only a fixed independently constructed
reverse payload. The ordinary UDP socket must receive that reply from
the fixed service tuple; a different valid-checksum probe must receive
nothing and be counted at the peer. The pump joins before owner/lease
release; the root test checks exact native route/DNS/utun/PF receipts,
active Commit and cleanup against the initial snapshot. This is a
positive test-only gate; until the new hosted ARM64 job proves both
root and ordinary child passed, no positive kernel evidence is claimed.

First positive run 51922600618/job 160533166187 failed on git apply
--check before compile (server and Engine approximate hunk contexts).
All 92 pinned patches were reconstructed for the five touched source
files, including the existing suffix projection/restore. Every intended
old hunk was located, and the corrected positive patch has exact line
positions, full leading and trailing context, and merged adjacent
hunks. No runtime result existed for the first attempt. A separate
corrected hosted run is required.

Corrected positive run [51923038745/job 160534611761](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51923038745/job/160534611761)
at 056f20e0e36e0abc1e181b386c8c33f12caf5661 completed SUCCESS, all
job steps successful. Raw decoded log confirms exact 92 prior blobs
plus independent positive patch applied, native arm64 Mach-O fixture and
recovery binaries, quiet-vault selection, real root Agent Configure/
OpenTun/Commit and the actual ordinary bound UDP socket receiving reverse
payload through kernel utun, shared Darwin pump, WG and local H3 peer.
Both root and ordinary-child test results were exactly one pass/zero
failures. The fixture required an admitted and an independently valid
rejected probe, immutable and stale-fence negative plan checks, exact
outer grant release, and original-network cleanup. The corrected helper's
ordinary portable Linux run [51923038635/job 160535123059](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51923038635/job/160535123059)
also passed. This establishes the **controlled local positive kernel UDP**
gate only. Because the Agent finalizer remains test-only and the local
peer is synthetic, production startup authorization, real external
Route64/WARP service compatibility, actual provider speed/egress,
installed App and signed/released package remain unverified.


### Typed Route64 plan/scope stage 1 (staged, not production handoff)

First production-preparation work is deliberately non-authorizing: a new
portable core type consumes the existing immutable bound selection and
matches exact account/effective profile, distinct physical outer and inner
IPv6 WARP addresses, authenticated-owner comparison fields, operation fence,
and separate nonzero identity/front credential revision tokens. The revision
tokens are pure comparison placeholders, not a new actual vault API or
authorization. No secrets, serialization, socket, root mutation or production
caller are introduced. The first scope is intentionally limited to one
CONNECT-IP TUN consumer, no system proxy/chain/direct routing/physical DNS
fallback or automatic startup. The expected assigned addresses, MTU and DNS
are immutable and validated.

A non-cloneable lifecycle records independently proved events: one exact
outer UDP grant, authenticated inner carrier, exact network params, kernel
descriptor index, commit; all order/duplicate/changed owner/fence/revision/
peer/network failures are denied without mutating the local plan. The model
permits retirement by the original exact owner even after the profile changes,
but re-publication and retry are denied; release bookkeeping cannot claim that
native routes, DNS, PF or utun have been restored. Actual Agent journaling,
authenticated IPC, vault revision sampling, carrier verification and
network-state readback remain separate future obligations.

Independent standard Linux and native ARM64 Mac CI apply the exact original
92-blobs plus this pure patch; ordinary Engine/Agent check and three exact
core tests are mandatory on both. Mac additionally executes the existing
Engine Route64 FeatureUnavailable/cancel regression and a FakeRunner test
that the actual ordinary Agent still rejects Route64Outer even for a selected
ordinary WARP endpoint. No sudo, root helper, provider, external test, real
account or installed product is used. This narrow scope patch is not applied
by any prior default, kernel fixture or production build workflow. The next
stage must define an authenticated typed Prepare wire dialect and independently
enforce and journal the root-owned exact scope; do not remove the product gate
merely because these tests pass.

Verified stage 1 at f233da38e1293e80e8c26fe64fba2bce9a9b47b8,
[Linux job 160540214490](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51924802331/job/160540214490)
and [native ARM64 macOS-26 job 160540214787](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51924802331/job/160540214787)
both completed SUCCESS with all job steps successful. Mac decoded logs
confirmed exact typed patch application and five exact one-pass zero-failure
results: core profile/network/recursion rejection, physical escape/mixed
context rejection, ordered handoff/retirement, existing Engine release gate
and cancellation unchanged, and ordinary Agent outer-socket denial.
Linux CI required exactly one pass for each three core cases and all
steps succeeded; raw logs connector returned Transport closed, so Linux
evidence is job/step plus checked strict test commands rather than quoted
raw logs. No production authorization or startup call was introduced.

The concrete next blocker is a typed, authenticated Prepare IPC wire scope
that consumes actual current vault revisions and frozen account/endpoint
metadata, not a caller-supplied proof. The Agent must authenticate the owner
and fence, persist scope/lease intent, retain/exclusively revoke exact
outer UDP authority, deny inner/direct/control/probe paths, and verify
actual native receipts. Only in a disposable test build should root
fixture direct staging be replaced by the real authenticated Prepare
operation, keeping release-gated normal builds and previous local kernel
UDP evidence distinct from actual real-service compatibility.


### Actual typed Prepare IPC in isolated hosted fixture (staged)

An independent ARM64 hosted fixture combines the exact 92 prior patches,
the verified positive kernel fixture, typed plan/scope patch and a new
reserved `MacosPrepareRoute64` wire dialect. The ordinary release Agent
always returns ReleaseGated for this op, even if ordinary WARP is enabled.
The actual production Engine's Route64 connect remains FeatureUnavailable;
there is no production caller or physical Route64Outer grant.

The root harness supplies an independent in-memory expectation for only
its already bound local UDP socket, fixed synthetic registered account,
inner IPv6 WARP metadata, identity/front revisions, MTU, addresses and
DNS. It performs no direct backend staging, PF mutation, or transaction
Prepare before the actual authenticated wire op. After the expected child
is audited, the expectation is bound to that exact owner and connection.
Wrong owner/connection, stale fence, changed account/peer/MTU/address or
revision must fail in the same handler without native receipts. The
actual framed request alone consumes the expectation, constructs a typed
scope, and calls the real owner/fence transaction Prepare. The root
journal and PF receipts are independently checked before a physical
lease is granted.

The ordinary synthetic test Vault adapter counts complete identity
replacements and pin deletion, stores a separate front import with
mutation revision, and compares both current local revisions before
constructing non-secret metadata; the actual quiet identity load uses
the existing production loader in a test-local vault. The root expected
revisions (4,2) are deterministic fixture inputs independently known
from that sequence, not a real keychain edit-revision API or proof
that root can independently read private credentials. No key, token,
raw import, secret hash or real account crosses IPC. The exact typed
scope records actual outer lease, authenticated-Engine carrier handoff,
native Configure/OpenTun/Commit and actual release; the root checks its
real native receipts and initial network snapshot. Prior logical/kernel
modes remain unchanged. Persisting the full non-secret scope metadata
across real production crashes and implementing actual production vault
revision adapters remain separate blockers; existing journal already
retains actual owner/fence and PF/native receipt evidence. No external
service, real credentials, installed app or release is authorized.

Corrected direct-staging removal fixture
[51926716480/job 160546261087](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51926716480/job/160546261087)
at e0ca47a931d52f6be59e49e73e4631ed491c480f completed SUCCESS, all job
steps successful. Actual decoded raw log confirms KERNEL, TYPED and IPC
patch application; ordinary Engine and Agent compile with new Route64
Prepare still release-gated; native arm64 fixture and recovery binaries;
the mandatory real authenticated Route64 Prepare IPC owner/fence/revision
marker and ordinary Engine current-vault-revisions marker; actual root
kernel network commit; ordinary application reverse UDP via kernel utun
and shared Darwin pump; root and ordinary-child tests each exactly one
pass/zero failures, and verified Agent cleanup. This is the first real
audited framed Prepare IPC positive result, in a disposable **test-only**
dialect, with the controlled local carrier. It does not prove production
handoff, actual keychain revision API, durable full scope metadata across
crash, real external Route64/WARP, installed App, throughput or release.


### Consecutive authenticated IPC fault lifecycle (staged)

A fresh fault-only ARM64 hosted mode applies the verified exact 92, kernel,
typed and actual IPC setup plus an independent fault patch. It does NOT
repeat the previous successful ordinary reverse UDP case. A single root
test wrapper runs three new operation fences and independently audited
ordinary Engine children sequentially in the **same isolated native
namespace**, reopening the clean actual journal before each next cycle:

1. Startup cancel after the actual local UDP peer observes an encrypted
   WireGuard initiation datagram. Hold the peer silent, cancel the in-flight
   owner startup, require explicit lease-release acknowledgement and clean
   real Disconnect without any Configure/OpenTun/Commit.
2. Outer socket loss after real authenticated Prepare and kernel Commit:
   root shuts down only the single exact physical socket description while
   retaining its verified PF permit. Ordinary application probe must
   receive no reply and the owned data plane must report failure. Shutdown
   must retain terminal worker error on repeated calls (not claim clean
   carrier), wait for actual exact release; real Disconnect then cleans
   native resources with no new physical socket authorization.
3. Disconnect recovery after actual kernel Commit and bounded worker
   shutdown: inject one exact route-restore failure **before native route
   mutation**; real Disconnect returns failure with durable recovery
   receipts and protection retained. The ordinary owner closes its stream,
   and the harness calls the actual service lost-owner recovery handler
   on that connection; repeated administrator recovery is idempotent,
   clean native status and original physical snapshot required. This is
   injected failure of the restore attempt, not an observed real route conflict.

The runner demands 3 audited Prepare markers, 2 actual root kernel Commit
markers, four exact one-pass/zero-failure outputs (root wrapper and three
ordinary children), every new fault/recovery marker, and absence of the
previous successful UDP reply marker. Each cycle proves cleanup before
the next journal opens; no external peer, real credentials, installed
App, production enablement or release. Pending actual hosted evidence;
do not describe the fault gates as passed until raw logs prove them.

First fault run [51929455829/job 160554922040](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51929455829/job/160554922040)
applied the exact patch, compiled, and ran the real root wrapper. Decoded
logs independently confirm startup cancellation and actual outer socket
loss cycles each passed ordinary child one pass, zero fail, exact release
and original native network snapshot cleanup; the outer-loss marker
proved data-plane failure, no ordinary UDP reply, terminal repeated
shutdown, and no replacement dial. Third cycle reached actual kernel
Commit and injected Disconnect response; the root test expected Io, but
the existing Agent map_error maps ordinary Other restoration errors to
RecoveryIncomplete. The test stopped before the recovery assertions,
and the deadline supervisor invoked administrator recovery. Correct the
single fixture expectation to RecoveryIncomplete, with no production or
fault injection change. A single corrected complete sequence is required
to prove all three consecutive clean native namespace cycles.

Corrected ARM64 [51930769819/job 160559026210](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51930769819/job/160559026210)
was cancelled before any job steps after queueing; no compile or runtime
conclusion. The exact fix remains staged. Do not blindly requeue it.
An independent, targeted standard Intel macOS-26 fixture is authorized
only for the still-missing Disconnect recovery case. It uses the same
corrected fault implementation and one explicit test wrapper, one native
root/ordinary child pair, actual audited Prepare and kernel Commit,
RecoveryIncomplete error, durable route/PF evidence, lost-owner recovery
and exact clean status/readback. The runner requires those new markers
and rejects success-UDP or the other two fault-case markers. Only this
distinct wrapper can use x86_64 for the typed kernel IPC fixture; the
original ARM64 complete lifecycle guard stays intact. Any Intel success is
supplementary evidence, NOT a replacement for the ARM64 consecutive
three-cycle gate. Nothing touches an external provider or production
authorization.

Targeted Intel [51933247351/job 160566873994](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51933247351/job/160566873994)
at cf4b3abd1dfc2bb5cb527df2e726d791e9ad209c completed SUCCESS, all
job steps successful. Decoded raw log proves exact IPC/fault/Disconnect
patch application, ordinary Engine/Agent compile still release-gated,
native x86_64 fixture and recovery binaries, actual authenticated Prepare
and root kernel Commit, real Disconnect returning the injected route
restore failure with durable native receipts and verified protection
retained, the ordinary Engine closing its real owner stream, actual
Service.lost handler recovery and idempotent repeated administrator
recovery. Root and ordinary child each exactly one pass/zero failures,
clean native journal and exact original network snapshot verified. The
runner forbids prior startup-cancel/outer-loss and success-UDP markers;
only the previously missing Disconnect case ran. Combined with actual
ARM64 first-run cancel and outer-loss evidence, all three individual
fault cases are demonstrated. The complete **three consecutive ARM64**
fault lifecycle remains unverified because corrected ARM job
160559026210 cancelled before execution. Do not call mixed-architecture
individual evidence full ARM lifecycle, external provider or production
acceptance.


### Independent durable non-secret scope receipt / ordinary recovery compatibility (staged)

A new targeted standard Intel hosted test-only mode keeps the exact 92,
kernel, typed, authenticated IPC and corrected fault patches; it does not
rerun prior positive or fault cases. Scope metadata is deliberately a
separate versioned root-owned `SecureStore` sidecar in the fresh isolated
namespace. The existing strict transaction/native receipts schema and
ordinary non-test recovery binary remain unchanged. The scope contains
only non-secret synthetic profile, audited owner+connection, exact fence,
outer/inner peers, test-vault revisions, assigned addresses, MTU/DNS and
original native physical snapshot. Intent is atomically persisted and read
back **before** real authenticated Prepare, then actual lease and interface
are persisted/read back only after real Agent Commit. No key, secret hash,
access token or raw import is written.

The actual ordinary test Engine acknowledges the real kernel Commit and
active Status. Root kills only that exact audited spawned child process;
no ReleaseSocket/Disconnect or graceful destructor path is used. Root
test then exits normally with actual active native receipts and PF
protection retained, dropping its descriptors but deliberately not
performing recovery. The existing independent local deadline watchdog
encloses the entire crash/recovery/readback sequence, so on interruption
it still performs administrator recovery; the fixed sequence always
invokes the ordinary non-test Agent `--recover-state` in a separate local
process even if the crash stage fails. No host other than the disposable
runner is changed.

A fresh root test process then reopens the existing actual journals,
requires Clean and exact baseline physical network readback after the
ordinary recovery binary, reopens the independently persisted committed
sidecar, rejects invalid schema/revision/recursive peer and unknown
fields without altering it, and retires the sidecar only after verified
native cleanup. The runner requires an exact SHA256 equality of the
**non-secret sidecar envelope bytes** before abrupt termination and after
ordinary recovery, two exact root one-pass outputs (the ordinary child
is intentionally SIGKILLed, not counted as pass), actual separate
recovery marker and no previous fault/success UDP markers. This is
compatibility evidence for the actual ordinary recovery implementation
in this pinned test tree, not an installation upgrade from a previous
released package. It does not make a new production sidecar schema,
authorize automatic replay, implement actual Keychain record revisions,
or enable any real provider/App/release. Pending actual hosted result.

Initial durable [51936359545/job 160576697481](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51936359545/job/160576697481)
applied the exact patch and reached actual Agent test compilation, which
failed E0277 because the pinned sha2 hybrid Array does not implement
LowerHex. The isolated fixture now renders exactly two hexadecimal digits
per digest byte; SHA256 algorithm and byte-equality requirement are unchanged.
No root crash/recovery test ran first time, so no runtime claim. A single
corrected standard Intel run is warranted.

Corrected durable [51938468681/job 160583334476](https://github.com/Bianbian986/usque-cloud-build/actions/runs/51938468681/job/160583334476)
at bc8093761d9824b7a90daf98cb2e07395bfac713 completed SUCCESS, every job
step successful. Raw decoded logs verify exact DURABLE patch, ordinary
Engine/Agent compile and gated Prepare, native x86_64 fixture and ordinary
recovery binaries, durable non-secret intent before authenticated Prepare,
actual committed kernel descriptor, exact audited child abruptly killed
without Release/Disconnect and active native journals left for independent
ordinary recovery. The first root stage passed one test/zero failures.
The separate ordinary non-test Agent recovery process returned success,
then independent fresh root verifier read the actual clean native journals,
original physical network snapshot and the unchanged committed sidecar.
Both full envelope SHA256 markers exactly matched
`96881e9d492a882f1ae84516add6aa99d83d0cc7e42455cf6b37a89b5b5e741a`;
invalid schema/revision/recursive/unknown-field trials did not overwrite
it, and only then was the sidecar retired. New root verifier exactly one
pass, zero fail. The deliberately killed ordinary Engine was not counted
as a test pass. This proves separate non-secret sidecar compatibility with
the actual ordinary recovery executable of this exact test tree; it is
not compatibility with a previously installed released version, production
scope reactivation, actual Keychain revision API, external provider or
release approval.
