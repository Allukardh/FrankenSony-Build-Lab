# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical state:** clean M16.R.0258 r2 updater was accepted normally; Sony UI/runtime still reports M16.R.0257; telnet TCP/23 remains refused.  
**Trusted runtime baseline:** exact Sony M16.R.0257-derived binaries/modules plus only current-project audited deltas.  
**Current canonical updater candidate:** clean **M16.R.0258 r3**, rebuilt from exact official 0257 after forensic comparison with the historically working DeepSeek 0259/0260 telnet implementation.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate:** physically flash 0258 r3, prove stable direct-root telnet, then sanitize/verify surviving key-debug state before Gate A v5 resumes.

> Restart point: read this file, then `docs/worklog/2026-09-12-clean-baseline-0258-r3-deepseek-telnet-forensics.md`. r1 and r2 are rejected. Do not return to AirPlay Gate A until r3 root and non-debug cold-boot acceptance pass.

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

## 5. Gate A v5 — ready, runtime blocked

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

**Do not run v5 until the clean-baseline physical gate passes.**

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

The 0260 remains an untrusted aggregate firmware, but its telnet behavior is accepted as physical evidence because it was stable and repeatedly used successfully.

## 7. Exact DeepSeek telnet forensics — CLOSED

Direct byte comparison of exact official 0257, hook-only reference and preserved working `rootfs_v2` closes what DeepSeek actually did.

Known hook:

```text
stub file offset 0x00A9F9B0, VA 0x00AA79B0, 12 bytes
main file offset 0x00F5E424, VA 0x00F66424, 4 bytes
stub bytes  1f402de9 b6d115eb 9afa12ea
main branch 6105edea
```

Sony's original command allocation starts at file offset `0x01715C26`:

```text
/usr/sbin/telnetd &\0telnetd invoked ok\0...
```

The stable historical 0259/0260 wrote:

```text
/usr/sbin/telnetd -l /bin/sh &\0oked ok\0...
```

Therefore:

- the exact physically proven direct-root invocation is `/usr/sbin/telnetd -l /bin/sh`;
- the historical replacement exceeded Sony's 19-byte command slot;
- the overrun changed 13 byte values only in the adjacent diagnostic text `telnetd invoked ok`;
- no executable code was overwritten by that long string;
- this explains why DeepSeek's implementation was dirty but physically stable.

Do not copy the overrun into the clean baseline.

## 8. Sony `/usr/sbin/telnetd` identity

Official 0257 file:

```text
size   584,608
MD5    6c575c810179ec868590ffae3fe52d8a
SHA256 d84cd07f50c84a3538fff1aeb3f64aa355b8cfaf015de230e2756a9968c42e24
```

It is part of the BusyBox 1.17.2 multicall hardlink family. Applet dispatch therefore depends on basename/argv[0].

This explains the physical r1 failure exactly.

## 9. Updater/version policy

Target remains:

```text
Sony M16.R.0257-derived runtime
+ persistent direct-root telnet only
+ no login/password prompt
+ official bdpdrv.ko
+ no unrelated legacy changes
```

`upg_check_version` compares incoming metadata to compiled current main `M16.R.0257`; `M16.R.0258` is the minimum accepted newer updater version.

Policy:

- runtime/UI may intentionally keep showing Sony M16.R.0257;
- updater metadata is FrankenSony deployment versioning;
- rebuild-only corrections do not consume a version;
- clean-baseline r1/r2/r3 remain metadata **0258**;
- reserve **0259** for a meaningful feature deployment, expected AirPlay integration.

## 10. 0258 r1 — REJECTED

Design:

```text
/bin/t -l /bin/sh &
/bin/t -> /usr/sbin/telnetd
```

Physical serial:

```text
[IPCD]CMD: /bin/t -l /bin/sh &
telnetd invoked ok
t: applet not found
```

Cause: BusyBox saw basename/argv[0] `t`.

```text
ZIP SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5        a5d6fd030413fc08fea17e48f31b611c
```

Never flash again.

## 11. 0258 r2 — REJECTED

Design:

```text
/telnetd -l/bin/sh&
/telnetd -> /usr/sbin/telnetd
```

Physical update succeeded normally, but TCP/23 still returned connection refused. No corresponding serial failure line was captured, so the precise runtime failure is not claimed. The compressed `-l/bin/sh` argument syntax had never been physically validated on this BusyBox and the design is rejected.

```text
ZIP SHA256 43e0046ac24d5f8d2359ee574cf2cb6799e1a818393ae8ba3b9799b1063528e4
MD5        125a651aa973098946c745129c9faf0b
```

Never flash again.

## 12. 0258 r3 — CURRENT CANONICAL CANDIDATE

r3 preserves the exact 0259/0260-proven telnetd argv without historical string corruption.

`bdpprog` command slot:

```text
/bin/franktel &
```

