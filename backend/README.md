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

- `cli_open` / `cli_send` — the platform layer. The native CLI is reached over the
  USB-CLI path (`/dev/ttyUSB0`, handshake `Snmk2bp`, then `Command>`); the skeleton
  compiles without device access.
- Reading PCM from Shairport (Gate C, BLOCKED). `be_pcm_feed_allowed()` returns 0
  unless built with `-DFRANK_ALLOW_GATEC_PCM` and started with `--gate-c-pcm`.
- `party_data_send` feeding (Gate C).

## Build (offline, reproducible)

```sh
# host self-test
python -m ziglang cc -O2 -o backend_host frank_airplay_backend.c
./backend_host --self-test

# ARMv6 static (musl, soft-float), same family as the qualified receiver
python -m ziglang cc -target arm-linux-musleabi -mcpu=arm1136j_s -O2 -static \
    -o frank-airplay-backend frank_airplay_backend.c
```

Local build on 2026-12-22: zig 0.17.1 — host self-test PASS; ARMv6 static ELF32
size 1207164 sha256 98d454f5ea8f313d5d7ad6f57047e23e58a88c5d89cff9fb4c51612f9f86a0ae.
No flash, no device action, no Gate C.
