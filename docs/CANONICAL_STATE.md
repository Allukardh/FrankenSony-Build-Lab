# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical state:** clean M16.R.0258 **r3** updater accepted normally; direct-root telnet TCP/23 is **PHYSICAL PASS**; Sony UI/runtime remains M16.R.0257-derived.  
**Trusted runtime baseline:** exact Sony M16.R.0257-derived binaries/modules plus only current-project audited deltas.  
**Current canonical updater candidate:** clean **M16.R.0258 r4** = physically proven r3 telnet baseline + exactly two ARM NOPs (8 bytes) suppressing the proven stray key-UI debug prints.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate:** physically flash r4; prove telnet remains direct-root and the repeated `aw2s_input_key` / `aw2s_input_kongge` serial lines are gone. Then the clean baseline is complete and Gate A v5 resumes.

> Restart point: read this file, then `docs/worklog/2026-09-13-clean-baseline-r4-serial-avalanche-forensics.md`. r1/r2 are rejected. r3 telnet is physically accepted and superseded only by r4's serial-noise cleanup.

## 1. Closed product-level results

### AirPlay Classic transport — PASS

**[RUNTIME✓] [PHYSICAL✓]** Shairport Sync 5.5.1 Classic is stable on Frank. Connect/play, pause/resume, seek/track navigation and reconnect passed. Decisive old-platform fix: mbedTLS entropy through `/dev/urandom`.

```text
TEST5 artifact SHA256 c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e
TEST5 config   SHA256 1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

Do not reopen Classic protocol/mDNS/TLS/PIN/Apple-Challenge hypotheses without contradictory evidence.

### Native 44.1 kHz — PASS

**[FIRMWARE✓] [RUNTIME✓]** Sony `SE_DEFAULT_FS` selector `0x00200152` accepts value `4` for 44.1 kHz and runtime clock probing measured approximately 44.1 kframes/s.

### EffectSound/AudMix — LAB PASS, PRODUCT SUPERSEDED

EffectSound can carry PCM but does not behave like a native source under Sony SOUND EFFECT/speaker processing. It remains laboratory evidence only.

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

## 5. Gate A v5 — ready, runtime held only by r4 acceptance

Official M16.R.0257 `bdpprog` exports `_u1_Func_Status @ 0x018E3823` (size 1). Gate A v5 dynamically resolves that symbol from the running executable and reads one byte from `/proc/<pid>/mem` O_RDONLY.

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

Run v5 only after r4 physical acceptance closes the clean baseline.

## 6. Legacy 0260 — rejected baseline, useful forensic oracle

Physical legacy `bdpprog`:

```text
MD5    9ef93a4d6008baab837c77423dadfb1b
SHA256 b55fccc65f3824b6d2a2302dafe6a25745f32d41f28752e12c2225a2785a5e38
```

Official M16.R.0257:

```text
MD5    d8be7d03760d3fdf8b85c08fb50ad163
SHA256 4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
```

Historical 16-byte hook-only reference:

```text
MD5    f62c07a4f95ac52c88c10dd9108c473a
SHA256 8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
```

The 0260 remains an untrusted aggregate firmware, but its stable telnet behavior is accepted as forensic evidence.

## 7. Exact DeepSeek telnet forensics — CLOSED

Known hook:

```text
stub file offset 0x00A9F9B0, VA 0x00AA79B0, 12 bytes
main file offset 0x00F5E424, VA 0x00F66424, 4 bytes
stub bytes  1f402de9 b6d115eb 9afa12ea
main branch 6105edea
```

Sony's original command allocation:

```text
/usr/sbin/telnetd &\0telnetd invoked ok\0...
```

Historical working 0259/0260:

```text
/usr/sbin/telnetd -l /bin/sh &\0oked ok\0...
```

Therefore the exact physically proven argv is `/usr/sbin/telnetd -l /bin/sh`; the old overrun touched adjacent diagnostic text, not executable code. Never copy that overrun into the clean baseline.

## 8. Sony `/usr/sbin/telnetd` identity

Official 0257 file:

```text
size   584,608
MD5    6c575c810179ec868590ffae3fe52d8a
SHA256 d84cd07f50c84a3538fff1aeb3f64aa355b8cfaf015de230e2756a9968c42e24
```

It is BusyBox 1.17.2 multicall; basename/argv[0] controls applet dispatch. This explains r1 exactly.

## 9. Updater/version policy

Target remains:

```text
Sony M16.R.0257-derived runtime
+ persistent direct-root telnet
+ no login/password prompt
+ official bdpdrv.ko
+ only narrowly audited cleanup deltas
```

`M16.R.0258` is the deployment/update metadata version. Runtime/UI may continue to show Sony M16.R.0257-derived identity. Rebuild-only corrections r1/r2/r3/r4 stay under **0258**. Reserve **0259** for a meaningful feature deployment, expected AirPlay integration.

## 10. 0258 r1 — REJECTED

```text
/bin/t -l /bin/sh &
/bin/t -> /usr/sbin/telnetd
```

Physical result:

```text
[IPCD]CMD: /bin/t -l /bin/sh &
telnetd invoked ok
t: applet not found
```

Cause: BusyBox saw basename `t`.

```text
ZIP SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5        a5d6fd030413fc08fea17e48f31b611c
```

Never flash again.

## 11. 0258 r2 — REJECTED

```text
/telnetd -l/bin/sh&
/telnetd -> /usr/sbin/telnetd
```

Physical update completed normally but TCP/23 refused connections. No serial failure string was captured, so the exact failure is not claimed.

```text
ZIP SHA256 43e0046ac24d5f8d2359ee574cf2cb6799e1a818393ae8ba3b9799b1063528e4
MD5        125a651aa973098946c745129c9faf0b
```

Never flash again.

## 12. 0258 r3 — TELNET PHYSICAL PASS; superseded only by r4 quiet cleanup

r3 design:

```text
bdpprog command slot: /bin/franktel &
/bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Properties:

- rebuilt from exact official 0257;
- same proven 16-byte startup hook/timing;
- command fits wholly inside Sony's 19-byte allocation;
- adjacent `telnetd invoked ok` untouched;
- `/usr/sbin/telnetd` byte-identical official;
- exact separate `-l` and `/bin/sh` argv preserved.

Physical result: **PASS**. Direct root `#` opens on TCP/23 without credentials.

r3 identities:

```text
bdpprog
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b

rootfs
size   77,791,232
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b

4.bin
size   80,972,848
SHA256 06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53
inner XOR-u32 0x0D9F8D55

ZIP
size   107,023,773
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

## 13. Historical “key-debug avalanche” — hypothesis falsified; real emitter CLOSED

The repeated serial lines survived on clean r3. Direct runtime probing then read the exact official `bdpdrv.ko` key-debug global using the already validated `/dev/kmem` ioctl+mmap ABI:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

**[RUNTIME✓]** The true `b_s_key_debug` is OFF while the avalanche persists. Therefore IFCON key-debug is not the cause of these lines. Do not modify `b_s_key_debug`, `keycheck_fn`, Force-UPG, or guessed `fast_init_param` bytes for this issue.

The earlier `cliprog` attempt is also superseded: `cliprog` talks to the kernel `/dev/drvcli` CLI, whereas `keycheck_fn` belongs to the `bdpprog` userspace/service CLI. It did not execute the intended OFF command.

The real repeated strings are:

```text
aw2s_input_key= %d
aw2s_input_kongge= %d
```

Static reverse closes their emitter as two unconditional `c_dbg_stmt()` calls in `pb_normal_view_key_ui()`:

```text
VA 0x005BBB40  BL c_dbg_stmt   # aw2s_input_key
VA 0x005BBB7C  BL c_dbg_stmt   # aw2s_input_kongge
```

The return values are unused. A global print disable is rejected because it would hide unrelated Sony diagnostics.

Detailed evidence: `docs/worklog/2026-09-13-clean-baseline-r4-serial-avalanche-forensics.md`.

## 14. 0258 r4 — CURRENT CANONICAL CANDIDATE

r4 is r3 plus exactly two ARM NOPs (`E1A00000`), eight changed bytes total:

```text
file 0x005B3B40: 44 F8 26 EB -> 00 00 A0 E1
file 0x005B3B7C: 35 F8 26 EB -> 00 00 A0 E1
```

R3 -> R4 SquashFS semantic diff:

```text
regular file /usr/local/bin/bdpprog differs
```

R3 -> R4 `bdpprog` exact changed byte count: **8**.

r4 identities:

```text
bdpprog
MD5    d07c81cf3235b85006aa2aa2caafa395
SHA256 f3d19cee5a36c4a43e594d152baccdda007c0d0345d7344ceb021c41a88a4bfc

