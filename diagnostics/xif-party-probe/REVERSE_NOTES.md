# XIF / PARTY / AudioIn reverse notes — M16.R.0257

Status: static + physical evidence for Frank's native AirPlay ingress candidate. Addresses below belong to the exact M16.R.0257 baseline and must not be reused on another binary without identity/layout validation.

## Product invariant

AirPlay belongs to user-selected **AUDIO**. It must not auto-switch source and must never become audible on TV/ARC/optical or another Frank function. Target ingress is Sony's software PARTY producer inside native AudioIn/MPC, not EffectSound/AudMix.

## Native function routing

`pb_func_trans_refresh_proc()` @ `0x0057D620` proves:

```text
FunctionStatus 4 -> AudioIn table 2 -> TV
FunctionStatus 9 -> AudioIn table 1 -> AUDIO
```

AUDIO remains the user-visible slot.

## PARTY playback construction

`pbk_party_listener_start()` @ `0x00583058`:

- zeroes the 168-byte start structure;
- media type `29` at stack `+0x08`;
- input-table value `1` at stack `+0x74`;
- submits through `pb_send_appmsg()` @ `0x005913E0`.

It does not directly set FunctionStatus.

## PARTY reaches common AudioIn playback

`pb_start_media_playback()` @ `0x005A56F4`:

1. calls global `a_cfg_sound_effect_logic_playback()` @ `0x00549154` before media dispatch;
2. media `25`, `28`, `30` enter common AudioIn block `0x005A5C64`;
3. media `29` (PARTY) enters `0x005A5C14` then falls through to the same common block;
4. common block calls `pb_start_audio_in_playback()` @ `0x00599AC8`.

Therefore PARTY is upstream of the common Sony playback/SOUND EFFECT path, not a late output injection.

## PARTY stream description

Inside `pb_start_audio_in_playback()` media `29` branch @ `0x00599C64`:

```text
channel mode = 6 -> stereo
codec mode   = 4 -> LPCM
sample rate  = current PARTY frequency
sample size  = 16 bit
valid        = 1
```

Software PARTY samples are interleaved S16 stereo:

```text
4 bytes/frame = 16-bit L + 16-bit R
```

Native PARTY frequency enum:

```text
0 = 32000
1 = 44100
2 = 48000
```

Classic AirPlay maps naturally to enum `1` / 44.1 kHz.

## PARTY deliberately skips physical input selection

`CLpAudioInMediaManager::fgIsMediaAudioParty()` @ `liblp.so:0x003DA07C` is exactly `media == 29`.

`CLpAudioInMediaManager::mrSwitchAudioInput()` @ `0x003DA090` has physical, USB and PARTY branches. The PARTY branch around `0x003DA3A4` returns success without calling `CLpAudioInMpcWrapper::mrSwitchAudioInput()`.

Physical-input wrapper `CLpAudioInMpcWrapper::mrSwitchAudioInput()` @ `0x003FDADC` maps input selectors and sends MPC command `39`; PARTY skips it.

This is the key static proof that PARTY can occupy the native AudioIn/MPC path without selecting RCA/LINEIN/TV/HDMI as a physical producer.

## XIF library and registry

Exact rootfs client path:

```text
/usr/local/lib/libX2.so
```

`/usr/lib/libX2.so` is superseded/wrong.

Static XIF registry @ `libX2.so:0x00381C7C`, 35 records x 104 bytes:

```text
Party     index 11  identity 0.0  comm 1  endpoint STAR
Playback  index 19  identity 0.0  comm 1  endpoint STAR
Event     index 20  identity 0.0  comm 1  endpoint STAR
Info      index 21  identity 0.0  comm 1  endpoint STAR
```

Relevant exported API includes initialize/finalize, GetIF Info/Playback, Party frequency/backpressure/direct/shared output and stop.

## Generated `GetIF<>` construction / ownership

`GetIF<xXIF_CStubInfo>()` @ `0x0029DB54`, static-list path:

```text
find 104-byte service record
 -> endpoint @ +0x20, communication type @ +0x1c
 -> operator new
 -> generated one-argument ctor(endpoint)
 -> postConstructor(errorHandler, communicationType)
 -> GetInterface()
```

