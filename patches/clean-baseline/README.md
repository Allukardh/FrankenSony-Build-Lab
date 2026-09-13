# Clean M16.R.0257-derived baseline tooling

These scripts reproduce and audit the project-controlled clean-root baseline for Frank without committing proprietary Sony binaries.

Current authority: `docs/worklog/2026-09-13-uart-global-log-gate-forensics.md`.

## Scope

The firmware delta remains intentionally minimal:

```text
official M16.R.0257-derived firmware
+ proven 16-byte persistent launch hook in bdpprog
+ short wrapper command inside Sony's original 19-byte string allocation
+ /bin/franktel wrapper invoking the physically proven telnetd argv
```

No region-free change, Sony-host block, Force-UPG/fast-init edit, IFCON key-debug patch, serial-print suppression, or unrelated historical 0258/0259/0260 experiment belongs to this firmware baseline.

## r3 telnet/root — PHYSICAL PASS

```text
bdpprog command slot:
/bin/franktel &

/bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Physical Frank result: TCP/23 opens directly to root `#`, without username/password.

r3 properties:

- rebuilt from exact official M16.R.0257;
- same physically proven 16-byte startup hook/timing;
- command mutation stays wholly inside Sony's original 19-byte allocation;
- following NUL and `telnetd invoked ok` remain byte-identical to official;
- `/usr/sbin/telnetd` remains byte-identical official;
- no BusyBox alias trick.

## UART runtime state — CLEAN BASELINE STILL PENDING

The firmware/rootfs itself is clean and audited, but the final clean-baseline acceptance is **not yet closed** because the Frank's persistent UART runtime state is still different from the proven original behavior.

Original physical reference: `BDV-E2100_boot_115200(COMO ERA).txt`.

Original behavior:

```text
low-level/preloader/ARM2 boot output
 -> normal boot mode
 -> write dram: SBDV
 -> UART becomes quiet
```

The original capture does not contain the later Linux/userspace flood (`enable log`, `enable cli input`, `aw2s_input_key`, playback/ACFG/UI traces).

Current altered behavior includes:

```text
enable log
enable cli input
kernel/module output
bdpprog/playback/ACFG/UI traces while the user operates Frank
```

This is a real state difference. The fact that the individual UI trace callsites are original Sony code does **not** mean their continuous exposure on UART is the original product state.

## IFCON key-debug hypothesis — closed

Read-only physical r3 probe:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

Therefore the global UART flood is not caused by `b_s_key_debug`.

## Global UART log/CLI gate — current active forensic path

Static reverse of the exact official M16.R.0257 kernel proves that a boot word at kernel VA `0xfd0080e8` controls at least two independent gates:

```text
bit 0 = 1 -> disable log
bit 0 = 0 -> enable log

bit 1 = 1 -> disable cli input
bit 1 = 0 -> enable cli input
```

The corresponding bootloader physical register is `0x700080e8`.

Official U-Boot also exposes a native `dis_log` command. Its handler edits a field in the `upg_status` structure and persists it through `_i_set_upg_status_into_nand` to the NAND `upg_status` partition. This is strong evidence that the UART print state can persist independently of rootfs/firmware updates.

However, the exact translation between the persisted `upg_status` field and the final kernel boot word is **not yet closed**. Do not issue `dis_log on/off` or write NAND until that mapping is proven.

## Pre-incident NAND reference found

The preserved folder `NAND_BACKUP_2026-08-31_DO_NOT_MODIFY` contains a raw `upg_status.bin` captured before the DeepSeek Force-UPG incident.

Identity:

```text
size   1,048,576
MD5    fab6ff1f924b42824ca76cfada42ef16
SHA256 8f8875d82404320349e4b51aebb7db4d0ac3150d237189a52f8d28fe23d2199e
```

The first valid structure is 0xAC bytes. At structure offset `+0xA0`, the pre-incident value is `0x00000000`.

This is important: do **not** infer that the original quiet state corresponds to `upg_status+0xA0 = 0xFF`. The U-Boot command semantics and the persistent field require an additional translation step that is still under investigation.

## r4 — REJECTED / NEVER FLASH

A temporary r4 candidate replaced two original Sony `c_dbg_stmt()` callsites with ARM NOPs to suppress:

```text
aw2s_input_key= %d
aw2s_input_kongge= %d
```

That package was byte-level audited correctly but solved the wrong problem. It would hide two symptoms while leaving the global UART log/CLI state untouched. It was never physically flashed.

Do not reintroduce the two-NOP patch.

## Canonical r3 identities

```text
bdpprog
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b

rootfs
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b
size   77,791,232

4.bin
SHA256 06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53
size   80,972,848
inner XOR-u32 0x0d9f8d55

UPDATA_M16R0258_CLEAN_ROOT.zip
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
size   107,023,773
```

Classification:

```text
r3 firmware/rootfs audit   PASS
r3 telnet/root physical    PASS
original UART runtime      PENDING RESTORATION
final clean baseline       PENDING
r4                          REJECTED / NEVER FLASH
```

Gate A v5 remains held until the original quiet UART log/CLI state is restored and cold-boot verified.
