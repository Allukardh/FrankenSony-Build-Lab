# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical state:** clean M16.R.0258 **r3** updater accepted normally; direct-root telnet TCP/23 is **PHYSICAL PASS**; Sony UI/runtime remains M16.R.0257-derived.  
**Firmware/rootfs state:** r3 is clean and audited.  
**Final clean-baseline state:** **PENDING one physical repair/acceptance gate**: restore the two proven fast-init UART bytes through Sony's native registry path and cold-boot verify original quiet behavior.  
**Rejected:** r1, r2, and the never-flashed r4 UI-trace-suppression candidate.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate:** read-only native registry confirmation -> operator-authorized `NMS_OUTPUT=1` + `NMS_INPUT=1` -> cold-boot acceptance -> Gate A v5.

> Restart point: read this file, then `docs/worklog/2026-09-13-fast-init-uart-gate-native-repair.md`. The global UART cause is now proved. Do not return to IFCON key-debug, `upg_status`, individual `aw2s_*` suppression, or guessed/raw MTD repair.

## 1. AirPlay/product state

AirPlay Classic transport is already **RUNTIME/PHYSICAL PASS** with Shairport Sync 5.5.1. Native 44.1 kHz is solved.

Target product architecture remains:

```text
AirPlay/Shairport PCM
 -> Sony PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

Source policy:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

AirPlay must be audible only when the user manually selects AUDIO; no automatic source switching.

Gate A v5 is prepared but remains blocked until final clean-baseline UART acceptance.

## 2. r3 telnet/root — PHYSICAL PASS

r3 design:

```text
bdpprog command slot: /bin/franktel &

/bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Properties:

- rebuilt from exact official M16.R.0257;
- proven 16-byte launch hook/timing;
- command fits inside Sony's original 19-byte allocation;
- following NUL and adjacent `telnetd invoked ok` remain byte-identical to official;
- official Sony/BusyBox `/usr/sbin/telnetd` unchanged;
- exact proven `-l /bin/sh` argv preserved.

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

Classification:

```text
firmware/rootfs build+audit = PASS
telnet/root physical       = PASS
UART cause                  = PROVED
UART repair physical       = PENDING
final clean baseline       = PENDING
```

## 3. Proven original UART behavior

Physical reference:

```text
BDV-E2100_boot_115200(COMO ERA).txt
```

Original Frank prints low-level/preloader/ARM2 boot output and then becomes quiet. It does **not** continue as a permanent Linux/userspace diagnostic console.

The altered state instead exposes:

```text
enable log
enable cli input
kernel/module startup
bdpprog/playback/ACFG/UI traces
aw2s_input_key / aw2s_input_kongge while the user operates Frank
Ctrl-C -> Sony Password/service path
```

The individual Sony trace callsites are original code. Their UART exposure is a symptom of the global boot gate, not code that should be NOPed.

## 4. False UART branches — CLOSED

### IFCON key-debug

Physical r3 read-only probe of official `bdpdrv.ko`:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

Therefore `b_s_key_debug` is not the UART flood cause.

### `upg_status`

Current physical `upg_status` was compared byte-for-byte with the pre-incident valid backup:

```text
MD5    fab6ff1f924b42824ca76cfada42ef16
SHA256 8f8875d82404320349e4b51aebb7db4d0ac3150d237189a52f8d28fe23d2199e
bytes different = 0
```

Therefore the current `upg_status` store is not the cause either. Do not run `dis_log` as a repair for this fault.

Also closed:

- `Power Mode` alone;
- Force-UPG `+0x3E3` alone;
- r4 two-NOP `aw2s_*` suppression;
- direct `bdpdrv.ko` key-debug patches.

## 5. Global UART gate — CAUSAL CHAIN PROVED

The exact official M16.R.0257 U-Boot reads persistent bytes from `fast_init_param` and constructs the word written to:

```text
0x700080e8
```

For normal boot, the relevant logic is:

```text
flags = 0
if fast_init_param[0x143] == 1: flags |= 1
if fast_init_param[0x144] == 1: flags |= 2
write flags -> 0x700080e8
```

The exact official kernel consumes that word through VA:

```text
0xfd0080e8
```

with semantics:

```text
bit 0 = 1 -> disable log
bit 0 = 0 -> enable log

bit 1 = 1 -> disable cli input
bit 1 = 0 -> enable cli input
```

This closes the complete boot chain from persistent NAND state to the observed UART behavior.

## 6. Physical pre-incident vs current fast-init state

The authoritative pre-incident values are the bytes explicitly read from the **second valid USB-backed physical backup** preserved in the historical log:

```text
fast_init_param +0x142..+0x145 = 01 01 01 00
fast_init_param +0x3E5..+0x3E8 = 00 FF 00 10
```

Current physical dump:

```text
+0x142 = 00
+0x143 = 00
+0x144 = 00
```

For the normal UART gate, the proven relevant pair is:

