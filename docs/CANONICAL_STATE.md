# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed device state:** custom M16.R.0260 (**LEGACY-UNAUDITED**).  
**Trusted static baseline:** exact official M16.R.0257 binaries/modules plus independently revalidated runtime evidence.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate now:** replace the legacy-unaudited 0260 engineering baseline with a clean official-0257-derived firmware carrying only persistent direct-root telnet.

> This is the restart point. In a new session read this file, then the latest `docs/worklog/` entry. Do not jump directly to Gate A v5 until the clean-baseline gate below is complete.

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

The intended native architecture is:

```text
AUDIO selected manually
 -> PARTY software producer
 -> native AudioIn/MPC
 -> Sony SOUND EFFECT policy
 -> normal speaker/DSP path
```

TV/ARC/optical must remain isolated while AirPlay is connected in the background.

## 4. Standalone XIF investigation — CLOSED AS SIMPLE PROCESS MODEL

Correct Sony client library path:

```text
/usr/local/lib/libX2.so
```

Static registry/API reverse remains useful, but an arbitrary independent process cannot initialize `libX2.so` as if it were Sony's already initialized `bdpprog` host.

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

### Gate A v4 host-boundary diagnostic — PHYSICAL PASS

Accepted artifact:

```text
CI run        34702719216
artifact      10300334959
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256    6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Real Frank reached:

```text
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
RC=90
```

**[PHYSICAL✓] diagnostic PASS:** no crash; the exact predicted genuine `bdpprog` host boundary was reached. `RC=90` is the probe's deliberate stop, not a Sony error.

Decision: **do not extend the standalone-XIF shim** and do not invent `sRM`/`sMsg` semantics.

Detailed architecture note: `docs/airplay/HOST_CONTEXT_BRIDGE.md`.

## 5. Direct FunctionStatus surface and Gate A v5

Official M16.R.0257 `bdpprog` exports:

```text
_u1_Func_Status @ 0x018E3823, size 1
info_function_of_syscon_get                0x0057DF64
info_function_of_syscon_set                0x0057DE90
_playback_get_function_flash_value_syscon  0x00564B1C
d_rw_registry                              0x00795C58
d_ifcon_set_function_syscon                0x00798A54
```

A safer replacement Gate A was therefore designed around one-byte read-only observation of `_u1_Func_Status`.

### v5 design — BUILD/SOURCE READY, RUNTIME ON HOLD

Repository source:

```text
diagnostics/function-status-probe/frank_func_status_mem.c
diagnostics/function-status-probe/README.md
.github/workflows/frank-func-status-v5.yml
```

v5:

1. finds exactly one running `bdpprog`;
2. opens `/proc/<pid>/exe` read-only;
3. validates ELF32 little-endian ARM `ET_EXEC`;
4. parses the running executable's own `SHT_SYMTAB`;
5. resolves exactly one `_u1_Func_Status` dynamically;
6. verifies a readable mapping;
7. opens `/proc/<pid>/mem` with `O_RDONLY`;
8. reads exactly one byte;
9. reports TV=4, AUDIO=9 or OTHER.

Safety invariants:

```text
PROCESS_WRITE_CAPABILITY=NONE
PTRACE_USAGE=NONE
HARDCODED_STATUS_ADDRESS=NONE
```

No XIF, Party, Playback or PCM capability is present.

**Do not run v5 on the current legacy 0260.** The project deliberately paused runtime Gate A after identifying the installed executable as an unaudited third variant and chose a clean-baseline reset first.

## 6. Installed M16.R.0260 identity — reason for the pivot

On the real Frank the same executable bytes were observed through all three paths:

```text
/usr/local/bin/bdpprog
/mnt/rootfs_normal/usr/local/bin/bdpprog
/proc/756/exe
```

MD5:

```text
9ef93a4d6008baab837c77423dadfb1b
```

This does not match either audited known binary:

```text
Official M16.R.0257 bdpprog
MD5    d8be7d03760d3fdf8b85c08fb50ad163
SHA256 4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8

