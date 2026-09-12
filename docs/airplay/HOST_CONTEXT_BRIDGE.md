# AirPlay host-context bridge — post Gate A v4

Status: **current architecture investigation** after the physical Gate A v4 host-boundary discriminant.

This note records why the simple standalone-`libX2.so` process is closed and the two Sony-native surfaces that replace it as the preferred investigation path: direct read-only source state from `bdpprog`, and the native `bdpprog` service CLI for PARTY lifecycle control.

## 1. Gate A v4 physically closed the simple standalone XIF assumption

Accepted v4 artifact:

```text
CI run        34702719216
artifact      10300334959
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256    6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Real Frank, manually on TV, produced:

```text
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

Interpretation:

- Frank's exact glibc-2.12 pthread runtime loaded correctly;
- the statically proven trivial `sPL_InitializeMutex` host wrapper executed;
- no crash occurred;
- initialization reached exactly the predicted first complex Sony host service;
- `RC=90` is the probe's deliberate stop, not a Sony error code;
- no FunctionStatus read occurred;
- no AUDIO selection, PARTY lifecycle or PCM occurred.

**Decision:** do not extend the standalone probe by inventing `sRM` or `sMsg` runtime semantics. A simple independent process is not equivalent to the initialized `bdpprog` host.

## 2. Direct FunctionStatus state exists inside `bdpprog`

The official M16.R.0257 `bdpprog` exports:

```text
info_function_of_syscon_get              0x0057DF64
info_function_of_syscon_set              0x0057DE90
_playback_get_function_flash_value_syscon 0x00564B1C
d_rw_registry                            0x00795C58
d_ifcon_set_function_syscon              0x00798A54
```

The current function byte is an exact ELF symbol, not an inferred anonymous address:

```text
_u1_Func_Status  @ 0x018E3823, size 1
```

Adjacent state symbols include:

```text
0x018E381E  _b_is_First_IFcon_Func_Factor_Gmd_Get
0x018E381F  _u1_IFcon_Factor
0x018E3820  _u1_IFcon_Func_Status
0x018E3821  _b_is_First_IFcon_Func_Gmd_Get
0x018E3822  _u1_IFcon_Func_Cmd
0x018E3823  _u1_Func_Status
0x018E3824  _u1_Func_Syscon_Factor
```

The official getter reads registry ID `95` and uses `_u1_Func_Status` as fallback. The setter updates `_u1_Func_Status` before propagating the function to syscon.

Known function values from the independent routing reverse remain:

```text
TV      = 4
HDMI1   = 6
HDMI2   = 7
AUDIO   = 9
```

### Candidate Gate A replacement

A future narrow probe may read exactly one byte from the already-running `bdpprog` process at the validated `_u1_Func_Status` address. Intended properties:

- find exactly one `bdpprog` PID dynamically;
- verify the running executable identity before using an absolute address;
- open `/proc/<pid>/mem` read-only;
- read exactly one byte with `pread()`;
- print raw value + TV/AUDIO/OTHER classification;
- no ptrace attach unless separately justified;
- no write, signal, function call, XIF initialization, PARTY or PCM.

First runtime step is only executable identity/environment discovery; no process-memory probe is authorized until the installed 0260 `bdpprog` is mapped against an audited binary.

## 3. Historical patched `bdpprog` comparison

Google Drive preserved an old `bdpprog_patched` with the same size as the official baseline:

```text
official M16.R.0257 bdpprog
size    25946932
SHA256  4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8

historical bdpprog_patched
size    25946932
SHA256  8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
```

Byte comparison found only **16 changed bytes** in two locations:

```text
file offset 0x00A9F9B0 : 12 injected bytes
file offset 0x00F5E424 : 4-byte branch at main entry
```

Because `.text` has a fixed `+0x8000` file-offset-to-VA delta, these are VAs:

```text
0x00AA79B0 : small trampoline/cave
0x00F66424 : first instruction of main -> branch to trampoline
```

No section size/layout changed. Both official and historical patched binaries still export:

```text
_u1_Func_Status @ 0x018E3823
main            @ 0x00F66424
```

This is strong evidence that the historical telnet/root patch did not move the function-state address. It is **not** proof that the currently installed 0260 uses this exact patched binary; the real Frank SHA256 must be read first.

## 4. Native `bdpprog` PARTY service CLI

`playback_cli_attach_cmd_tbl()` @ `0x0058EC84` attaches a real Sony CLI command tree rooted at `playback`.

The `party` subtree is native and points directly to in-process Sony handlers:

