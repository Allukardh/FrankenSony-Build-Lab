# Frank roadmap

This roadmap tracks only the current engineering process. Historical DeepSeek/Cherry plans are not inherited automatically.

## Priority 0 — M16.R.0259 reset-proof baseline — CLOSED

The final accepted physical baseline is:

```text
M16.R.0259
Sony M16.R.0257-derived runtime
+ persistent direct-root telnet
+ global UART flood forced OFF in kernel
+ Sony service-CLI RX forced ON in kernel
+ Sony service-CLI TX forced through SerPrintStr -> /dev/drv_uart2
+ true Factory Init survival
```

Canonical updater:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

Physical acceptance is complete:

```text
normal update/boot                   PASS
true AC cold boot                    PASS
true Sony Factory Init               PASS
post-reset AC cold boot              PASS
direct-root telnet                   PASS
Ctrl+C/password/Command>             PASS
service-command output               PASS
former global UART flood             ABSENT
manual NMS repair after reset        NOT REQUIRED
```

The earlier CLI-TX-only 0259 package (`SHA256 804886a0...`) is superseded and must not be flashed.

No further UART restoration, fast-init repair, raw NAND work or service-access work is required before AirPlay.

Primary acceptance record:

```text
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
```

## Priority 1 — AirPlay Classic native integration — ACTIVE

Version plan:

```text
M16.R.0258 -> clean-root development baseline
M16.R.0259 -> accepted reset-proof root + quiet Sony CLI baseline
M16.R.0260 -> expected first AirPlay product integration, subject to Gate A/B/C results
```

Current AirPlay state:

```text
Classic transport/Shairport Sync 5.5.1       PASS
native 44.1 kHz                              PASS
EffectSound product route                    SUPERSEDED
native PARTY/AudioIn architecture            ACCEPTED TARGET
standalone-XIF model                         CLOSED by physical host-boundary evidence
M16.R.0259 blocker                           CLEARED
FunctionStatus Gate A v5                     ACTIVE
```

### Gate A v1-v4 — CLOSED history

The independent `libX2.so` approach was progressively diagnosed through v1-v4.

The decisive v4 physical result reached the first complex Sony host-runtime boundary:

```text
sRM_GetGlobalUniqueMsgGrpName
```

This proved that a standalone client cannot safely reproduce the initialized `bdpprog` host context merely by loading `libX2.so` and shimming trivial wrappers.

Do not extend the old shim by inventing `sRM`/`sMsg` semantics. Do not rerun v4.

See:

```text
docs/worklog/2026-09-12-gateA-runtime.md
```

### Gate A v5 — FunctionStatus read-only source semantics — ACTIVE

Goal:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

The architecture pivot identified a native host surface inside the already initialized Sony process:

```text
info_function_of_syscon_get() @ 0x0057DF64
```

Gate A v5 must remain narrow and read-only. It may identify/read the host's current FunctionStatus state, but it must not:

```text
write process state
switch source automatically
start/stop PARTY
inject PCM
recreate standalone XIF
```

Physical sequence to close Gate A v5:

```text
1. manually select TV
2. run the read-only v5 observation
3. require FunctionStatus = 4
4. manually select AUDIO
5. run the same read-only observation
6. require FunctionStatus = 9
```

Only after both values are physically validated is FunctionStatus accepted as the product source guard.

### Gate B — PARTY lifecycle/source isolation

After Gate A v5 closes:

```text
AUDIO(9) guard
 -> configure PARTY 44.1 kHz
 -> start
 -> verify AUDIO(9)
 -> PARTY STOP
 -> verify AUDIO(9)
 -> exit
```

No PCM yet.

The native `bdpprog` playback CLI / PARTY handlers discovered during the Gate A pivot are the preferred host-context control surface unless newer evidence gives a better one.

### Gate C — first native PCM

Feed a short controlled LPCM stereo 16-bit / 44.1 kHz stream through PARTY while AUDIO is manually selected.

Validate:

- correct speed/pitch;
- no physical RCA dependency;
- no output while TV/another function is selected;
- SOUND EFFECT behavior;
- native speaker distribution;
- clean stop/flush;
- no stale audio on later source changes.

### Production backend

After Gate C:

- integrate Shairport callbacks directly;
- use Sony buffer/backpressure information;
- implement prepare/start/play/delay/flush/stop cleanly;
- keep AirPlay session independent from manual source selection;
- drop stale audio when not on AUDIO;
- preserve the accepted 0259 telnet/CLI/quiet baseline;
- long-run/reconnection acceptance.

Declare AirPlay Classic complete only when the criteria in `docs/airplay/README.md` pass.

## Priority 2 — remaining legacy feature audit/reimplementation

After AirPlay Classic, independently evaluate whether any historical features deserve reimplementation. Do not import old 0258/0259/0260 implementations wholesale.

Candidates include:

- Sony endpoint/update policy;
- region behavior;
- security hardening;
- other historical temporary/debug changes.

See `docs/legacy/README.md`.

## Priority 3 — AirPlay 2

Only after Classic uses the accepted native audio backend. Validate protocol, timing and rates independently.

## Priority 4 — additional modern media/network features

Candidates:

- Spotify Connect;
- exFAT;
- Samba/CIFS;
- DLNA renderer/native reuse;
- Miracast/Wi-Fi Direct/Bluetooth improvements when justified.

Each future feature gets its own evidence and acceptance gate.

## Deferred audio refinements

Bass/LFE/crossover/EQ refinements remain deferred until the native main playback path is stable.
