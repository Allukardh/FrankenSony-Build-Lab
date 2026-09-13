# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical state:** clean M16.R.0258 **r3** updater accepted normally; direct-root telnet TCP/23 is **PHYSICAL PASS**; Sony UI/runtime remains M16.R.0257-derived.  
**Firmware/rootfs state:** r3 is clean and audited.  
**Final clean-baseline state:** **PENDING** because the persistent UART log/CLI state is still not restored to the proven original quiet behavior.  
**Rejected:** r1, r2, and the never-flashed r4 UI-trace-suppression candidate.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate:** restore the original UART global log/CLI state, cold-boot verify it, then resume Gate A v5.

> Restart point: read this file, then `docs/worklog/2026-09-13-uart-global-log-gate-forensics.md`. Do not treat the UART flood as IFCON `b_s_key_debug`; that hypothesis is physically falsified. Do not suppress individual Sony UI trace callsites.

## 1. AirPlay/product state

AirPlay Classic transport is already **RUNTIME/PHYSICAL PASS** with Shairport Sync 5.5.1. Native 44.1 kHz is also solved.

Target product architecture remains:

```text
AirPlay/Shairport PCM
 -> Sony PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

Source policy remains:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

AirPlay is audible only when the user manually selects AUDIO; no automatic source switching.

Gate A v5 is prepared but remains **BLOCKED** until the clean-baseline UART state is restored.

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
- command fits entirely inside Sony's original 19-byte allocation;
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
UART original state        = PENDING
final clean baseline       = PENDING
```

## 3. Proven original UART behavior

Physical reference capture:

```text
BDV-E2100_boot_115200(COMO ERA).txt
```

The original Frank behavior is not a continuous Linux/userspace diagnostic console. The capture shows low-level/preloader/ARM2 boot output, including:

```text
Power Mode = 0x0
upg pin=1, diag pin=1
normal boot mode!
...
write dram: SBDV
```

and then the UART becomes quiet. It does **not** continue with the later Linux/kernel/bdpprog/UI flood.

The altered state instead exposes:

```text
enable log
enable cli input
kernel/module startup
bdpprog/playback/ACFG/UI traces
aw2s_input_key / aw2s_input_kongge while the user operates Frank
```

The individual `aw2s_*` trace callsites exist in original Sony `bdpprog`, but their continuous exposure on UART is **not** the original physical product behavior. They are symptoms of the global UART logging gate being open.

## 4. IFCON key-debug hypothesis — CLOSED

Read-only physical r3 probe of official `bdpdrv.ko`:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

Therefore the current UART flood is not caused by `b_s_key_debug`.

Do not use `keycheck_on`, `keycheck_fn`, guessed fast-init bytes, or a `bdpdrv.ko` patch to fix this UART issue.

## 5. Global UART log/CLI gate — ACTIVE FORENSIC PATH

Static reverse of the exact official M16.R.0257 kernel closes the real gate.

A boot word at kernel VA:

```text
0xfd0080e8
```

controls at least:

```text
bit 0 = 1 -> disable log
bit 0 = 0 -> enable log

bit 1 = 1 -> disable cli input
bit 1 = 0 -> enable cli input
```

The corresponding bootloader physical register is:

```text
0x700080e8
```

This explains why the altered state simultaneously exposes verbose logging and serial CLI behavior such as Ctrl-C reaching a password/service path.

`Power Mode` is not accepted as the cause: verbose captures exist with `Power Mode = 0x0` while still printing `enable log` and `enable cli input`.

## 6. Official U-Boot `dis_log` mechanism

The exact official U-Boot contains a native command:

```text
dis_log
```

with options including `on`, `off`, `app`, `driver`, `mmw`, `mw`, and `sys`.

Reverse of its handler proves it edits a field in the in-memory `upg_status` structure and persists through:

```text
_i_set_upg_status_into_nand
```

to the NAND partition:

```text
upg_status
```

Thus Sony/MediaTek explicitly designed UART print state to be persistent outside the rootfs/firmware update payload. This is a strong explanation for why reflashing original firmware can leave the altered UART state intact.

