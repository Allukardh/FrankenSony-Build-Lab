# Frank — canonical current state

**Canonical scope:** AirPlay work validated under the current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed device state:** custom M16.R.0260 (**LEGACY-UNAUDITED** as a firmware implementation).  
**Static reverse baseline:** exact M16.R.0257 binaries/modules plus real-device runtime checks.  
**Current priority:** AirPlay Classic through the native Sony audio path.

> This is the restart point. In a new session, read this file and the latest `docs/worklog/` entry before retrieving archived chats.

## 1. Closed product-level results

### AirPlay Classic transport — PASS

**[RUNTIME✓] [PHYSICAL✓]** Shairport Sync 5.5.1 Classic is stable on Frank. Connect/play, pause/resume, seek/track navigation and reconnect passed. The decisive old-platform fix was mbedTLS entropy through `/dev/urandom`.

```text
TEST5 artifact SHA256
c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e

TEST5 config SHA256
1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

Do not reopen Classic protocol/mDNS/TLS/PIN/Apple-Challenge hypotheses without contradictory evidence.

### Native 44.1 kHz — PASS

**[FIRMWARE✓] [RUNTIME✓]** Sony `SE_DEFAULT_FS` selector `0x00200152` accepts value `4` for 44.1 kHz and runtime clock probing measured approximately 44.1 kframes/s. “Frank is fixed at 48 kHz” is superseded.

### EffectSound/AudMix — LAB PASS, PRODUCT SUPERSEDED

**[PHYSICAL✓] [SUPERSEDED]** EffectSound can carry PCM but does not behave like a native source under Sony SOUND EFFECT/speaker processing. It is laboratory evidence only, not final AirPlay ingress.

Golden reference:

```text
iPhone -> LG OLED C2 AirPlay -> ARC/optical -> Frank native input -> Sony processing -> speakers
```

## 2. Native product architecture — PARTY inside AudioIn/MPC

Static reverse proves:

```text
PB_MEDIA_AUDIO_PARTY = 29
  -> pb_start_media_playback()
  -> global SOUND EFFECT policy configured
  -> pb_start_audio_in_playback()
  -> LPCM / stereo / 16-bit / PARTY sample rate
  -> normal playback manager ownership
  -> CLpAudioInMediaManager
  -> PARTY branch
  -> physical input switch deliberately skipped
  -> native AudioIn/MPC continues
```

Consequences:

- PARTY is Sony's software AudioIn producer, not the late EffectSound path;
- PARTY PCM is interleaved S16 stereo, 4 bytes/frame;
- 44.1 kHz is a native PARTY rate;
- PARTY does not require physical RCA/LINEIN selection;
- `bdpprog` remains playback/MPC owner.

Detailed static anchors: `diagnostics/xif-party-probe/REVERSE_NOTES.md`.

## 3. Source policy

**[DESIGN]** AirPlay belongs exclusively to user-selected **AUDIO**.

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

No automatic source switching. Outside AUDIO, future backend code must not make AirPlay audible and must not accumulate stale PCM for a later burst.

## 4. Standalone XIF investigation — CLOSED AS SIMPLE PROCESS MODEL

Correct Sony client library path:

```text
/usr/local/lib/libX2.so
```

Static registry/API reverse remains valid, including `Info`, `Playback`, `Party`, `Event`, generated `GetIF<>` construction and cleanup rules. What is closed is the assumption that an arbitrary independent process can initialize `libX2.so` as if it were Sony's already initialized `bdpprog` host.

### Gate A v1

Real TV run with eager binding:

```text
DLOPEN_FAIL ... undefined symbol: sqlite3_bind_int
RC=10
```

### Gate A v2

`RTLD_LAZY | RTLD_GLOBAL` crossed the loader but entered XIF initialization and segfaulted:

```text
STAGE=XIF_INITIALIZE
Segmentation fault
RC=139
```

### Gate A v3

Physical mapping proved:

```text
LIBX2_BASE=0x40163000
XIF_INIT_PTR=0x4048f92c
0x4048f92c - 0x40163000 = 0x0032C92C
```

`0x0032C92C` is exactly static `xXIF::initialize()` in the M16.R.0257 `libX2.so`.

### Host-runtime cause — STATIC CLOSED

Early `xXIF::initialize()` reaches host symbols exported by `bdpprog`, not supplied by another plausible Sony shared library:

```text
sPL_InitializeMutex(...)
sRM_GetGlobalUniqueMsgGrpName(...)
sMsg::CreateMsgQueue(...)
```

The first is a trivial pthread wrapper; `sRM` and `sMsg` enter genuine Sony shared-state/message infrastructure. Do not fabricate those semantics.

Exact Frank pthread runtime:

```text
/lib/libpthread-2.12.2.so
/lib/libpthread.so.0 -> libpthread-2.12.2.so
pthread_mutex_init@@GLIBC_2.4
```

### Gate A v4 host-boundary diagnostic — PHYSICAL PASS

Accepted artifact:

```text
CI run        34702719216
artifact      10300334959
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256    6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Real Frank, still manually on TV:

