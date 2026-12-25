# Frank AirPlay backend (skeleton)

Session controller for the AirPlay Classic integration. It is the "Frank native
backend" of the contract: it does not own audio and never changes the source; it
drives the already-running Sony playback owner through the native CLI.

Contract: `docs/airplay/BACKEND_CONTRACT.md` · Flow: `docs/airplay/BACKEND_FLOW.md`.

## Files

- `backend_state.h` — session state/event/action enums and the policy predicates.
- `frank_airplay_backend.c` — the state machine, the CLI command mapping, the
  Gate C guard and a host `--self-test`.

## What it does (skeleton only)

```text
IDLE --playback_activated--> ARMED : party_set_sample_rate 1 ; party_listener_start
ARMED/ACTIVE --pause / active_state_timeout / track_gap--> stop feeding only (stay on AUDIO)
              --reconnect--> nothing (session continues)
              --clean_teardown / session_timeout (with ownership, no manual override)-->
                    END : party_stop_native   (D-034, 0261)  -> native cleanup + HOME
              --manual_override--> user wins; stop feeding; no late HOME
```

`source_change_allowed()` is always false (AirPlay never changes the source).

## Not implemented here

- `cli_open` / `cli_send` — implemented for POSIX (open the path, raw 115200 8N1,
  write the seven-byte handshake `Snmk2bp`, wait for `Command>`), **not executed on
  the device**; the host build has no device access. The path defaults to
  `/dev/ttyUSB0`.
- `be_map_shairport_code()` — candidate mapping of the Shairport metadata-pipe
  codes (`pbeg` → playback activated, `pend` → clean teardown, `pfls` → track gap,
  `prsm` → reconnect). The exact event-to-session correspondence is acceptance
  debt for B2-B/Gate C.
- Reading PCM from Shairport (Gate C, BLOCKED). `be_pcm_feed_allowed()` returns 0
  unless built with `-DFRANK_ALLOW_GATEC_PCM` and started with `--gate-c-pcm`.
- `party_data_send` feeding (Gate C): `--gate-c-send <file> <count_kib>` exists but
  is refused in the default build (exit 2). Shape from `_party_send_data_start`:
  `party_data_send <count_kib> <file>`; the handler shifts the count left 10 and
  copies the file name (max 79 bytes) into a 0x54-byte payload (playback message
  0x19 = 25).

## Build (offline, reproducible)

```sh
# host self-test
python -m ziglang cc -O2 -o backend_host frank_airplay_backend.c
./backend_host --self-test

# ARMv6 static (musl, soft-float), same family as the qualified receiver
python -m ziglang cc -target arm-linux-musleabi -mcpu=arm1136j_s -O2 -static \
    -o frank-airplay-backend frank_airplay_backend.c
```

## Modes

- `--self-test` — policy matrix + mapping checks (host).
- `--replay <file>` — host: replay a captured metadata-pipe transcript (one line
  each), printing `event -> action (state)`.
- `--run <metadata_pipe> [cli_path]` — device: open the CLI (USB-CLI handshake),
  read the Shairport metadata pipe, map codes to session events and apply the
  resulting CLI commands.
- `--spawn <shairport_path> <conf> <metadata_pipe> [cli_path]` — device: spawns
  `shairport-sync -c <conf> -v`, reads its stdout (PCM, **not fed** while Gate C is
  blocked; only counted) and the metadata pipe. The CI-style config the receiver
  expects: `output_backend = "stdout"`, `metadata.pipe_name`, `sessioncontrol
  { allow_session_interruption = "no"; session_timeout = 60; active_state_timeout = 10.0 }`.
- `--gate-c-pcm` — refused unless the build and the flag both allow it (Gate C).

Local build on 2026-12-22: zig 0.17.1 — host self-test PASS; replay sample
(pbeg/mdst/pfls/pend) gives ARM, STOP_FEED, TEARDOWN_HOME; `--gate-c-send`
refused in the default build (exit 2) and compiles with `-DFRANK_ALLOW_GATEC_PCM`;
ARMv6 static ELF32 size 1343256 sha256
dcdca7d5bddffb2c2df6bd97e404154ae1715d895ea028655b17a9bc831c7d38
(contains --spawn, shairport-sync, /dev/ttyUSB0, Snmk2bp, party_stop_native,
<code>; party_data_send compiled out in the default build).
No flash, no device action, no Gate C.
