# Frank roadmap

This roadmap tracks only the current engineering process. Historical DeepSeek/Cherry plans are not inherited automatically.

## Priority 0 — M16.R.0259 clean-root + quiet persistent Sony CLI

### Completed physical foundation

The installed M16.R.0258 r3 baseline is accepted for:

```text
clean Sony M16.R.0257-derived runtime
persistent direct-root telnet TCP/23
normal Sony UI/runtime
```

Global UART root cause is proved and physically repaired through the native Sony registry path:

```text
NMS_OUTPUT = 1 -> quiet global UART
NMS_INPUT  = 0 -> retain Sony service-CLI RX
```

A true AC cold boot restored the original-like quiet UART shape while root telnet remained functional.

Fresh `bdpprog` reverse and physical RAM probes then proved:

```text
Ctrl+C              PASS
bp2012somt80         PASS
CLI authenticated   PASS
```

The hidden piece was TX. A RAM-only experiment proved that routing only `cli_boot_print_str()` through:

```text
SerPrintStr -> /dev/drv_uart2
```

provides visible `Command>` and service-command responses without restoring the old kernel/UI/menu flood.

### M16.R.0259 candidate

Persistent solution is one ARM instruction replacement in the canonical r3 `bdpprog`:

```text
file offset 0x00F5E90C
01 00 00 0A -> 00 00 A0 E1
BEQ common_TX -> NOP/fall-through to SerPrintStr
```

Reproducible tooling:

```text
patches/quiet-cli/
```

Candidate:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,057
SHA256  804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
MD5     b99a06a89e06d20dbec7832c1c2f87cc
```

Status:

```text
offline build/audit = PASS
physical package acceptance = PENDING
```

### Immediate physical gate

After operator-authorized normal Sony update installation:

```text
boot with full UART capture
 -> no global Linux/userspace/menu flood
 -> TCP/23 direct root #
 -> running bdpprog MD5 362dd6cac3be66fbc9d06616576a7846
 -> Ctrl+C -> visible Password:
 -> bp2012somt80 -> visible Command>
 -> setreg_rw r NMS_OUTPUT -> visible response
 -> operate menus/source/volume -> no former flood
 -> true AC cold boot
 -> repeat quiet + root + CLI checks
```

Only then promote M16.R.0259 to canonical production baseline.

### Factory Init boundary

A true Sony Factory Init can change fast-init values. The 0259 package intentionally does not auto-write persistent Sony configuration.

After any true Factory Init, re-read:

```text
NMS_OUTPUT
NMS_INPUT
```

and, only if necessary, restore the project contract through native `setreg_rw`:

```text
NMS_OUTPUT = 1
NMS_INPUT  = 0
```

then read back and cold boot.

A normal firmware update/reboot/AC cycle is not a Factory Init.

## Priority 1 — AirPlay Classic native integration

Version plan after 0259 acceptance:

```text
M16.R.0258 -> clean-root baseline
M16.R.0259 -> root + quiet persistent Sony CLI
M16.R.0260 -> expected AirPlay product integration
```

Current AirPlay state:

```text
Classic transport/Shairport 5.5.1 PASS
native 44.1 kHz PASS
EffectSound product route SUPERSEDED
native PARTY/AudioIn architecture PASS
standalone-XIF model CLOSED by physical host-boundary evidence
FunctionStatus Gate A v5 SOURCE/BUILD READY
M16.R.0259 physical acceptance CURRENT BLOCKER
```

### Gate A — read-only source identification

Goal:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

The v5 design resolves `_u1_Func_Status` from the running ELF symbol table and reads one byte read-only. It has no XIF, process write, PARTY or PCM capability.

Run only after 0259 physical acceptance.

### Gate B — PARTY lifecycle/source isolation

Goal:

```text
AUDIO(9) guard
 -> configure PARTY 44.1 kHz
 -> start
 -> verify AUDIO(9)
 -> PARTY STOP
 -> verify AUDIO(9)
 -> exit
```

No PCM.

### Gate C — first native PCM

Feed a short controlled LPCM stereo 16-bit / 44.1 kHz stream through PARTY while AUDIO is selected.

Validate:

- clean speed/pitch;
- no physical RCA dependency;
- no output while TV/another function is selected;
- SOUND EFFECT behavior;
- native speaker distribution;
- clean stop/flush.

### Production backend

After Gate C:

- integrate Shairport callbacks directly;
- use Sony buffer/backpressure information;
- implement prepare/start/play/delay/flush/stop cleanly;
- keep AirPlay session independent from manual source selection;
- drop stale audio when not on AUDIO;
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