```text
PRE-INCIDENT
+0x143 = 01
+0x144 = 01
 -> flags 0x03
 -> disable log + disable CLI
 -> original quiet UART

CURRENT
+0x143 = 00
+0x144 = 00
 -> flags 0x00
 -> enable log + enable CLI
 -> current verbose UART/service input
```

`+0x142` belongs to a different/diagnostic branch and is **not part of the minimal current repair**.

Do not substitute official-package image zeros for the real pre-incident hardware state.

## 7. DeepSeek historical mistake — CLOSED

Historical work had already observed the real hardware state equivalent to:

```text
bytes 322-325 = 01 01 01 00
```

Later, those persistent bytes were compared against zeros from the update-package image and the live bytes were zeroed. That inverted the meaning of the real device state.

A factory/default fill such as `FF` would not restore quiet mode either: U-Boot tests `byte == 1`, not merely nonzero.

Never repeat the historical full-partition live rewrite of `/dev/mtdblock24`.

## 8. Sony-native repair path — OFFLINE PROVED

Exact official `bdpdrv.ko` `ifcon_rw_registry` mapping:

| Registry | Sony name | fast_init_param offset |
|---:|---|---:|
| `0x1F` / 31 | `DMS_OUTPUT` | `+0x142` |
| `0x20` / 32 | `NMS_OUTPUT` | `+0x143` |
| `0x21` / 33 | `NMS_INPUT` | `+0x144` |
| `0x58` / 88 | `D_USB_CLI_FLAG` | `+0x3E5` |

Exact official `bdpprog` exports:

```text
d_rw_registry @ 0x00795c58
```

Its normal path uses Sony `rm_get` / `rm_set` and the driver registry implementation, not raw shell `dd` against the MTD partition.

The built-in service CLI registers:

```text
setreg_rw
Registry Read/Write
access class 5
handler 0x00649d1c
```

Handler syntax is proved as:

```text
setreg_rw r <ITEM>
setreg_rw w <ITEM> <VALUE>
```

Therefore the narrow native repair targets are exactly:

```text
NMS_OUTPUT -> registry 0x20 -> +0x143
NMS_INPUT  -> registry 0x21 -> +0x144
```

Conceptual repair, **not yet operator-authorized/executed**:

```text
setreg_rw w NMS_OUTPUT 1
setreg_rw w NMS_INPUT 1
```

Do not touch `DMS_OUTPUT/+0x142` or `D_USB_CLI_FLAG/+0x3E5` as part of this repair.

## 9. UART service access — OFFLINE PROVED

The `Password:` prompt reached by Ctrl-C on the currently exposed UART belongs to `bdpprog`'s own service CLI, not a Linux login.

The exact executable contains the access-class-5 service credential required by `setreg_rw`:

```text
bp2012somt80
```

That branch calls `dm_control_kernel_log(0)` and then `SetAccessRight(5)`.

`dm_control_kernel_log(0)` is only a runtime one-byte assignment inside `bdpprog`; it does not persist to NAND. Other literal passwords select different permission classes; classes 4/5/6 are distinct, not a simple numeric hierarchy.

## 10. Immediate physical gate

No persistent write is authorized yet.

First, physically prove the native read-only path on UART:

```text
Ctrl-C
Password: bp2012somt80
setreg_rw r NMS_OUTPUT
setreg_rw r NMS_INPUT
```

Expected current values: both `0`.

After that read-only confirmation, obtain explicit operator authorization for the only persistent changes:

```text
NMS_OUTPUT 0 -> 1
NMS_INPUT  0 -> 1
```

Then read back through the same native CLI, shut down normally, remove AC power, and perform a true cold boot.

PASS requires simultaneously:

```text
+0x143 = 01
+0x144 = 01
no persistent "enable log" / "enable cli input" flood
UART matches the physical COMO ERA quiet behavior
r3 direct-root telnet remains functional
```

When PASS is physical, mark the clean baseline accepted and immediately resume the already-prepared FunctionStatus Gate A v5, followed by native PARTY/AirPlay integration.

## 11. Updater/version policy

Runtime/UI remains Sony M16.R.0257-derived. Updater metadata M16.R.0258 is the clean-root deployment version.

Reserve **M16.R.0259** for the next meaningful feature deployment, expected AirPlay integration after baseline acceptance.

## 12. Closed/safety constraints

Do not reopen without contradictory evidence:

- AirPlay Classic protocol/mDNS/TLS/PIN;
- EffectSound as product architecture;
- `b_s_key_debug` as the UART cause;
- `upg_status` as the current UART cause;
- `Power Mode` alone as the UART gate;
- direct NAND/MTD/UBI writes as installation/diagnostic shortcut;
- suppressing `aw2s_*` callsites as baseline fix;
- r1/r2 telnet designs;
- r4 two-NOP suppression;
- DeepSeek's historical overlong telnet string overwrite.
