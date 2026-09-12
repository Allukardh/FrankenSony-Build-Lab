# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical state:** first clean M16.R.0258 updater build was accepted over legacy 0260, but its telnet command failed at BusyBox multicall dispatch; Sony UI/runtime still reports M16.R.0257.  
**Trusted runtime baseline:** exact Sony M16.R.0257-derived binaries/modules plus the current project's minimal persistent-root delta.  
**Current canonical updater candidate:** corrected clean **M16.R.0258 r2**.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate:** flash corrected 0258 r2 through normal Sony UI/CD, prove direct-root telnet, then sanitize/verify the surviving key-debug state before Gate A v5 resumes.

> Restart point: read this file, then `docs/worklog/2026-09-12-clean-baseline-0258-physical-r1-fail-r2-fix.md`. Do not return to AirPlay Gate A until direct root and the non-debug cold-boot acceptance gate both pass.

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

**[FIRMWARE✓] [RUNTIME✓]** Sony `SE_DEFAULT_FS` selector `0x00200152` accepts value `4` for 44.1 kHz and runtime clock probing measured approximately 44.1 kframes/s.

### EffectSound/AudMix — LAB PASS, PRODUCT SUPERSEDED

EffectSound can carry PCM but does not behave like a native source under Sony SOUND EFFECT/speaker processing. It is laboratory evidence only.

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

Detailed anchors: `diagnostics/xif-party-probe/REVERSE_NOTES.md`.

## 3. Source policy

AirPlay belongs exclusively to user-selected **AUDIO**.

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

No automatic source switching. Outside AUDIO, future backend code must not make AirPlay audible and must not accumulate stale PCM.

Target:

```text
AUDIO selected manually
 -> PARTY software producer
 -> native AudioIn/MPC
 -> Sony SOUND EFFECT policy
 -> normal speaker/DSP path
```

## 4. Standalone XIF — CLOSED AS SIMPLE PROCESS MODEL

Correct client library: `/usr/local/lib/libX2.so`.

Gate A v4 physically reached the predicted genuine host boundary without crashing:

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

Do not extend the standalone-XIF shim or invent `sRM`/`sMsg` semantics. See `docs/airplay/HOST_CONTEXT_BRIDGE.md`.

## 5. Gate A v5 — ready, runtime blocked

Official M16.R.0257 `bdpprog` exports `_u1_Func_Status @ 0x018E3823` (size 1). Gate A v5 resolves that symbol dynamically from the running executable and reads one byte from `/proc/<pid>/mem` O_RDONLY.

Sources:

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

**Do not run v5 until the clean-baseline physical gate passes.**

## 6. Legacy 0260 — rejected engineering baseline

Real legacy 0260 exposed:

```text
bdpprog MD5 9ef93a4d6008baab837c77423dadfb1b
```

Official M16.R.0257 `bdpprog`:

```text
MD5    d8be7d03760d3fdf8b85c08fb50ad163
SHA256 4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
```

The installed legacy binary was recovered as the historical `rootfs_v2` variant: valid 16-byte telnet launch hook plus the old overlong telnet-command overwrite. It remains evidence only and is not a trusted base.

## 7. Clean baseline and updater-version policy

Target remains:

```text
Sony M16.R.0257-derived runtime
+ persistent direct-root telnet only
+ no login/password prompt
+ official bdpdrv.ko
+ no unrelated legacy 0258/0259/0260 changes
```

The UI/runtime continuing to show `M16.R.0257` is intentional and useful. Fresh reverse proved `upg_check_version` compares incoming ID version against compiled current main `M16.R.0257`; therefore `M16.R.0258` is the minimum updater metadata that passes the gate.

Project policy:

- keep Sony runtime/UI identity 0257-derived;
- use updater metadata as FrankenSony deployment versioning;
- rejected rebuilds do not consume a new number;
- corrected clean baseline remains **0258**;
- reserve **0259** for the next meaningful feature deployment (AirPlay is the expected candidate).

## 8. First clean 0258 physical flash — updater PASS, telnet r1 REJECTED

The first 0258 package was accepted through the normal Sony CD/UI update path over legacy 0260. That proves the updater/repack/version chain works physically.

Rejected r1 package:

```text
SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5    a5d6fd030413fc08fea17e48f31b611c
```

Serial physically proved both install and hook execution:

```text
[IPCD]CMD: /bin/t -l /bin/sh &
telnetd invoked ok
t: applet not found
```

Root cause is closed: `/usr/sbin/telnetd` is a BusyBox multicall executable. Symlinking it as `/bin/t` changed basename/argv[0] to `t`, so BusyBox attempted to dispatch a nonexistent applet named `t`.

The r1 hash above is **REJECTED** and must not be flashed again.

## 9. Corrected clean 0258 r2 — current canonical candidate

The known 16-byte launch hook remains unchanged. Only BusyBox invocation is corrected.

Exact 19-byte replacement:

```text
original  /usr/sbin/telnetd &
r2        /telnetd -l/bin/sh&
```

Rootfs addition:

```text
/telnetd -> /usr/sbin/telnetd
```

This preserves basename `telnetd`, avoids PATH dependence, does not grow Sony's command string, and preserves its following NUL.

Corrected `bdpprog`:

```text
MD5    731a8d3145c655ea6144fdafc9744884
SHA256 d58e31b7a39bada49016b6689780f02dee21cca4e1c70c623af54843c2ce4d4b
```

Corrected rootfs:

```text
SHA256 15a0e07929c0af6a127c27a8e461fe83d0ee5606ebe5167ee93c9bead1fe2e76
size   77,983,744
```

Corrected MediaTek `4.bin`:

