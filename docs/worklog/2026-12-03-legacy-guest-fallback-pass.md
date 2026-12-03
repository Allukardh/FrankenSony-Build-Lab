# Isolated legacy Linux guest fallback PASS

2026-12-03. Verified main 347d539bc18ada07089856760197b74e3d3a3c8a. [Run 47201378438](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47201378438), job 144593653933, conclusion SUCCESS. All steps succeeded. Reviewed boot console and workflow checks, not just status. Kernel Linux 2.6.32-5-versatile (Debian 2.6.32-48, compiled 2013-02-16), ARM926EJ-S revision 5 ARMv5TEJ, Versatile PB, 128 MB guest RAM. Kernel digest pinned to prior observed download 73165e27d6f80536b0a803bd3e7c5735860df8c9056316be95c32ace4ebdaba9; not independent signature verification. Zig 0.16.0 static ARMv5TE soft-float diagnostic build. Actual guest console:

```
GUEST_KERNEL=2.6.32-5-versatile MACHINE=armv5tejl
RAW_CLOCK64 rc=-1 errno=38
reported kernel=2.6.32-5-versatile machine=armv5tejl
PASS: representative libc operations on current emulated environment
PROBE_WAIT_STATUS=0
FRANK_LEGACY_GUEST_PROBE_PASS
Restarting system.
```

The first raw syscall check confirms ENOSYS from an actual old kernel, unlike the earlier QEMU user-mode uname override. Child probe tests realtime/monotonic clocks, pthread creation, condition signaling/timed expiry/join, local AF_UNIX socketpair/poll and urandom open/read/close. All passed. No direct trace of fallback syscall in guest; successful libc clocks in presence of raw ENOSYS support functional fallback, consistent with reviewed musl source. No proof of entropy quality. QEMU host ALSA backend warnings nonblocking, no playback test. grep reported binary matches due to console NUL; actual markers independently visible in console. Future workflow can use grep -a for readability. No need to rerun solely for warnings.

Artifact 15772113874, size 7402, provider SHA256 379d44c1d15ddaa9a1c4bee573df7c2a99fb3f6a82ddd1f1e84bdc15141d99d4, expires 2026-12-17T20:58:18Z. Logs and metadata verified, ZIP not independently downloaded/rehashed.

Limits: older generic Debian kernel on ARMv5TEJ is not exact Sony Linux 2.6.35 ARMv6. Independent ARMv6 decoder test and legacy guest libc test are two separate results, not combined end-to-end test. Complete Shairport target build, Avahi/TLS, actual old-kernel receiver execution, resource constraints, actual audio/timing/entropy and native gate qualification remain pending. No firmware or hardware changes, no PCM to Frank. Next offline dependency: receiver cross-build dependency feasibility and actual legacy target compatibility; B2 native source-origin/completion remains unresolved.