Historical preserved 16-byte telnet patch
MD5    f62c07a4f95ac52c88c10dd9108c473a
SHA256 8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
```

Therefore the current 0260 `bdpprog` is a third **LEGACY-UNAUDITED** variant. The earlier plan to continue using 0260 merely as an access environment is superseded by the clean-baseline decision below.

## 7. ACTIVE GATE — clean official M16.R.0257-derived baseline

The operator explicitly chose to move now to a baseline controlled entirely by the current project rather than defer the legacy firmware cleanup until after AirPlay.

Target:

```text
official M16.R.0257
+ persistent telnet root only
+ direct root shell
+ no username/password prompt
+ no unrelated legacy modifications
```

The clean baseline must not inherit, unless independently reimplemented later:

```text
key-debug experiments
Sony hosts/endpoint blocking
region-free changes
fast_init_param / Force UPG changes
other accumulated 0258/0259/0260 experiments
```

### Minimal telnet implementation candidate

Historical review independently confirmed the preserved telnet hook changes only 16 bytes of `bdpprog` code: a four-byte branch at `main` plus a 12-byte trampoline/cave.

To avoid the historical overlong telnet string patch, the current design candidate is exact-length:

```text
original command (19 bytes)
/usr/sbin/telnetd &

candidate replacement (19 bytes)
/bin/t -l /bin/sh &

rootfs addition
/bin/t -> /usr/sbin/telnetd
```

Classification: **[DESIGN / NOT YET REBUILT]**. It must be regenerated from official 0257, audited and fully manifested before acceptance.

### Update method — fixed operational boundary

Use the physically proven Sony update path:

```text
final update package
 -> burn to CD
 -> start update through the normal Frank UI
```

Do not write NAND/MTD/UBI through telnet as a shortcut.

The normal UI has historically continued to display M16.R.0257 while DeepSeek-built packages used internally bumped update metadata. That display behavior is not sufficient evidence for updater version semantics.

Historical archive contains the version/repack chain (`bump_version.py`, Sony/MediaTek repack scripts, 0259/0260 BIN/ID artifacts). Those materials are evidence leads only and must be audited against exact files.

**No `0261` version choice is accepted yet.**

## 8. Exact next action — OFFLINE CLEAN-BASELINE AUDIT/BUILD

No device write is the next action.

Perform, in order:

```text
1. identify/hash exact official M16.R.0257 update inputs;
2. reproduce and validate extraction;
3. recover/audit the MediaTek and Sony repack steps;
4. compare the real 0257 -> 0259 -> 0260 version/ID changes;
5. determine the updater-visible version/checksum semantics;
6. implement only the minimal persistent-root telnet delta from official 0257;
7. repack deterministically;
8. produce a complete manifest/diff explaining every changed byte/file;
9. choose only the minimum package version proven necessary;
10. independently audit the final CD package before any flash.
```

After the operator performs the UI flash, first verify:

```text
telnet <Frank IP>
 -> direct root #
 -> no username/password

bdpprog/rootfs/modules
 -> exact project-built baseline identities
```

Only then resume Gate A v5:

```text
TV -> 4
manual AUDIO selection
AUDIO -> 9
```

Gate B and all PCM work remain blocked until that source guard passes on the clean baseline.

Latest continuity checkpoint: `docs/worklog/2026-09-12-clean-baseline-pivot.md`.

## 9. Native Sony PARTY service CLI — future Gate B candidate

Static reverse of `playback_cli_attach_cmd_tbl()` identifies a native `playback party` tree executing inside the initialized Sony host, including:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

This remains the preferred Gate B control-plane direction after Gate A, but no PARTY CLI command is authorized/executed by the current gate.

## 10. Native USB service CLI — static evidence retained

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

Historical exact M16.R.0257 evidence additionally supports 115200 8N1, no RTS/CTS, noncanonical/no-echo, `VMIN=1`, `VTIME=0`.

Persistent USB-CLI registry state is not part of the clean-baseline root requirement and must not be imported blindly from 0260.

## 11. Frank shell/runbook constraints learned physically

The current service shell is sparse. During the 0260 identity investigation:

```text
cksum / od / tr were unavailable
`busybox` command itself was unavailable
/usr/bin/md5sum was available
```

Do not assume applets exist; inventory required utilities first.

Do not paste `exit` into the interactive telnet shell as an abort primitive. It exits the shell serving the telnet connection and appears as a dropped terminal. Use conditional guards that return control without terminating the session.

## 12. Closed routes / non-goals

Do not reopen without contradictory evidence:

- AirPlay Classic protocol/mDNS/TLS/PIN;
- Apple-Challenge entropy issue;
- EffectSound as product architecture;
- “Frank only supports 48 kHz”;
- physical RCA selection as a PARTY requirement;
- simple independent `libX2.so` initialization as equivalent to `bdpprog` host context;
- “just preload another Sony .so” for XIF host runtime;
- inventing `sRM`/`sMsg` semantics;
- old pre-v4 Gate B artifact for physical use;
- treating legacy 0258/0259/0260 changes as trusted merely because the current 0260 boots.