```text
SHA256 7c5f9a7e1c7eb8d1b43a226cf54efdb066ac1b46bbb1eb91ee8d3837317a8fec
size   81,165,360
rootfs id 17 @ 0x002c9950
inner XOR-u32 0x90504fed
```

Current canonical updater:

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
size   107,218,182
SHA256 43e0046ac24d5f8d2359ee574cf2cb6799e1a818393ae8ba3b9799b1063528e4
MD5    125a651aa973098946c745129c9faf0b
```

Independent audit PASS:

- ZIP member order;
- main/MB BIN/ID `M16.R.0258` metadata;
- Sony outer XOR-u64 and ID size/checksum;
- embedded `4.bin` identity;
- MediaTek inner XOR-u32, BIT/PITIT and rootfs ID 17;
- exact corrected `bdpprog`;
- official/unmodified `bdpdrv.ko`;
- `Heartily Demo.mp3` preserved;
- `/telnetd` symlink present;
- stale `/bin/t` absent.

Reproducible tools:

```text
patches/clean-baseline/patch_clean_root_telnet.py
patches/clean-baseline/repack_mtk_clean.py
patches/clean-baseline/build_clean_sony.py
patches/clean-baseline/audit_final_independent.py
```

Detailed evidence: `docs/worklog/2026-09-12-clean-baseline-0258-physical-r1-fail-r2-fix.md`.

## 10. Key-debug — still open, now correctly isolated

The serial avalanche survived replacement of the legacy rootfs with the first clean 0258. Therefore it is not explained by the old corrupted 0260 rootfs alone. It is either persistent state outside rewritten rootfs or a normal Sony runtime path re-enabling the official driver's runtime key-debug flag.

Exact 0257 reverse proved:

```text
d_ifcon_set_key_dbg @ 0x007916D0
rm_set subcommand   0x100
argument size       1 byte
0 = OFF
1 = ON
```

Sony commands:

```text
keycheck_on  -> KeySircs Check       # DO NOT RUN
keycheck_fn  -> KeySircs Check Finish -> d_ifcon_set_key_dbg(0)
```

Official `bdpdrv.ko` remains unmodified:

```text
SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

### Important correction: `diag pin` is not key-debug evidence

Historical hardware work deliberately manipulated diagnostic/JIG/GPIO straps. The archived experiment that physically changed the boot `diag pin` identifies CXD90019 P183/GPIO4 at `JL319` as the proven surface. Those physical strap states are separate from the runtime key-debug flag. Do not infer key-debug state from `diag pin=0/1`.

Historical `fast_init_param` facts retained for later read-only comparison:

```text
+0x149  D_DIAG_MODE
+0x3E3  Force UPG one-shot
+0x3E5  D_USB_CLI_FLAG
+0x142/+0x143/+0x144  boot-state bytes (exact higher-level semantics not fully proven)
```

Force UPG `+0x3E3` is not a persistent key-debug toggle: it can be clear while the avalanche remains.

Do not write guessed values to these offsets.

## 11. Next physical gate — corrected 0258 r2

Install only through the proven Sony path:

```text
corrected 0258 r2 UPDATE package
 -> optical media / same proven preparation
 -> normal Sony UI update
```

Expected serial evidence:

```text
[IPCD]CMD: /telnetd -l/bin/sh&
telnetd invoked ok
```

There must be no `applet not found`.

Then:

```text
telnet <Frank IP>
 -> direct #
 -> no login/password

/usr/bin/md5sum /usr/local/bin/bdpprog
 -> 731a8d3145c655ea6144fdafc9744884
```

After root is proven:

1. capture persistent state **read-only** before any write;
2. preserve a backup of `fast_init_param` to external media and hash it;
3. use Sony's native `keycheck_fn` OFF path as the first runtime diagnostic;
4. observe whether the avalanche stops immediately;
5. perform a true cold AC power cycle;
6. PASS only if the avalanche remains absent;
7. if it returns, stop and identify the persistent boot-time actor before any NAND change.

No direct NAND/MTD/UBI installation writes. No `bdpdrv.ko` printk suppression. No guessed fast-init reset.

Clean-baseline acceptance requires:

```text
corrected 0258 Sony UI/CD update       PASS
Frank normal boot/function             PASS
persistent direct-root telnet          PASS
corrected bdpprog identity              PASS
official bdpdrv.ko identity             PASS
key-debug absent after cold AC boot     PASS
```

Only then resume Gate A v5:

```text
TV -> 4
manual AUDIO selection
AUDIO -> 9
```

## 12. Future Gate B / native Sony PARTY CLI

Static reverse identifies a native `playback party` tree inside the initialized Sony host, including:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

This remains the preferred Gate B control-plane direction after Gate A.

## 13. Native USB service CLI — retained backup evidence

```text
runtime CLI device       /dev/drvcli
USB serial device        /dev/ttyUSB0
driver prefix            pl2303
serial rule              5555555 + eighth digit 0..9
recommended serial       55555550
handshake                 Snmk2bp   (exact 7 ASCII bytes, no CR/LF)
success prompt            USB-CLI Enabled / Command>
```

Persistent USB-CLI registry state is not part of the clean baseline and must not be imported blindly.

## 14. Shell/runbook constraints

Physically observed sparse shell:

```text
cksum / od / tr unavailable
`busybox` command unavailable
/usr/bin/md5sum available
```

Do not assume applets exist. Do not paste `exit` into an interactive telnet command block; it exits the serving shell/session.

## 15. Closed routes / non-goals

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
- treating legacy 0258/0259/0260 changes as trusted merely because they boot;
- using direct `dd`/NAND writes as an installation shortcut for the clean baseline;
- using `diag pin=0/1` as a proxy for key-debug runtime state.