```text
playback party party_listener_start
  -> _playback_cli_party_listener @ 0x0058D348
  -> pbk_party_listener_start()

playback party party_singer_start
  -> _playback_cli_party_singer @ 0x0058D338

playback party party_stop
  -> _playback_cli_party_stop @ 0x0058D328
  -> pb_party_send_stop_internal_msg()

playback party get_party_state
  -> _playback_cli_get_party_state @ 0x0058D2D0

playback party party_set_sample_rate
  -> _party_set_sample_rate @ 0x0058D2A0
  -> config_party_audio_frequency_set()
```

This is a better lifecycle-control candidate than external XIF because command handlers execute **inside the already initialized Sony host process**.

Other PARTY test commands exist but are not current product candidates and must not be treated as authorization for PCM testing.

## 5. Sony CLI transport — fresh static proof

Relevant native CLI routines include:

```text
cli_init                         0x00F673B0
x_cli_attach_cmd_tbl             0x00F674B8
x_cli_parser                     0x00F6756C
c_cli_parser                     0x00F69804
linux_cli_init                   0x00F6660C
linux_create_mptool_cli_thread   0x00F66454
cli_get_char_USB                 0x00F67120
usb_print                        0x00F664B8
set_input_mode                   0x00F66F7C
SetAccessRight                   0x00F7FD34
x_cli_set_diag_mode              0x00F67528
```

Exact device/runtime state:

```text
i4DeviceID             @ 0x018C7A3C, initial -1
g_hDrvCliHandle         @ 0x018C7A40, initial -1
acrDevicePath           @ 0x018C7A9C = /dev/ttyUSB0
_fgUSBCLIENABLE         @ 0x018B9B3D, initial 1
_fgUSBCLISerialFOUND    @ 0x01986955, BSS 0
_fgUSBCLIOPEN           @ 0x0198695D, BSS 0
```

`linux_cli_init()` opens `/dev/drvcli`. The USB side uses `/dev/ttyUSB0`.

Fresh reverse of USB hotplug confirms:

- driver prefix must be `pl2303`;
- serial must have prefix `5555555`, length > 7, and an eighth ASCII digit `0`-`9`;
- conservative serial remains `55555550`;
- successful hotplug invokes the native parser with `Open /dev/ttyUSB0 w`;
- removal invokes `Close /dev/ttyUSB0 w`.

The USB CLI thread requires the exact seven-byte handshake:

```text
Snmk2bp
```

No CR/LF is part of the handshake. The thread first checks ASCII `S`, then reads and compares six bytes to `nmk2bp`. Success prints:

```text
USB-CLI Enabled
Command>
```

Historical Fase-0 evidence independently recorded the same path on exact M16.R.0257, including 115200 8N1, no RTS/CTS, noncanonical/no-echo, `VMIN=1`, `VTIME=0`. Those historical details remain supporting evidence; current static reverse above is the authoritative promoted subset.

## 6. Persistent USB-CLI gate — safety boundary

USB serial validity is not the only gate. The hotplug logic also checks persistent registry bytes before opening `/dev/ttyUSB0`.

Historical exact mapping, consistent with the fresh hotplug reverse:

```text
registry 0x1F -> fast_init_param + 0x142
registry 0x20 -> fast_init_param + 0x143
registry 0x21 -> fast_init_param + 0x144
registry 0x58 -> fast_init_param + 0x3E5
```

Official firmware baseline contains zeroes. Current Frank values are unknown.

**Safety rule:** do not clear/write those values as part of AirPlay investigation without explicit user authorization. If USB CLI is used, inspect prerequisites read-only first.

## 7. Current architecture direction

Preferred investigation order:

```text
A. close source guard
   running bdpprog identity
   -> validate _u1_Func_Status address
   -> read-only TV=4 / AUDIO=9 observation

B. close Sony CLI access/handshake
   /dev/drvcli / /dev/ttyUSB0
   -> access semantics
   -> harmless/read-only CLI observation first

C. redesign Gate B
   AUDIO guard
   -> Sony in-process CLI PARTY 44.1/start/state/stop
   -> verify source isolation
   -> zero PCM

D. only after A+B+C pass
   choose a native PCM delivery mechanism
```

The old external-XIF Gate B artifact is superseded for physical use.

## 8. Exact next physical observation

Only a read-only environment/identity precheck is needed next:

- locate the running `bdpprog` PID;
- hash `/usr/local/bin/bdpprog`;
- resolve `/proc/<pid>/exe` if available;
- list `/dev/drvcli` and `/dev/ttyUSB0`.

No AUDIO switch, process-memory read, PARTY command, persistent registry write or PCM is part of that precheck.