However, **do not execute `dis_log on/off` yet**. The exact translation between the persisted field and the final kernel boot word still needs to be closed.

## 7. Pre-incident NAND reference — FOUND

Preserved Drive folder:

```text
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY
```

contains `upg_status.bin` captured before the DeepSeek Force-UPG incident.

Identity:

```text
size   1,048,576
MD5    fab6ff1f924b42824ca76cfada42ef16
SHA256 8f8875d82404320349e4b51aebb7db4d0ac3150d237189a52f8d28fe23d2199e
```

The first valid `upg_status` structure is 0xAC bytes. At structure offset `+0xA0`, the pre-incident value is:

```text
0x00000000
```

This blocks a premature inference that original quiet mode simply means persistent `+0xA0 = 0xFF`. The official `dis_log` semantics and the pre-incident raw backup must be reconciled before any persistent write.

## 8. DeepSeek/Cherry chronology — corrected

Before the incident, browser/telnet root work did not cause the UART userspace flood. A complete NAND backup was taken before Force-UPG experimentation.

DeepSeek later instructed:

```sh
printf '\x01' | dd of=/dev/mtdblock24 bs=1 seek=995 conv=notrunc
```

where offset 995 (`0x3E3`) is the Force-UPG one-shot in `fast_init_param`.

The first later verbose capture showed `Not Force UPG mode!`, yet already exposed `enable log`, `enable cli input`, and userspace UI traces.

DeepSeek subsequently prescribed the unsafe full-partition live rewrite:

```sh
dd if=/dev/mtdblock24 of=/mnt/sda1/fip.bin bs=4096
printf '\x01' | dd of=/mnt/sda1/fip.bin bs=1 seek=995 conv=notrunc
dd if=/mnt/sda1/fip.bin of=/dev/mtdblock24 bs=131072
```

That operation hung and required a power cycle. Never repeat direct live full-partition `/dev/mtdblock24` writes.

Later attempts to zero Force-UPG and USB-CLI-related fast-init bytes did not restore the quiet UART state. Therefore those bytes are not accepted as the final UART gate.

## 9. r4 — REJECTED / NEVER FLASH

The never-flashed r4 candidate NOPed two original Sony `c_dbg_stmt()` callsites:

```text
file 0x005B3B40: 44 F8 26 EB -> 00 00 A0 E1
file 0x005B3B7C: 35 F8 26 EB -> 00 00 A0 E1
```

Although the package-level audit was correct, the fix was conceptually wrong: it would hide two UI trace symptoms while leaving the global UART log/CLI state untouched.

```text
r4 = REJECTED / NEVER FLASH
```

Do not suppress original Sony trace callsites in the clean baseline.

## 10. Immediate next gate

Before any write:

1. read the **current** `upg_status` partition (`mtd22`) to USB only;
2. hash it;
3. compare byte-for-byte with the pre-incident `upg_status.bin` backup, especially the first 0xAC-byte structure and field `+0xA0`;
4. if different, reverse only the actual deltas against the official U-Boot semantics;
5. if identical, continue tracing the preloader/boot handoff that generates `0x700080e8`;
6. only after the mapping is proved, restore the Sony state using its native mechanism or an equivalently minimal, guarded change;
7. cold-boot acceptance requires the UART to match the original quiet behavior while r3 telnet remains functional.

No NAND write is authorized at this stage.

## 11. Updater/version policy

Runtime/UI remains Sony M16.R.0257-derived. Updater metadata M16.R.0258 is the clean-root deployment version.

Reserve **M16.R.0259** for the next meaningful feature deployment, expected AirPlay integration after baseline acceptance.

## 12. Closed/safety constraints

Do not reopen without contradictory evidence:

- AirPlay Classic protocol/mDNS/TLS/PIN;
- EffectSound as product architecture;
- `b_s_key_debug` as the cause of the UART flood;
- `Power Mode` alone as the UART log gate;
- direct NAND/MTD/UBI writes as an installation/diagnostic shortcut;
- suppressing `aw2s_*` callsites as a baseline fix;
- r1/r2 telnet designs;
- r4 two-NOP suppression;
- DeepSeek's historical overlong telnet string overwrite.
