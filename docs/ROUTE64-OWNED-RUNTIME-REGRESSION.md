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