Cleanup distinction:

- successfully acquired interface -> `xXIF::ReleaseIF()`;
- pre-registration `GetInterface()` failure -> generated deleting destructor directly.

`ReleaseIF()` @ `0x0032C898` does bookkeeping and dispatches deleting destructor through vtable `+0x14`; Party resolves that slot to `_ZN15xXIF_CStubPartyD0Ev` @ `0x00377694`.

## Standalone XIF physical investigation

The API/registry are real, but real-device testing proved an external process does not inherit the complete runtime context supplied by Sony's `bdpprog` executable.

### v1 — eager loader

```text
DLOPEN_FAIL ... undefined symbol: sqlite3_bind_int
RC=10
```

### v2 — lazy loader

`RTLD_LAZY | RTLD_GLOBAL` crossed `dlopen()`, then:

```text
STAGE=XIF_INITIALIZE
Segmentation fault
RC=139
```

### v3 — exact address proof

```text
LIBX2_BASE=0x40163000
XIF_INIT_PTR=0x4048f92c
0x4048f92c - 0x40163000 = 0x0032C92C
```

This exactly matches static `xXIF::initialize()`.

## `xXIF::initialize()` host ABI boundary

`xXIF::initialize()` @ `0x0032C92C` calls early infrastructure including:

```text
xString::Initialize()                  0x0032F518
xXIF_ShAllocator::Initialize()         0x0032E66C
npCoreMutex_Create()                   0x001D24C8
xXIF_CStubCBHandler::GetInstance()     0x0033356C
xXIF_CStubCBHandler::Initialize()      0x003335F8
```

First relevant host imports:

```text
sPL_InitializeMutex
sRM_GetGlobalUniqueMsgGrpName
sMsg::CreateMsgQueue
```

They are undefined in `libX2.so` and exported by `bdpprog`. Plausible shared libraries (`libposlib`, `libipcdso`, `libppl`, `libmss`, `libmtk_rpcipc`, `liblp`) do not export this host ABI.

Exact trivial wrappers in `bdpprog`:

```text
sPL_InitializeMutex @ 0x0079CAA8
  pthread_mutex_init(mutex, NULL)
  return 0

sPL_Malloc @ 0x0079C3C0 -> malloc
sPL_Free   @ 0x0079C3CC -> free
```

Complex boundaries:

```text
sRM_GetGlobalUniqueMsgGrpName @ 0x007A1694
  -> Sony critical sections/process identity/sRM_SharedMem/global IDs

sMsg::CreateMsgQueue @ 0x007C4C28
  -> Sony sMsg queue-pool infrastructure
```

Do not fake these complex semantics.

## Exact Frank pthread ABI

Rootfs:

```text
/lib/libpthread-2.12.2.so
/lib/libpthread.so.0 -> libpthread-2.12.2.so
```

Exact binary exports:

```text
pthread_mutex_init@@GLIBC_2.4
__pthread_mutex_init@@GLIBC_2.4
```

## Gate A v4 — host boundary PHYSICAL PASS

Accepted build:

```text
CI run        34702719216
artifact      10300334959
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256    6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Real Frank, manually on TV:

```text
FRANK_PTHREAD=/lib/libpthread.so.0
PTHREAD_MUTEX_INIT_PTR=0x4016ac6c
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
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

Classification: **PHYSICAL diagnostic PASS**. The predicted real host boundary was reached without crash. No FunctionStatus, AUDIO selection, PARTY or PCM occurred.

**Closed conclusion:** simple standalone `libX2.so` process equivalence to `bdpprog` is disproved. v4 must not be rerun and the shim must not grow into a synthetic Sony runtime.

## Direct current-function state inside `bdpprog`

A cleaner Gate A source guard exists in the host process itself.

Exact ELF symbol:

```text
_u1_Func_Status @ 0x018E3823, size 1
```

Adjacent symbols:

```text
0x018E381E  _b_is_First_IFcon_Func_Factor_Gmd_Get
0x018E381F  _u1_IFcon_Factor
0x018E3820  _u1_IFcon_Func_Status
0x018E3821  _b_is_First_IFcon_Func_Gmd_Get
0x018E3822  _u1_IFcon_Func_Cmd
0x018E3823  _u1_Func_Status
0x018E3824  _u1_Func_Syscon_Factor
```

