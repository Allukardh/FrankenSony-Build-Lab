# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical state:** clean M16.R.0258 **r3** updater accepted normally; direct-root telnet TCP/23 is **PHYSICAL PASS**; Sony UI/runtime remains M16.R.0257-derived.  
**Trusted clean baseline:** **M16.R.0258 r3**.  
**Rejected:** r1, r2, and the never-flashed r4 UI-trace-suppression candidate.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate:** clean-baseline cleanup is closed; resume **Gate A v5** on installed r3, then proceed toward native PARTY/AudioIn integration.

> Restart point: read this file, then `docs/worklog/2026-09-13-r4-rejected-ui-trace-correction.md`. Do not reopen the historical “key-debug avalanche” theory without contradictory runtime evidence.

## 1. AirPlay Classic transport — PASS

**[RUNTIME✓] [PHYSICAL✓]** Shairport Sync 5.5.1 Classic is stable on Frank. Connect/play, pause/resume, seek/track navigation and reconnect passed. Decisive old-platform fix: mbedTLS entropy through `/dev/urandom`.

```text
TEST5 artifact SHA256 c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e
TEST5 config   SHA256 1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

Do not reopen Classic protocol/mDNS/TLS/PIN/Apple-Challenge hypotheses without contradictory evidence.

## 2. Native audio architecture — PARTY inside AudioIn/MPC

Native 44.1 kHz is accepted:

```text
SE_DEFAULT_FS selector 0x00200152
value 4 = 44.1 kHz
runtime clock probe ~= 44.1 kframes/s
```

Static reverse proves the intended product path:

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

EffectSound/AudMix remains laboratory evidence only and is superseded as product architecture.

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

Gate A v4 physically reached the genuine host-runtime boundary without crashing:

```text
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
RC=90
```

Accepted artifact:

```text
CI run        34702719216
artifact      10300334959
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256    6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Do not extend the standalone-XIF shim or invent `sRM`/`sMsg` semantics.

## 5. Gate A v5 — READY TO RESUME

Official M16.R.0257 `bdpprog` exports:

```text
_u1_Func_Status @ 0x018E3823, size 1
```

Gate A v5 dynamically resolves that symbol from the running executable and reads one byte from `/proc/<pid>/mem` O_RDONLY.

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

The previous hold for a serial/key-debug cleanup is removed. Installed r3 is the accepted clean baseline.

## 6. Legacy 0260 — rejected baseline, retained as forensic oracle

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

Historical hook-only reference:

```text
MD5    f62c07a4f95ac52c88c10dd9108c473a
SHA256 8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
```

The old 0260 remains an untrusted aggregate firmware, but its stable telnet behavior is accepted as physical evidence.

## 7. DeepSeek telnet forensics — CLOSED

Known hook:

```text
stub file offset 0x00A9F9B0, VA 0x00AA79B0, 12 bytes
main file offset 0x00F5E424, VA 0x00F66424, 4 bytes
stub bytes  1f402de9 b6d115eb 9afa12ea
main branch 6105edea
```

Sony original command area:

```text
/usr/sbin/telnetd &\0telnetd invoked ok\0...
```

Historical working 0259/0260:

```text
/usr/sbin/telnetd -l /bin/sh &\0oked ok\0...
```

Therefore the physically proven argv is exactly `/usr/sbin/telnetd -l /bin/sh`. The historical long replacement overran only adjacent diagnostic text, not executable code. Never copy that overrun into the clean baseline.

Sony `/usr/sbin/telnetd` official identity:

```text
size   584,608
MD5    6c575c810179ec868590ffae3fe52d8a
SHA256 d84cd07f50c84a3538fff1aeb3f64aa355b8cfaf015de230e2756a9968c42e24
```

It is BusyBox 1.17.2 multicall, so basename/argv[0] controls applet dispatch.

## 8. M16.R.0258 r1/r2 — PERMANENTLY REJECTED

r1:

```text
/bin/t -l /bin/sh &
/bin/t -> /usr/sbin/telnetd
```

Physical result: `t: applet not found`.

```text
ZIP SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5        a5d6fd030413fc08fea17e48f31b611c
```

r2:

```text
/telnetd -l/bin/sh&
/telnetd -> /usr/sbin/telnetd
```

Updater accepted but TCP/23 refused. Exact runtime failure was not captured.

```text
ZIP SHA256 43e0046ac24d5f8d2359ee574cf2cb6799e1a818393ae8ba3b9799b1063528e4
MD5        125a651aa973098946c745129c9faf0b
```

Never flash r1 or r2 again.

## 9. M16.R.0258 r3 — CANONICAL CLEAN BASELINE / PHYSICAL PASS

Design:

