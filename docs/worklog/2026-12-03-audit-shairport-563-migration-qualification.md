# Audit — approved Shairport 5.6.3 migration direction

2026-12-03. Operator approved upgrade and preference for newer stable versions. Treat as approved target direction, not physical acceptance or release of the separate audit hold. No changes to firmware, product runtime code, CI or appliance.

## Source comparison
GitHub compare 5.5.1...5.6.3 reports 429 commits ahead; historical upstream 9229697db2fc30587510a428ae095b84da8b73bf; exact 5.6.3 tag commit 7ce90d89529dd760488f20592a7cbff626672f6c. Checked exact tagged rtsp.c, mdns/tinysvcmdns/tinysvcmdns.c, configure.ac, SECURITY.md, audio.h against existing Frank patch scripts and historical source. All three exact replacement preimages occur once in new source; old mDNS script points at a file moved under mdns/tinysvcmdns. Early Classic play-lock and ANNOUNCE acquisition remain present. This proves textual applicability only, not necessity, correctness, security or runtime compatibility. No patches applied.

New configure defaults FFmpeg on and requires libavutil, libavcodec, libavformat and libswresample. Turning FFmpeg off now requires explicit decoder selection for Classic. Upstream marks Hammerton, Apple ALAC and TinySVCmDNS deprecated for security reasons and excludes those from maintained security scope. Prioritize maintained FFmpeg and discovery alternative where feasible on ARMv6/Linux 2.6.35; Avahi candidate requires its own dependency/runtime evaluation. Do not assume older patch solves current issues. Preserve historical mbedTLS entropy correction as compatibility evidence, not automatic proof for newer dependency. No cross-build or target RAM/CPU/storage measurement yet.

## Offline signal reference
Host x86_64 FFmpeg 7.1.5 (installed Debian package) encoded a deterministic 6-second stereo S16_LE 44100 Hz sequence into ALAC/M4A and decoded to raw S16_LE. 264600 frames, 1058400 bytes before and after, SHA256 both ce0aef2b91ad8d5dd97daeeef5ec30f71903213cf1ad38bdc2ddde2eab911afc, byte equality PASS. Signal left sample (i*197 mod 65536)-32768, right Python Random(563).randrange(-32768,32768), packed little endian signed 16-bit. Temporary files only. This establishes a reproducible lossless reference method, not Shairport decoder, RTP/ALAC packet handling, Frank ABI or native output validation. No sound played or device involved.

## Next
Continue already documented PCM contract/downstream audit. After explicit engineering release, qualify exact 5.6.3 in isolated host and target-compatible builds before any product deployment, with dependency security, exact format/frames, timing, native master volume, sender/session regression, bounded cleanup and B2/C prerequisites. Keep exact TEST5 historical artifact for comparison. No reason to reflash 0260 from this work.