```text
GATE_A_SHA256=6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
GATE_A_CRASH_DIAGNOSTICS=ARM_PC_LR
STAGE=DLOPEN_LIBPTHREAD
FRANK_PTHREAD=/lib/libpthread.so.0
PTHREAD_MUTEX_INIT_PTR=0x4016ac6c
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
GATE_A_HOST_SHIM_BOUNDARY=1
STAGE=DLOPEN_LIBX2
DLOPEN_OK handle=0x433e8
STAGE=DLSYM_XIF_API
LIBX2_BASE=0x40183000
XIF_INIT_PTR=0x404af92c
GETIF_INFO_PTR=0x40420b54
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex

GATE_A_HOST_RUNTIME_BOUNDARY
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
GATE_A_HOST_RUNTIME_BOUNDARY_END
RC=90
```

**[PHYSICAL✓] diagnostic PASS:** no crash; the exact predicted genuine `bdpprog` host boundary was reached. `RC=90` is the probe's deliberate stop, not a Sony error. No FunctionStatus, AUDIO selection, PARTY lifecycle or PCM occurred.

Decision: **do not extend the standalone-XIF shim**. Investigate native host-context surfaces instead.

Detailed post-v4 architecture note: `docs/airplay/HOST_CONTEXT_BRIDGE.md`.

## 5. New preferred source guard — `_u1_Func_Status`

Official M16.R.0257 `bdpprog` exports the direct current-function state:

```text
_u1_Func_Status @ 0x018E3823, size 1
```

Official functions around it:

```text
info_function_of_syscon_get                0x0057DF64
info_function_of_syscon_set                0x0057DE90
_playback_get_function_flash_value_syscon  0x00564B1C
d_rw_registry                              0x00795C58
d_ifcon_set_function_syscon                0x00798A54
```

The getter reads registry ID `95` and uses `_u1_Func_Status` as fallback; the setter updates the byte before propagating the function to syscon.

This creates a safer Gate A candidate: read exactly one byte from the already-running `bdpprog` process, read-only, after proving the installed executable identity.

### Historical patched binary cross-check

Official baseline:

```text
size    25946932
SHA256  4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
```

Preserved historical `bdpprog_patched`:

```text
size    25946932
SHA256  8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
```

Only 16 bytes differ: a four-byte branch at `main` (`0x00F66424`) plus a 12-byte trampoline at `0x00AA79B0`. No section layout changed, and both binaries still export:

```text
_u1_Func_Status @ 0x018E3823
```

This is useful evidence but does **not** prove the installed M16.R.0260 is exactly that preserved patch. Read the real Frank executable SHA before using the address.

## 6. New preferred PARTY control surface — Sony's native service CLI

`playback_cli_attach_cmd_tbl()` @ `0x0058EC84` attaches a real CLI tree rooted at `playback`.

The native `party` subtree includes:

```text
playback party party_listener_start
  -> _playback_cli_party_listener @ 0x0058D348
  -> pbk_party_listener_start()

playback party party_stop
  -> _playback_cli_party_stop @ 0x0058D328
  -> pb_party_send_stop_internal_msg()

playback party get_party_state
  -> _playback_cli_get_party_state @ 0x0058D2D0

playback party party_set_sample_rate
  -> _party_set_sample_rate @ 0x0058D2A0
  -> config_party_audio_frequency_set()
```