```text
bdpprog command slot: /bin/franktel &

/bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Properties:

- rebuilt from exact official M16.R.0257;
- uses the proven 16-byte launch hook/timing;
- command fits wholly inside Sony's original 19-byte allocation;
- remaining bytes are NUL-filled;
- following NUL untouched;
- adjacent `telnetd invoked ok` untouched;
- official `/usr/sbin/telnetd` unchanged;
- exact separate `-l` and `/bin/sh` argv preserved.

Physical result:

```text
TCP/23 -> direct root #
no username/password
```

Identities:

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

UPDATA_M16R0258_CLEAN_ROOT.zip
size   107,023,773
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

Classification: **OFFLINE BUILD/AUDIT PASS + PHYSICAL TELNET PASS + CLEAN BASELINE ACCEPTED**.

## 10. Historical “key-debug avalanche” — MISCLASSIFICATION CLOSED

Runtime probe on installed clean r3:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

Thus the actual IFCON key-debug flag is OFF while the serial UI output is visible.

The original Cherry/DeepSeek chronology was recovered from the SQLite snapshot. The first preserved serial file associated with the episode is:

```text
01a055d3-85c7-7125-ba12-0ef4e0d7f760.txt
```

That capture explicitly contains:

```text
normal boot mode!
Not Force UPG mode!
enable log
aw2s_input_key= ...
aw2s_input_kongge= ...
```

The user then reported that the terminal generated data when interacting with Frank — "parece ações em tempo real" — and DeepSeek initially recognized it as live `bdpprog` debug/UI output.

Only later, after a dangerous full-partition `/dev/mtdblock24` write hung and required a power cycle, DeepSeek asserted without proof that a partial `dd` had enabled a persistent "debug mode". That causal claim is superseded.

The `aw2s_*` strings are original Sony UI trace sites in `pb_normal_view_key_ui()`. Their presence is not evidence of an injected DeepSeek key-debug state.

Do not manipulate `b_s_key_debug`, `keycheck_fn`, Force-UPG, or guessed `fast_init_param` bytes to remove these UI traces.

Historical direct live NAND operation that remains permanently prohibited:

```text
dd if=/mnt/sda1/fip.bin of=/dev/mtdblock24 bs=131072
```

## 11. M16.R.0258 r4 — REJECTED / NEVER FLASH

A temporary r4 candidate was built as r3 plus two NOPs that suppressed the original Sony UI trace callsites:

```text
file 0x005B3B40: 44 F8 26 EB -> 00 00 A0 E1
file 0x005B3B7C: 35 F8 26 EB -> 00 00 A0 E1
```

Its byte/package audit was valid, but its product premise was wrong. It would silence original Sony diagnostics rather than reverse a proven DeepSeek alteration.

It was never physically flashed.

```text
r4 = REJECTED / NEVER FLASH
```

For cleaner serial viewing, filter noisy known lines on the host/capture side rather than modifying Sony firmware.

## 12. Updater/version policy

Runtime/UI intentionally remains Sony M16.R.0257-derived. Updater metadata M16.R.0258 is the clean-root deployment version.

Rebuild-only corrections do not consume a feature version. Reserve **M16.R.0259** for a meaningful feature deployment, expected AirPlay integration.

## 13. Native PARTY service CLI — Gate B candidate

Known handlers include:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

Preferred future control plane after Gate A v5.

## 14. Native USB service CLI — retained recovery evidence

```text
USB serial device        /dev/ttyUSB0
driver prefix            pl2303
serial rule              5555555 + eighth digit 0..9
recommended serial       55555550
handshake                 Snmk2bp   (exact 7 ASCII bytes, no CR/LF)
success prompt            USB-CLI Enabled / Command>
```

`Command>` is the `bdpprog` service CLI. Do not conflate it with kernel `/dev/drvcli`/`cliprog`.

## 15. Shell/runbook constraints

Physically observed sparse shell:

```text
cksum / od / tr / cut unavailable in relevant tests
/usr/bin/md5sum available
```

`/dev/kmem` on this platform is not a conventional `read/seek` device; validated probes use the Sony ioctl+mmap ABI. Do not retry `dd if=/dev/kmem` as a diagnostic path.

Do not paste `exit` into an interactive telnet command block; it exits the serving session.

## 16. Closed routes / non-goals

Do not reopen without contradictory evidence:

- AirPlay Classic protocol/mDNS/TLS/PIN;
- EffectSound as product architecture;
- “Frank only supports 48 kHz”;
- physical RCA selection as PARTY requirement;
- standalone `libX2.so` process as initialized `bdpprog` host context;
- fabricated `sRM`/`sMsg` semantics;
- direct NAND/MTD/UBI writes as installation shortcut;
- using `diag pin=0/1` as IFCON key-debug state;
- treating `aw2s_input_key` / `aw2s_input_kongge` as proof of persistent IFCON key-debug;
- suppressing original Sony UI traces in the clean baseline;
- r1 `/bin/t` telnet alias;
- r2 compressed telnet syntax;
- r4 two-NOP serial suppression;
- copying DeepSeek's historical overlong telnet string overwrite.
