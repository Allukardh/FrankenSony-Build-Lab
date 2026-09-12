# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed device state before next physical test:** custom M16.R.0260 (**LEGACY-UNAUDITED**).  
**Trusted binary baseline:** exact archived Sony M16.R.0257 artifacts plus independently revalidated runtime evidence.  
**Offline-built clean updater:** M16.R.0258 metadata carrying a M16.R.0257-derived runtime plus only persistent direct-root telnet.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate now:** perform the normal Sony UI/CD update with the independently audited clean-baseline artifact and pass root + key-debug cold-boot acceptance before Gate A v5 resumes.

> Restart point: read this file, then `docs/worklog/2026-09-12-clean-baseline-build-pass.md`. The offline build/audit is complete. Do not return to AirPlay Gate A until the clean baseline physically passes on Frank.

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

**[PHYSICAL✓] [SUPERSEDED]** EffectSound can carry PCM but does not behave like a native source under Sony SOUND EFFECT/speaker processing. It remains laboratory evidence only.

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

Target architecture:

```text
AUDIO selected manually
 -> PARTY software producer
 -> native AudioIn/MPC
 -> Sony SOUND EFFECT policy
 -> normal speaker/DSP path
```

TV/ARC/optical must remain isolated while AirPlay is connected in the background.

## 4. Standalone XIF investigation — CLOSED AS SIMPLE PROCESS MODEL

Correct Sony client library:

```text
/usr/local/lib/libX2.so
```

Gate A v4 physically reached the predicted genuine host-runtime boundary without crashing:

```text
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
RC=90
```

Accepted v4 artifact:

```text
CI run        34702719216
artifact      10300334959
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256    6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Decision: do not extend the standalone-XIF shim and do not invent `sRM`/`sMsg` semantics. See `docs/airplay/HOST_CONTEXT_BRIDGE.md`.

## 5. Direct FunctionStatus / Gate A v5

Official M16.R.0257 `bdpprog` exports:

```text
_u1_Func_Status @ 0x018E3823, size 1
info_function_of_syscon_get                0x0057DF64
info_function_of_syscon_set                0x0057DE90
_playback_get_function_flash_value_syscon  0x00564B1C
d_rw_registry                              0x00795C58
d_ifcon_set_function_syscon                0x00798A54
```

Gate A v5 is source/build ready and read-only:

```text
diagnostics/function-status-probe/frank_func_status_mem.c
diagnostics/function-status-probe/README.md
.github/workflows/frank-func-status-v5.yml
```

Safety invariants:

```text
PROCESS_WRITE_CAPABILITY=NONE
PTRACE_USAGE=NONE
HARDCODED_STATUS_ADDRESS=NONE
```

It resolves `_u1_Func_Status` from the running executable's own symbol table and reads one byte from `/proc/<pid>/mem` O_RDONLY.

**Runtime remains blocked until the clean-baseline physical acceptance gate passes.**

## 6. Why the legacy M16.R.0260 was rejected

Real Frank currently exposes the same legacy executable through:

```text
/usr/local/bin/bdpprog
/mnt/rootfs_normal/usr/local/bin/bdpprog
/proc/<pid>/exe
```

Legacy installed MD5:

```text
9ef93a4d6008baab837c77423dadfb1b
```

Audited official M16.R.0257 `bdpprog`:

```text
MD5    d8be7d03760d3fdf8b85c08fb50ad163
SHA256 4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
```

The installed 0260 was recovered as a historical `rootfs_v2` variant containing the valid 16-byte telnet hook plus the old overlong telnet-command corruption. It is therefore retained only as legacy evidence, not as a trusted engineering baseline.

## 7. Clean baseline — OFFLINE BUILD/AUDIT PASS

The operator approved a baseline controlled completely by the current project:

```text
Sony M16.R.0257-derived runtime
+ persistent telnet root
+ direct root shell
+ no username/password prompt
+ no unrelated legacy changes
```

### 7.1 Root delta

A rootfs startup-script path was preferred initially, but no guaranteed startup hook in `rootfs_normal_1` was proven without expanding scope into proprietary initrd orchestration. The operator approved the historically proven `bdpprog` fallback.

The clean `bdpprog` is regenerated from the exact official binary with strict preimage validation:

```text
12-byte trampoline/cave at file offset 0x00A9F9B0
4-byte main branch         file offset 0x00F5E424
```

The original 19-byte command:

```text
/usr/sbin/telnetd &
```

is replaced without growth by:

```text
/bin/t -l /bin/sh &
```

and the rootfs contains:

```text
/bin/t -> /usr/sbin/telnetd
```

Clean-root `bdpprog` identity:

```text
SHA256 6560bda52a63ddd361ec8700033d41914855915d699d8c6302cd78569b08e557
MD5    3a91fb71d0401629035b0188e316e109
```

Exactly 30 byte positions differ from official: 16 hook bytes plus 14 differing values inside the equal-length command replacement. The historical overlong-string corruption is absent.

### 7.2 SquashFS / MediaTek

The production rebuild favors filesystem semantics/hardlinks over compressed-size similarity.

```text
original rootfs SHA256  b357ee9df8ff369248f3fb050d51b6cb38c7f1fc2d7e86da91f2ec2fa1b674a1
clean rootfs SHA256     e7d1a79777fb02ce3161b526bf52afe2acc8160268f9478680de05042c09cc6b
clean rootfs size       77,983,744
```

`Heartily Demo.mp3` is preserved. The old MinGW repack deletion is not inherited.

Final MediaTek `4.bin`:

```text
SHA256 fce7e6c05bf3d822087980343503ee4a36b4260880e3581ca376953b2af52260
size   81,165,360
rootfs partition id 17
inner XOR-u32 0x563F7937
BIT/PITIT/XoRS/SRoX validation PASS
```

### 7.3 Minimum updater metadata version

Fresh reverse of Sony `upg_check_version` proved that the incoming ID version is lexically compared against the compiled current main `M16.R.0257`. Therefore the minimum accepted newer metadata version is:

```text
M16.R.0258
```

0261 is unnecessary. Main and motherboard BIN/ID are consistently stamped 0258. Runtime application identity remains 0257-derived.

### 7.4 Final offline-audited updater

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
size   107,218,140
SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5    a5d6fd030413fc08fea17e48f31b611c
```

