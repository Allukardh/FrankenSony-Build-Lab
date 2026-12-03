# Receiver core PASS and newest-version policy

2026-12-03. Run https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47202826485, job 144598840935, SUCCESS at 33caf54fcab6c293f7cf71bc69bdcdb899fba1a1. All steps passed. Static ELF32 ARM v6 checks and QEMU arm1136 execution passed popt context/integer parsing, libconfig parse/lookup, Mbed TLS SHA256 known-answer and entropy API return. This does not establish entropy quality/old kernel TLS or full receiver. Artifact 15773612815 size 95794 provider SHA256 60411e9f123d523496171fb6a089056391cb3dd191707524d4968525da591bdb expires 2026-12-17T21:08:17Z. Logs/metadata reviewed; ZIP not independently downloaded.

Operator explicitly: always prefer newest versions; discard only for incompatibility or physical tests demonstrating impossibility. D-029 added to decisions and project working rules. Existing passes are regression references.

Current candidate review:
- FFmpeg 9.1 released 2026-11-20 per https://www.ffmpeg.org/download.html; n9.1 peeled commit 74e4393595cf2b5857f0da925c4e0dd74ea306e5 verified via API. 7.1.6 also released Dec1, but newest feature line prioritized. Reviewed 9.1 configure flags, removed obsolete --disable-postproc only. Separate workflow repeats existing reference test unchanged; no local build, CI pending.
- libconfig 1.8.3, tag v1.8.3 commit a211339ea575bb1253e3e24eee47089249f6bda1, https://github.com/hyperrealm/libconfig/releases. Pending qualification.
- Mbed TLS 4.3.0 tag mbedtls-4.3.0 commit eafb4a72592addfd5ba1326caad2f3e9adef49ad. 3.6.8 tag commit 82e69999f91126589a28b70dd75b69fbcabe2711. Vendor Nov security advisories recommend 4.3.0/4.1.2/3.6.8 or later supported fixes; 3.6.6 is historical reference only, not production selection. 4.x API/PSA separation requires review and testing before any fallback. https://mbed-tls.readthedocs.io/en/latest/security-advisories/mbedtls-security-advisory-2026-11-tls-version-confusion/
- popt 1.19 latest release verified by API, no change.
- D-Bus 1.16.4 release Nov12 documented in NEWS and current distro packaging; replaces planned 1.16.2 candidate, exact source integrity pin pending. https://sources.debian.org/src/dbus/1.16.4-1/NEWS
- Avahi 0.9-rc5 remains current candidate identified; no rejection due to RC. Recheck official tags before build. Discovery stack not built yet.

No newer version has been rejected. No full ARM receiver build, no device action, B2/C unchanged.