# Frank roadmap

This roadmap tracks only the current engineering process. Historical DeepSeek/Cherry plans are not inherited automatically.

## Priority 0 — M16.R.0259 reset-proof baseline — CLOSED

Accepted production baseline:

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

No further UART restoration, fast-init repair, raw NAND work or service-access work is required before AirPlay.

## Priority 1 — AirPlay Classic native integration — ACTIVE

Version plan:

```text
M16.R.0258 -> clean-root development baseline
M16.R.0259 -> accepted reset-proof root + quiet Sony CLI baseline
M16.R.0260 -> expected first AirPlay product integration, subject to Gate B/C
```

Current state:

```text
Classic transport/Shairport Sync 5.5.1       PASS
native 44.1 kHz                              PASS
EffectSound product route                    SUPERSEDED
native PARTY/AudioIn architecture            ACCEPTED TARGET
standalone-XIF model                         CLOSED
M16.R.0259 blocker                           CLEARED
FunctionStatus Gate A v5                     PHYSICAL PASS / CLOSED
PARTY lifecycle Gate B                       ACTIVE
first native PCM Gate C                      BLOCKED
```

### Gate A — CLOSED / PHYSICAL PASS

Accepted source guard:

```text
registry ID 95 = FUNCTION_OF_SYSCON
```

Physical observations:

```text
TV selected manually     -> 0x04 -> PASS
AUDIO selected manually  -> 0x09 -> PASS
```

This physically closes:

```text
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
```

Primary record:

```text
docs/worklog/2026-09-14-gateA-v5-physical-pass.md
```

Do not reopen standalone XIF emulation or `/proc/<pid>/mem` FunctionStatus reads without contradictory evidence.

### Gate B — PARTY lifecycle/source isolation — ACTIVE

Gate B contains **zero PCM**.

Required physical sequence after static command audit:

```text
1. manually select AUDIO
2. verify FUNCTION_OF_SYSCON = 0x09
3. configure native PARTY sample rate = 44.1 kHz
4. start PARTY listener lifecycle
5. read PARTY state
6. verify source remains AUDIO/0x09
7. stop PARTY
8. verify stopped/idle state
9. verify source remains AUDIO/0x09
```

Preferred control surface is the native in-process Sony `bdpprog` playback CLI:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

Before physical execution, exact argument syntax, state values and harmlessness of each command must be audited from the canonical `bdpprog`. No PCM helper/test command belongs in Gate B.

Acceptance criteria:

- no automatic source switch;
- PARTY lifecycle can start/stop in AUDIO without PCM;
- FunctionStatus stays `9` throughout;
- stop returns to a clean idle state;
- no audio is emitted;
- no persistent state is changed.

### Gate C — first native PCM — BLOCKED

Only after Gate B passes, feed a short controlled stream:

```text
LPCM stereo
16 bit
44.1 kHz
4 bytes/frame
```

Validate:

- correct speed/pitch;
- no physical RCA dependency;
- no output while TV/another function is selected;
- Sony `SOUND EFFECT` remains authoritative;
- native speaker distribution;
- clean stop/flush;
- no stale audio on later source changes.

### Production backend — after Gate C

- integrate Shairport callbacks directly;
- use Sony native buffer/backpressure;
- implement prepare/start/play/delay/flush/stop cleanly;
- keep AirPlay network session independent from manual source selection;
- discard stale audio when not on AUDIO;
- preserve the accepted 0259 telnet/CLI/quiet baseline;
- run long-duration/reconnection acceptance.

## Priority 2 — remaining legacy feature audit/reimplementation

After AirPlay Classic, independently evaluate historical features. Do not import old builds wholesale.

## Priority 3 — AirPlay 2

Only after Classic uses the accepted native audio backend.

## Priority 4 — additional modern media/network features

Candidates include Spotify Connect, exFAT, Samba/CIFS, DLNA renderer/native reuse, Miracast/Wi-Fi Direct and Bluetooth improvements when justified.

## Deferred audio refinements

Bass/LFE/crossover/EQ refinements remain deferred until the native main playback path is stable.