Relevant host functions:

```text
info_function_of_syscon_get                 0x0057DF64
info_function_of_syscon_set                 0x0057DE90
_playback_get_function_flash_value_syscon   0x00564B1C
d_rw_registry                               0x00795C58
d_ifcon_set_function_syscon                 0x00798A54
```

Getter reads registry ID `95` and uses `_u1_Func_Status` as fallback; setter updates `_u1_Func_Status` before propagating to syscon.

Known function values remain TV=4 and AUDIO=9.

### Installed-binary identity requirement

Official baseline:

```text
size    25946932
SHA256  4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
```

Historical preserved patched binary:

```text
size    25946932
SHA256  8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
```

Only 16 bytes differ:

```text
file 0x00A9F9B0 / VA 0x00AA79B0 : 12-byte trampoline
file 0x00F5E424 / VA 0x00F66424 : branch at main entry
```

No section layout changed and both binaries export `_u1_Func_Status @ 0x018E3823`.

Do not assume installed 0260 matches either one until the real `/usr/local/bin/bdpprog` SHA is read.

## Native Sony PARTY CLI — preferred future Gate B control surface

`playback_cli_attach_cmd_tbl()` @ `0x0058EC84` attaches a real service CLI rooted at `playback`.

The `party` subtree includes:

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

Because handlers execute in the already initialized host, this is preferred over recreating XIF runtime externally for lifecycle control. No physical PARTY CLI command is authorized yet.

## Native CLI transport

Exact infrastructure includes:

```text
cli_init                         0x00F673B0
x_cli_attach_cmd_tbl             0x00F674B8
x_cli_parser                     0x00F6756C
c_cli_parser                     0x00F69804
linux_cli_init                   0x00F6660C
linux_create_mptool_cli_thread   0x00F66454
cli_get_char_USB                 0x00F67120
usb_print                        0x00F664B8
SetAccessRight                   0x00F7FD34
```

Fresh static USB proof:

```text
/dev/drvcli
/dev/ttyUSB0
pl2303
serial prefix 5555555 + eighth digit 0..9
recommended 55555550
handshake Snmk2bp (exact seven bytes, no CR/LF)
USB-CLI Enabled
Command>
```

Hotplug calls the native parser with:

```text
Open /dev/ttyUSB0 w
Close /dev/ttyUSB0 w
```

Historical exact M16.R.0257 analysis additionally closed 115200 8N1, no RTS/CTS, noncanonical/no-echo, VMIN=1, VTIME=0.

Persistent USB-CLI registry gates exist and must not be modified without explicit authorization.

## Current Gate A / Gate B state

### Gate A — ACTIVE, redesigned

Target remains:

```text
TV    -> 4
AUDIO -> 9
```

Preferred implementation direction:

```text
identify exact running bdpprog
 -> validate _u1_Func_Status address
 -> read one byte read-only from existing process
 -> TV observation
 -> manual AUDIO selection
 -> AUDIO observation
```

No PARTY or PCM during Gate A.

### Gate B — BLOCKED / old external-XIF artifact superseded

Future zero-PCM lifecycle should preferentially use native Sony CLI after source guard and CLI access semantics are closed:

```text
AUDIO(9) guard
 -> PARTY 44.1
 -> start
 -> verify AUDIO(9)
 -> stop
 -> verify AUDIO(9)
```

### Gate C — BLOCKED

PCM and SOUND EFFECT physical-quality testing remain unauthorized until Gates A and B pass.

## Current conclusion

- Native PARTY/AudioIn architecture: **PASS static**.
- XIF registry/stub construction: **PASS static**.
- simple external-XIF host equivalence: **DISPROVED physical**.
- Gate A v4 host-boundary discriminant: **PASS physical**.
- direct `_u1_Func_Status` source guard: **best current Gate A candidate; runtime pending identity check**.
- native PARTY service CLI: **best current Gate B control-plane candidate; runtime blocked**.
- PCM/SOUND EFFECT native-quality gate: **not executed**.

See `docs/airplay/HOST_CONTEXT_BRIDGE.md` for the current architecture decision and safety boundary.