Rootfs wrapper `/bin/franktel`:

```sh
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Properties:

- rebuilt from exact official 0257, not from r1/r2;
- uses the same proven 16-byte startup hook/timing;
- command is 15 bytes inside Sony's 19-byte allocation;
- remaining bytes are NUL-filled;
- original following NUL is untouched;
- adjacent `telnetd invoked ok` is untouched byte-for-byte;
- `/usr/sbin/telnetd` is byte-identical official;
- exact known-good separate args `-l` and `/bin/sh` are passed;
- no alias-based BusyBox dispatch trick.

### r3 identities

`bdpprog`:

```text
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b
```

Rootfs:

```text
size   77,791,232
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b
```

MediaTek `4.bin`:

```text
size   80,972,848
SHA256 06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53
rootfs offset 0x002C9950
inner XOR-u32 0x0D9F8D55
BIT/PITIT/XoRS/SRoX PASS
```

Final package:

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
size   107,023,773
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

Independent audit PASS includes:

- Sony MAIN/MB version/checksum/size;
- exact embedded 4.bin/rootfs;
- MediaTek inner XOR and BIT/PITIT;
- exact r3 `bdpprog`;
- exact 44-byte `/bin/franktel` wrapper;
- exact official `/usr/sbin/telnetd` SHA256;
- official `bdpdrv.ko`;
- Heartily Demo;
- exact 16-byte hook;
- command-string mutation wholly inside original slot;
- adjacent `telnetd invoked ok\0` exact official.

Classification: **OFFLINE BUILD/AUDIT PASS / PHYSICAL PENDING**.

Detailed evidence: `docs/worklog/2026-09-12-clean-baseline-0258-r3-deepseek-telnet-forensics.md`.

## 13. Key-debug — open and isolated from telnet

The serial key-event avalanche survived replacement of legacy 0260 rootfs with clean 0258, so it is not explained by legacy rootfs corruption alone.

Exact 0257 reverse:

```text
d_ifcon_set_key_dbg @ 0x007916D0
rm_set subcommand   0x100
argument size       1 byte
0 = OFF
1 = ON
```

Sony commands:

```text
keycheck_on  -> KeySircs Check        # NEVER RUN
keycheck_fn  -> KeySircs Check Finish -> OFF
```

Official `bdpdrv.ko` is deliberately unchanged:

```text
SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

Historical `diag pin=0/1` was changed by deliberate hardware GPIO/strap tests. Proven surface: CXD90019 P183/GPIO4 at JL319. Do not use diag-pin state as proxy for key-debug runtime state.

Known `fast_init_param` anchors retained for read-only comparison:

```text
+0x149 D_DIAG_MODE
+0x3E3 Force UPG one-shot
+0x3E5 D_USB_CLI_FLAG
+0x142/+0x143/+0x144 boot-state bytes
```

Force UPG `+0x3E3` is not a persistent key-debug toggle. Do not write guessed values.

## 14. Next physical gate

Flash only r3 through the proven normal Sony optical/UI updater.

Expected serial command:

```text
[IPCD]CMD: /bin/franktel &
```

Then telnet must accept TCP/23 and open directly to:

```text
#
```

No username/password.

Verify:

```sh
/usr/bin/md5sum /usr/local/bin/bdpprog
```

Expected:

```text
ef89fe9653bb4f509a9d320c3ac53a00
```

Only after root PASS:

1. capture persistent state read-only;
2. back up/hash `fast_init_param` externally before any write;
3. test Sony native `keycheck_fn` OFF path;
4. observe immediate serial effect;
5. true cold AC cycle;
6. PASS only if avalanche remains absent;
7. if it returns, stop and identify persistent boot-time actor before changing NAND.

No direct NAND/MTD/UBI installation writes. No `bdpdrv.ko` printk suppression. No blind fast-init reset.

## 15. Future native PARTY service CLI — Gate B candidate

Native `playback party` handlers include:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

Preferred future control plane after Gate A passes.

## 16. Native USB service CLI — retained backup evidence

```text
runtime CLI device       /dev/drvcli
USB serial device        /dev/ttyUSB0
driver prefix            pl2303
serial rule              5555555 + eighth digit 0..9
recommended serial       55555550
handshake                 Snmk2bp   (exact 7 ASCII bytes, no CR/LF)
success prompt            USB-CLI Enabled / Command>
```

## 17. Shell/runbook constraints

Physically observed sparse shell:

```text
cksum / od / tr unavailable
`busybox` command unavailable
/usr/bin/md5sum available
```

Do not assume applets exist. Do not paste `exit` into an interactive telnet command block; it exits the serving session.

## 18. Closed routes / non-goals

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
- r1 `/bin/t` telnet alias;
- r2 `/telnetd -l/bin/sh&` telnet design;
- copying DeepSeek's historical overlong string overwrite into the clean baseline.
