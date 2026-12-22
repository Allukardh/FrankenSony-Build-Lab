# Frank — project map (assets index)

Index of what the repository **already has**, as of main 722bd499 (2026-12-16). This is not a cursor (`docs/CHAT_HANDOFF.md` is) and not a decision record (`docs/airplay/DECISIONS.md` is). It exists so a returning session sees the built assets before the open gates.

## 1. Firmware line

```text
M16.R.0257 (stock Sony)  -> baseline for reverse
M16.R.0259               -> accepted reset-proof baseline (root telnet, quiet UART, persistent CLI)
M16.R.0260               -> accepted corrected image, physically PASS
                             SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
M16.R.0261               -> reserved for AirPlay integration
```

- Accepted 0260 members: bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186 (25946932), rootfs 5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755 (77791232), 4.bin bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53, kernel 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb.
- FRANK_OMNI CLI/ACL architecture: normal login `right5 / boot`, `omni` toggles to `right0 / FRANK_OMNI` (RAM/session only).
- Rebuild/audit scripts: `patches/quiet-cli/`, `patches/cli-omni/`, `patches/clean-baseline/`.

## 2. Gates

```text
Gate A    CLOSED  — FUNCTION_OF_SYSCON: TV=4, AUDIO=9
Gate B1   PASS    — native PARTY listener lifecycle + Sony PARTY UI (media 29), zero PCM
Gate B2-A CLOSED BY POLICY (2026-12-22): manual source selection is native; AirPlay does not switch source
Gate B2-B OPEN    — native teardown; static map in airplay/B2B_TEARDOWN_MAP.md; plus BACKEND_CONTRACT open item
Gate C    BLOCKED — first controlled PARTY PCM (44.1 kHz / S16_LE)
```

## 3. Receiver / AirPlay pipeline — already built and qualified

`frank-armv6-shairport-integrated-qualification.yml` — 5 jobs on ubuntu-24.04: `discovery`, `core`, `ffmpeg`, `kernel`, `shairport-integrated-qualification` (prerequisites run in parallel; final job integrates). Successfully qualified at CI #31 (run 47401051647), five jobs SUCCESS.

What it builds (all static ARMv6/soft-float, QEMU arm1136 probes):

| component | pin |
|---|---|
| Shairport Sync | tag **5.6.3** (mikebrady/shairport-sync), single scoped build-time patch: `mdns/mdns_avahi.c` null entry-group guard (patch saved as `shairport-avahi-null-group.patch`) |
| FFmpeg | n9.1 (commit 74e4393595cf2b5857f0da925c4e0dd74ea306e5) |
| Mbed TLS | mbedtls-4.3.0 (eafb4a72592addfd5ba1326caad2f3e9adef49ad) |
| popt | popt-1.19-release (916e61045d268f7e37ade5ec047eb77e8299e6ad) |
| libconfig | v1.8.3 (a211339ea575bb1253e3e24eee47089249f6bda1) |
| Avahi | v0.9-rc5 (71b640e686964efb27cb708f4457ffaed183c319) |
| D-Bus | 1.16.4 (tarball sha256 d08b05526c2cb7966a5fb79210d6112b1aca3d135f315c1b302e14b4b0297dac) |
| Expat | R_2_11_0 |
| libdaemon | 0.14 (sha256 fd23eb5f6f986dcc7e708307355ba3289abe03cc381fc47a80bca4a50aa6b834) |
| Zig | 0.16.0 (toolchain) |
| Reference kernel | Linux 2.6.35 built for ARM11 MPCore (RealView, 256 MiB, REVB), booted in QEMU for legacy ABI |

Shairport configure: `--host=arm-linux-musleabi --with-ssl=mbedtls --with-ffmpeg --with-avahi --with-stdout --with-metadata --with-libdaemon --without-airplay-2 --without-tinysvcmdns --without-hammerton --without-apple-alac …`; asserts static (no INTERP/NEEDED), ARMv6, and `--version` under qemu-arm.

Qualification content: isolated startup, Avahi outage/recovery (null-group deferral exercised), independent IPv4 wire peer discovery + RTSP OPTIONS, zero-PCM Classic ANNOUNCE/SETUP/TEARDOWN, session exclusivity and UDP release (FIN/RST), RSA-OAEP control with negative key length, native Linux 2.6.35 ARMv6 guest (boot, ABI, ENOSYS fallback, controlled QMP exit), native D-Bus/Avahi/Shairport services, independent Ethernet, bounded resources and restricted UID (29998).

**Artefacts carry evidence, not the receiver binary** (hash recorded in `out/shairport-binary.sha256`, binary not uploaded — "not deployable"). Re-running the workflow regenerates the build; exporting the binary would need a deliberate upload change.

## 4. Host-side test/tooling assets

`diagnostics/offline/`: `test_pending_transition_acceptance.py`, `test_session_generation_acceptance.py`, `test_source_acceptance.py`, `test_audioin_capture_batch.py`, `test_audioin_capture_ingest.py`, `test_audioin_local_raw_adapter.py`, `test_audioin_proc_capture.py`, `test_audioin_raw_normalization.py`, `test_audioin_retirement_evidence.py`, `test_native_rel_abi.py`, `test_native_rel_runtime_probe.py`; helpers `pcm_reference.py`, `legacy_*`, and the build scripts used by CI.

`diagnostics/xif-party-probe/`, `clock-probe/`, `function-status-probe/`, `default-fs/`, `cli-access/`: device probes and reverse notes (each with its own firmware baseline).

## 5. Devices/tools inventory (from the docs)

- `party_listener_start`, `party_singer_start`, `party_stop`, `get_party_state`, `party_set_sample_rate`, `party_data_send` (CLI tree `root -> app -> playback -> party`); `party_data_send` prohibited until Gate C.
- Registry read: `setreg_rw r FUNCTION_OF_SYSCON` (registry 95).
- CLI access paths: `/dev/drvcli`, `/dev/ttyUSB0` (handshake `Snmk2bp`), persistent registry gates 0x1F/0x20/0x21/0x58.

## 6. Roadmap after AirPlay (already recorded)

- **D-031** — M16.R.0261 AirPlay Classic accepted only with the operator's own ordinary-use acceptance.
- **D-032** — then consolidate the shared **FrankenSony Core/API** (versioned, cohesive C/C++ native core; selective runtime qualification — Lua first candidate; no script layer in the PCM path) before the next protocol (AirPlay 2 preferred, Spotify later candidate). See `docs/architecture/POST_0261_EXTENSIBILITY.md`.
- **D-033** — deeper kernel research deferred to the end, offline-first.

## 7. Where to look next

`docs/CHAT_HANDOFF.md` (live cursor) → `docs/CANONICAL_STATE.md` → `docs/airplay/DECISIONS.md` → `docs/airplay/NATIVE_ROUTES.md` → `docs/airplay/B2B_TEARDOWN_MAP.md` → `docs/airplay/BACKEND_CONTRACT.md` → worklogs for detail.