These commands execute inside the already initialized Sony host, avoiding the standalone-XIF runtime problem. They are a **candidate Gate B control plane**, not yet authorized for physical PARTY execution.

## 7. Native USB service CLI — STATIC REVALIDATED

Fresh reverse reconfirms:

```text
runtime CLI device       /dev/drvcli
USB serial device        /dev/ttyUSB0
driver prefix            pl2303
serial rule              5555555 + eighth digit 0..9
recommended serial       55555550
handshake                 Snmk2bp   (exact 7 ASCII bytes, no CR/LF)
success prompt            USB-CLI Enabled / Command>
```

The hotplug path itself calls the native parser with:

```text
Open /dev/ttyUSB0 w
Close /dev/ttyUSB0 w
```

Historical exact M16.R.0257 evidence additionally closed 115200 8N1, no RTS/CTS, noncanonical/no-echo, `VMIN=1`, `VTIME=0`.

### Persistent safety gate

USB CLI also checks persistent registry bytes before opening. Historical exact mapping:

```text
0x1F -> fast_init_param + 0x142
0x20 -> fast_init_param + 0x143
0x21 -> fast_init_param + 0x144
0x58 -> fast_init_param + 0x3E5
```

Official baseline contains zeroes; current Frank state is unknown. **Do not clear/write these values without explicit user authorization.**

## 8. Runtime gates now

### Gate A — source guard — ACTIVE, REDESIGNED

Final acceptance remains:

```text
TV    -> 4
AUDIO -> 9
```

The old external-XIF implementation path is closed. Current direction:

```text
identify exact running bdpprog
 -> validate _u1_Func_Status address against that binary
 -> narrow read-only observation of one byte
 -> TV=4
 -> manual AUDIO selection
 -> AUDIO=9
```

No PARTY and no PCM during Gate A.

### Gate B — lifecycle/source isolation, zero PCM — BLOCKED

The old Gate B artifact is superseded for physical use. Future Gate B should preferentially use the in-process Sony CLI only after Gate A and CLI access semantics are closed.

Intended lifecycle still:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz
 -> start
 -> verify AUDIO(9)
 -> PARTY STOP(0)
 -> verify AUDIO(9)
 -> exit
```

### Gate C — PCM / SOUND EFFECT — BLOCKED

No PCM path is authorized yet. CLI test data commands are not automatically a product streaming interface.

## 9. Closed routes / non-goals

Do not reopen without contradictory evidence:

- AirPlay Classic protocol/mDNS/TLS/PIN;
- Apple-Challenge entropy issue;
- EffectSound as product architecture;
- “Frank only supports 48 kHz”;
- physical RCA selection as a PARTY requirement;
- simple independent `libX2.so` initialization as equivalent to `bdpprog` host context;
- “just preload another Sony .so” for XIF host runtime;
- inventing `sRM`/`sMsg` semantics;
- old pre-v4 Gate B artifact for physical use.

## 10. Legacy firmware boundary

M16.R.0260 is installed and useful as the current access environment, but historical 0258/0259/0260 changes are **LEGACY-UNAUDITED**. In particular, old root/telnet work modified `bdpprog`; therefore the installed executable must be identified before any absolute-address source-state probe.

Full legacy firmware audit/rebuild remains deferred until AirPlay acceptance.

## 11. Exact next action — READ-ONLY ENVIRONMENT PRECHECK

On the real Frank, still on TV:

```text
1. locate exactly one running bdpprog PID from /proc;
2. hash /usr/local/bin/bdpprog;
3. resolve /proc/<pid>/exe when available;
4. list /dev/drvcli and /dev/ttyUSB0;
5. do not read process memory yet;
6. do not switch to AUDIO yet;
7. do not issue PARTY or service-CLI commands.
```

After the real `bdpprog` SHA is matched to an audited binary, build/audit the minimal read-only `_u1_Func_Status` Gate A probe.

Latest physical log: `docs/worklog/2026-09-12-gateA-runtime.md`.  
Host-context architecture detail: `docs/airplay/HOST_CONTEXT_BRIDGE.md`.
