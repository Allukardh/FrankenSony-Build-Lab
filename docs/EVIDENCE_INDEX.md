# Frank evidence index

This index connects canonical conclusions to repository artifacts and external exact binaries that support them. Consult `docs/CANONICAL_STATE.md` first; workflow filenames alone do not define current project state.

## AirPlay Classic transport — accepted

- `runtime/frank-airplay-test5.sh` — accepted Classic transport stage.
- `.github/workflows/frank-shairport-551-classic-test5.yml` — accepted build workflow.
- earlier Classic workflows/patches remain historical evidence only.

Frozen hashes:

```text
TEST5 artifact SHA256
c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e

TEST5 config SHA256
1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

## EffectSound / clock evidence — lab only

- `diagnostics/clock-probe/`
- `.github/workflows/frank-clock-probe.yml`
- `diagnostics/default-fs/`
- `.github/workflows/frank-default-fs.yml`
- `runtime/frank_airplay_feeder_v4b.c` and related workflows — historical EffectSound feeder evidence only.

Product route through EffectSound is superseded.

## PARTY / native AudioIn architecture

Primary notes:

- `diagnostics/xif-party-probe/REVERSE_NOTES.md` — static AudioIn/PARTY/XIF anchors.
- `docs/airplay/HOST_CONTEXT_BRIDGE.md` — current post-v4 host-context architecture evidence.
- `docs/worklog/2026-09-12-gateA-runtime.md` — physical Gate A sequence.

Static accepted conclusions:

```text
PB_MEDIA_AUDIO_PARTY = 29
PARTY -> native AudioIn/MPC
PARTY skips physical-input switch
PARTY LPCM = S16 stereo, 4 bytes/frame
PARTY supports native 44.1 kHz
FunctionStatus TV=4 / AUDIO=9
```

## Gate A standalone-XIF investigation — CLOSED AS SIMPLE PROCESS MODEL

### v1

`RTLD_NOW` failed on `sqlite3_bind_int` before XIF initialization.

### v2

`RTLD_LAZY | RTLD_GLOBAL` crossed `dlopen()` but segfaulted during XIF initialization.

### v3

Physical mapping proved:

```text
XIF_INIT_PTR - LIBX2_BASE = 0x0032C92C
```

exactly matching static `xXIF::initialize()`.

### v4 — accepted host-runtime boundary diagnostic

Source/build artifacts:

- `diagnostics/xif-party-probe/frank_xif_gateA_status.c`
- `diagnostics/xif-party-probe/GATE_A_STATUS_README.md`
- `.github/workflows/frank-xif-gateA-status.yml`

Identity:

```text
CI run      34702719216
artifact    10300334959
ZIP SHA256  23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256  6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Independent artifact audit passed ARMv6/EABI5/soft-float, `/lib/ld-linux.so.3`, `GLIBC_2.4`, only `libc+libdl`, exact Frank pthread runtime loading, exact `libX2` path, required host symbols, and absence of Party/Playback/PCM capability.

Physical Frank output reached the deliberate host boundary exactly:

```text
FRANK_PTHREAD=/lib/libpthread.so.0
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
RC=90
```

Classification: **[PHYSICAL✓] diagnostic PASS**. No crash, FunctionStatus, AUDIO, PARTY or PCM. This disproves simple standalone-process equivalence to the already initialized `bdpprog` host.

Do not extend the shim by fabricating `sRM` or `sMsg` semantics.

## Gate A replacement candidate — direct `bdpprog` function state

Exact official M16.R.0257 symbols:

```text
_u1_Func_Status                         0x018E3823 size 1
info_function_of_syscon_get             0x0057DF64
info_function_of_syscon_set             0x0057DE90
_playback_get_function_flash_value_syscon 0x00564B1C
```

The direct state byte is now the preferred read-only source-guard candidate.

### Exact external binaries

Official M16.R.0257 `bdpprog`:

```text
size    25946932
SHA256  4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
Drive ID 1OI6pMk4rptjCSX9c0kJo6JUTOa0Ztfvh
```

Historical preserved `bdpprog_patched`:

```text
size    25946932
SHA256  8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
Drive ID 1-2ANRzxq79dFuPhTYV3wlLqP1UTH55gA
```

Byte comparison: only 16 changed bytes, at file offsets `0x00A9F9B0` (12 bytes) and `0x00F5E424` (4 bytes), corresponding to VAs `0x00AA79B0` and `0x00F66424`. No section layout changed. Both binaries export `_u1_Func_Status @ 0x018E3823`.

This is supporting evidence only until the currently installed M16.R.0260 `bdpprog` SHA is read from the real device.

## Native Sony PARTY service CLI — current control-plane candidate

`playback_cli_attach_cmd_tbl()` @ `0x0058EC84` attaches the `playback` tree. Exact PARTY children include:

```text
playback party party_listener_start  -> 0x0058D348 -> pbk_party_listener_start
playback party party_stop            -> 0x0058D328 -> pb_party_send_stop_internal_msg
playback party get_party_state       -> 0x0058D2D0
playback party party_set_sample_rate -> 0x0058D2A0 -> config_party_audio_frequency_set
```

This is preferred for future Gate B investigation because the handlers run inside the native initialized `bdpprog` process.

No PARTY CLI command has yet been physically authorized/executed in this phase.

## Native USB CLI evidence

Fresh static revalidation:

```text
/dev/drvcli
/dev/ttyUSB0
pl2303
serial prefix 5555555 + eighth digit 0..9
recommended 55555550
handshake Snmk2bp, no CR/LF
success: USB-CLI Enabled / Command>
```

The hotplug path invokes native commands:

```text
Open /dev/ttyUSB0 w
Close /dev/ttyUSB0 w
```

Historical raw source retained in Drive:

```text
FrankenSony_Fase0_USB_CLI_Evidence_2026-08-30.md
Drive ID 1zvlSGsp_a73IBQdPoirvF0-qvOqQAind
```

Its 115200/8N1/no-RTSCTS and registry mapping details are supporting evidence; promoted current conclusions live in `docs/airplay/HOST_CONTEXT_BRIDGE.md`.

Persistent USB-CLI registry values must not be written/cleared without explicit authorization.

## Gate B — BLOCKED / OLD ARTIFACT SUPERSEDED PHYSICALLY

Historical pre-v4 lifecycle artifact:

```text
CI run      34677050588
artifact    10292877505
ZIP SHA256  ec40b526c92d28c93e84e35a8813a4d88976be8b72801f8948fe93003c690641
ELF SHA256  1571c22dc2709aa1884e84fe99a31bef85a584829c49120c38f74a94406b109d
```

Useful as source/build history only. Do not stage/run it. Gate B must be redesigned around the proven source guard and host-context control path.

## Current workflow status

```text
CURRENT PHYSICAL WORK
  read-only bdpprog identity/environment precheck
  then redesigned Gate A source-state observation

CLOSED DIAGNOSTIC
  frank-xif-gateA-status.yml v4 -> RC=90 host boundary PASS

BLOCKED / REDESIGN REQUIRED
  frank-xif-party-probe.yml

VALIDATED SUPPORTING
  frank-shairport-551-classic-test5.yml
  frank-clock-probe.yml
  frank-default-fs.yml

HISTORICAL / SUPERSEDED PRODUCT ROUTE
  older Classic workflows
  EffectSound feeder workflows
```

## Drive / archive policy

Large/proprietary exact binaries and raw historical material remain in Google Drive. GitHub `main` documentation and referenced evidence are canonical. Drive is artifact exchange + raw historical archive, not a competing live changelog.