Members:

```text
f8e4599c813a3b61b695889842d2d35edfbab6a04cbaf265f92721df916e703b  UPDATE/MSB16-FW.BIN
d2da8f5dd50a851a32f20703ef8e4dc998cf3300edb98d2be4741b869455ce92  UPDATE/MSB16-FW.ID
303c85b29bd99f61a9e4759cc2fe8c8db2ebf8529e4bb56c7411452b68a23706  UPDATE/MSB16-FW_MB.BIN
52c23ad3db47c72469935b20bb180f90295bf47e9009f088387379f01931374c  UPDATE/MSB16-FW_MB.ID
```

Independent validator reopened the final ZIP and passed version/checksum/size, outer/inner checksums, BIT/PITIT, exact embedded rootfs, exact clean `bdpprog`, official `bdpdrv.ko`, Heartily Demo and `/bin/t` symlink.

Reproducible tooling:

```text
patches/clean-baseline/patch_clean_root_telnet.py
patches/clean-baseline/repack_mtk_clean.py
patches/clean-baseline/build_clean_sony.py
patches/clean-baseline/audit_final_independent.py
patches/clean-baseline/README.md
```

Detailed evidence: `docs/worklog/2026-09-12-clean-baseline-build-pass.md`.

## 8. Key-debug forensic correction and physical acceptance gate

Historical DeepSeek work caused the serial key-event avalanche during the Force-UPG / `fast_init_param` manipulation era. Later evidence proved that `fast_init_param+0x3E3` itself is **not** a simple persistent key-debug toggle: Force UPG was cleared while the avalanche remained.

Exact M16.R.0257 reverse closes the actual runtime control:

```text
d_ifcon_set_key_dbg @ 0x007916D0
rm_set subcommand   0x100
argument size       1 byte
0 = OFF
1 = ON
```

Sony CLI commands:

```text
keycheck_on  -> KeySircs Check
keycheck_fn  -> KeySircs Check Finish
```

The `keycheck_fn` branch explicitly reaches `d_ifcon_set_key_dbg(0)`. Official `cliprog` sends newline-terminated commands to `/dev/drvcli`.

The clean firmware deliberately retains the official `bdpdrv.ko` unchanged:

```text
SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

No printk suppression and no DeepSeek writer-neutralization patch are present.

### Next physical action

Use only the physically proven path:

```text
final UPDATE package
 -> burn/prepare through the same proven optical-media procedure
 -> normal Sony UI update
```

Do not install by direct NAND/MTD/UBI writes.

After update:

1. Frank must boot/function normally.
2. Telnet must appear persistently and open directly to root `#` without login/password.
3. `/usr/local/bin/bdpprog` and `/mnt/rootfs_normal/usr/local/bin/bdpprog` must report MD5 `3a91fb71d0401629035b0188e316e109`.
4. Observe serial for the old key-debug avalanche.
5. If avalanche is already absent, make no key-debug change.
6. If it remains, execute the statically proven Sony OFF path:

```sh
printf 'keycheck_fn\nquit\n' | /usr/local/bin/cliprog
```

`keycheck_fn` is **[FIRMWARE✓ / PHYSICAL PENDING]**. Never run `keycheck_on`.

7. After avalanche is absent, perform a true cold AC power cycle and observe serial again.
8. PASS only if the avalanche remains absent after cold boot.
9. If it returns, stop. Do not patch `bdpdrv.ko`, suppress prints, or blindly reset NAND; identify the surviving persistent trigger first.

Clean-baseline physical PASS requires:

```text
normal Sony UI/CD update              PASS
Frank normal boot/function            PASS
persistent direct-root telnet         PASS
clean bdpprog identity                PASS
official bdpdrv.ko identity           PASS
key-debug absent after cold AC boot   PASS
```

Only then resume Gate A v5:

```text
TV -> 4
manual AUDIO selection
AUDIO -> 9
```

## 9. Native Sony PARTY service CLI — future Gate B candidate

Static reverse of `playback_cli_attach_cmd_tbl()` identifies a native `playback party` tree executing inside the initialized Sony host, including:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

This remains the preferred Gate B control-plane direction after Gate A. No PARTY CLI command is authorized/executed by the current gate.

## 10. Native USB service CLI — retained backup evidence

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

Persistent USB-CLI registry state is not part of the clean baseline and must not be imported from 0260.

## 11. Frank shell/runbook constraints

The service shell is sparse. Physically observed on legacy 0260:

```text
cksum / od / tr unavailable
`busybox` command unavailable
/usr/bin/md5sum available
```

Do not assume applets exist. Do not paste `exit` into an interactive telnet command block; it exits the shell serving the connection.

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
- treating legacy 0258/0259/0260 changes as trusted merely because legacy 0260 boots;
- using direct `dd`/NAND writes as an installation shortcut for the clean baseline.