rootfs
size   77,791,232
SHA256 afe1d1f65ba841ce4bd33bfa1839e0f0b63c6be0dfff3750d0bdd70646a0a892

4.bin
size   80,972,848
SHA256 80f3b169fef3112c2fa985a540e35df16505f3af56f7e19a64384d8cd7ff847d
inner XOR-u32 0x707130fa

UPDATA_M16R0258_CLEAN_ROOT_R4.zip
size   107,024,030
SHA256 bb7a458099c44d9da7377fe4929f36db5c6e00266c833a975894c35c42dc6280
MD5    086705fef3dfa7b8c0122aacca889d89
```

Independent reverse audit: **PASS**. It revalidated Sony MAIN/MB checksums, exact embedded 4.bin/rootfs, MediaTek XOR/BIT/PITIT, exact r3 telnet hook/wrapper, official telnetd, official `bdpdrv.ko`, exact two NOPs and the 8-byte-only executable delta.

Classification: **OFFLINE BUILD/AUDIT PASS / PHYSICAL SERIAL-CLEANUP PENDING**.

## 15. Next physical gate — r4

Flash only r4 through the proven normal Sony optical/UI updater.

Acceptance:

1. update accepted normally;
2. TCP/23 still opens direct root `#`, no credentials;
3. verify:

```sh
/usr/bin/md5sum /usr/local/bin/bdpprog
```

Expected:

```text
d07c81cf3235b85006aa2aa2caafa395
```

4. under the same playback/UI activity, serial no longer repeats `aw2s_input_key=` / `aw2s_input_kongge=`;
5. normal UI/key behavior remains unchanged.

If PASS: **clean baseline complete**. Resume Gate A v5 immediately. No additional IFCON key-debug/NAND investigation is required for this serial avalanche.

## 16. Future native PARTY service CLI — Gate B candidate

Native `playback party` handlers include:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

Preferred future control plane after Gate A passes.

## 17. Native USB service CLI — retained backup evidence

```text
runtime CLI device       /dev/drvcli
USB serial device        /dev/ttyUSB0
driver prefix            pl2303
serial rule              5555555 + eighth digit 0..9
recommended serial       55555550
handshake                 Snmk2bp   (exact 7 ASCII bytes, no CR/LF)
success prompt            USB-CLI Enabled / Command>
```

## 18. Shell/runbook constraints

Physically observed sparse shell:

```text
cksum / od / tr unavailable
`busybox` command unavailable
/usr/bin/md5sum available
```

`/dev/kmem` does not support the attempted direct `dd`/seek access on Frank; use the validated Sony `kmem.ko` ioctl+mmap ABI when kernel-memory probing is required.

Do not assume applets exist. Do not paste `exit` into an interactive telnet command block; it exits the serving session.

## 19. Closed routes / non-goals

Do not reopen without contradictory evidence:

- AirPlay Classic protocol/mDNS/TLS/PIN;
- Apple-Challenge entropy issue;
- EffectSound as product architecture;
- “Frank only supports 48 kHz”;
- physical RCA selection as PARTY requirement;
- standalone `libX2.so` process as equivalent to initialized `bdpprog` host context;
- fabricated `sRM`/`sMsg` semantics;
- old pre-v4 Gate B physical artifact;
- treating legacy 0258/0259/0260 aggregate changes as trusted merely because they boot;
- direct `dd`/NAND writes as clean-baseline installation shortcut;
- using `diag pin=0/1` as key-debug state;
- treating the `aw2s_input_*` avalanche as IFCON `b_s_key_debug`;
- r1 `/bin/t` telnet alias;
- r2 `/telnetd -l/bin/sh&` telnet design;
- copying DeepSeek's historical overlong string overwrite into the clean baseline.
