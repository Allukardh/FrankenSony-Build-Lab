# 2026-09-13 — Fast-init four-way baseline forensics and backup provenance correction

## Scope

This checkpoint supersedes the **backup-provenance interpretation** in `2026-09-13-fast-init-uart-gate-native-repair.md`. It does **not** supersede the already-proved U-Boot -> kernel UART causal chain, Sony registry mapping, service CLI syntax, or the rejection of raw MTD repair.

No persistent write to Frank was performed in this work. This was offline/read-only forensic reconciliation of:

1. the trusted pre-DeepSeek NAND backup;
2. the older rejected pendrive backup;
3. the current physical `fast_init_param` dump;
4. the official M16.R.0257 updater payload.

## 1. Canonical pre-DeepSeek backup — provenance is now fixed

Operator provenance is authoritative and is independently corroborated by the files now present in Drive.

Canonical folder:

```text
Frank AI Bridge/02_REFERENCE/DEVICE_BACKUPS/
  NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/
```

The files in the **root of this folder** are the final trusted backup made before DeepSeek modified Frank.

Canonical `fast_init_param.bin`:

```text
Drive ID  1Y0q6hbOnNx5rSw-zFnqWfw8fXJtViR1f
size      2,097,152
MD5       34c16c88f773ff911783aa0bb8e72c0f
SHA256    e4f4c0332ee8d0bfd54e1ae5cd365131681f0429af086f9c3d60a6336ac6c53e
```

The root backup also contains a valid 3 MiB `kernel_1.bin`:

```text
Drive ID  12y0dwzhWnUXCiGfAsdAk_u1rCzgpFIoD
size      3,145,728
```

**Permanent project rule:** unless future byte-level contradictory evidence appears, the root `NAND_BACKUP_2026-08-31_DO_NOT_MODIFY` snapshot — especially `fast_init_param` MD5 `34c16c88...` — is the canonical physical pre-DeepSeek baseline. A future session must not demote it based only on the chronology of old terminal logs.

## 2. `pen_drive_old` — auxiliary evidence, not baseline authority

The operator recovered the contents of the earlier unreliable pendrive and placed them under:

```text
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/pen_drive_old/
```

Its `kernel_1.bin` is exactly 0 bytes, reproducing the reason this backup was rejected at the time.

Old-pendrive `fast_init_param.bin`:

```text
Drive ID  15-wRa4zqTybcIE-N75vOnXDgaFzwkqFC
size      2,097,152
MD5       1f19a444830caef5d43eff779f7c4027
SHA256    4989ba9420670726e9f98e220b299bd282d10dedc64a782ea347a95cc7db4a0f
```

Direct comparison against canonical `34c16...` produced:

```text
1,984 differing bytes
144 contiguous diff regions
```

The pattern is not an alternate valid Frank state. The intact regions prove the opposite:

```text
old 0x000000..0x01FFFF == canonical 0x000000..0x01FFFF  (exact)
old 0x100000..0x11FFFF == canonical 0x100000..0x11FFFF  (exact)
old config 0x000000..0x00041F == canonical                    (exact)
old mirror 0x100000..0x10041F == canonical                    (exact)
```

Every old-vs-canonical difference is explained by eight erroneous repetitions of the first 128 KiB erase-block into locations that are `FF` in the canonical image:

```text
0x080000
0x0A0000
0x140000
0x160000
0x180000
0x1A0000
0x1C0000
0x1E0000
```

The first block contains 248 non-`FF` bytes; `8 * 248 = 1,984`, exactly the total diff count.

Therefore `pen_drive_old` is classified:

```text
backup set            = REJECTED / unreliable media
fast-init useful data = AUXILIARY CORROBORATION
```

Where its bytes are not corrupted by the repeated-block failure, they independently match the canonical root backup byte-for-byte. This materially strengthens, rather than weakens, the authority of MD5 `34c16...`.

## 3. Current physical fast-init identity

Current read-only physical dump, made before the unsuccessful key-debug probe:

```text
Drive ID  11n3ilZiE_SBVTca05e21pCu-foN4aB_6
file      fast_init_param_before_keydebug.bin
size      2,097,152
MD5       45b87de59216248daf2853f6180e8645
SHA256    92b7c070452f623d72ee827c88888f816c748391a0de658c0a399df89d498cb0
```

This remains the current physical-state reference until a later intentional persistent repair is performed.

## 4. Canonical pre-DeepSeek vs current: 410 physical bytes = 205 logical bytes

Direct byte comparison:

```text
canonical 34c16... vs current 45b87...
physical differing bytes = 410
contiguous diff regions   = 28
```

The 28 regions are exactly 14 regions in the first Sony configuration record and the same 14 regions mirrored at `+0x100000`.

First-copy regions:

```text
0x000001-0x000001   1
0x000068-0x00006A   3
0x000071-0x00009F  47
0x0000B0-0x0000BF  16
0x00013B-0x00013B   1
0x000142-0x000144   3
0x000148-0x000149   2
0x00015A-0x0001B5  92
0x0002FD-0x000307  11
0x0003E2-0x0003E3   2
0x0003E5-0x0003E5   1
0x0003F9-0x0003FB   3
0x0003FF-0x000414  22
0x00041B-0x00041B   1
```

The exact same regions recur at `+0x100000`.

Thus:

```text
205 logical changed bytes in the 0x420 config record
x 2 mirrored copies
= 410 physical differing bytes
```

There are **no canonical-vs-current differences outside the two mirrored configuration records**.

This is critical: the `internal_mcu` area after the mirrored `0x420` record is not part of the current divergence. The fast-init partition is structurally coherent; the problem is persistent Sony configuration state, not arbitrary 2 MiB corruption.

## 5. Known critical bytes — four-way comparison

The two physical pre-DeepSeek sources agree on every useful byte below:

| Offset | Known role | Canonical `34c16` | Old pen `1f19` | Current `45b87` |
|---:|---|---:|---:|---:|
| `+0x142` | `DMS_OUTPUT` | `01` | `01` | `00` |
| `+0x143` | `NMS_OUTPUT` | `01` | `01` | `00` |
| `+0x144` | `NMS_INPUT` | `01` | `01` | `00` |
| `+0x149` | `D_DIAG_MODE` | `00` | `00` | `FF` |
| `+0x3E2` | persistent config byte | `01` | `01` | `FF` |
| `+0x3E3` | `FORCE_UPG` | `FF` | `FF` | `00` |
| `+0x3E5` | `D_USB_CLI_FLAG` | `00` | `00` | `FF` |
| `+0x3E7` | persistent config byte | `00` | `00` | `00` |
| `+0x3E8` | persistent config byte | `10` | `10` | `10` |

The same differences are mirrored in the second record at `+0x100000`.

This corrects one earlier uncertainty: the real pre-DeepSeek physical value at `FORCE_UPG/+0x3E3` is strongly established as `FF`, because both independent physical captures agree there. That fact does **not** by itself authorize writing `FF`; native semantics and the exact restoration set still require the physical read-only service-CLI gate below.

## 6. Official M16.R.0257 package is not a persistent-default image

The updater-extracted object historically called `fast_init_param.bin` has:

```text
size    1,068,108 (0x104C4C)
SHA256  b89d694cf8230d45a6fe0166d219a051971c19c78e9b74da6b11084c4a15b348
```

Offline reconstruction proved it is conceptually:

```text
1 MiB zero padding
+
0x4C4C bytes of official internal_mcu payload targeted at +0x100000
```

Therefore zeros appearing in the package at low offsets such as `+0x142/+0x143/+0x144` are **not** factory/default values for the persistent Sony configuration record.

This explains why an ordinary firmware update does not restore those persistent bytes and closes the historical mistake of treating package padding as physical defaults.

## 7. DeepSeek/Cherry NAND writes — what is proved

The preserved Cherry SQLite snapshot was queried for Frank session:

```text
session ba450eaf-bb63-4878-b41b-eec736737d98
Drive snapshot 1z0SGG90gCZIXgY5DexgzuP6K5H6t7aCo
```

The historical conversation proves these direct `/dev/mtdblock24` operations were instructed/executed during the incident sequence.

### Force-UPG direct byte attempt

```text
printf '\x01' | dd of=/dev/mtdblock24 bs=1 seek=995 conv=notrunc
```

### Dangerous whole-partition rewrite

DeepSeek then instructed:

```text
dd if=/dev/mtdblock24 of=/mnt/sda1/fip.bin bs=4096
printf '\x01' | dd of=/mnt/sda1/fip.bin bs=1 seek=995 conv=notrunc
dd if=/mnt/sda1/fip.bin of=/dev/mtdblock24 bs=131072
sync
```

This attempted to rewrite the entire 2 MiB partition in 128 KiB chunks. The terminal hung; `Ctrl+C` did not recover it; Frank reached a black screen/NET state; a forced power-cycle was required. After reboot the UART/service-debug behavior was present.

Later investigation in that same historical session recognized `bs=131072` as triggering kernel/driver faults and abandoned the raw-DD route.

### Later direct zeroing attempts

DeepSeek subsequently instructed raw writes to:

```text
+0x3E3 / 995 -> 00
+0x142 / 322 -> 00
+0x143 / 323 -> 00
+0x144 / 324 -> 00
+0x3E5 / 997 -> 00
```

These offsets are among the real canonical-vs-current deltas today.

Therefore the following causal statement is justified:

```text
DeepSeek directly mutated fast_init_param,
including critical bytes that differ today,
and attempted a dangerous whole-partition rewrite.
```

## 8. Causality boundary — do not overclaim all 205 bytes

It is **not** proved that each of the 205 logical changed bytes was individually corrupted by the raw DD operation.

Reasons:

1. the explicit historical raw write targets account for only a small subset of those bytes;
2. every current divergence is inside the Sony-managed `0x420` configuration record;
3. physical runtime logs prove Sony itself reads/writes/synchronizes exactly a `0x420` fast-init record through its native NAND path;
4. the second copy mirrors the first exactly;
5. no surviving `fip.bin`, `fip_backup.bin` or `fast_init_param_before.bin` intermediate snapshot was found in Drive to reconstruct every transition byte-by-byte.

Best-supported interpretation:

```text
DeepSeek initiated real persistent divergence and directly changed critical registers;
subsequent normal Sony lifecycle/persistence also updated or synchronized additional fields.
```

Do not label the entire 205-byte logical delta as arbitrary corruption.

## 9. Restoration policy after four-way forensics

The project objective is now stated explicitly:

```text
Sony M16.R.0257-derived runtime/files
+ project updater version M16.R.0258
+ clean persistent direct-root telnet only
+ normal/original Frank persistent state
- no accepted DeepSeek legacy state
```

Consequences:

- **DO NOT** restore the 2 MiB `fast_init_param` wholesale.
- **DO NOT** copy the official updater pseudo-image into mtd24.
- **DO NOT** bulk-copy the entire historical `0x420` record yet.
- **DO NOT** use raw `dd` writes against mtd24.
- Use Sony's native registry path for every intentional persistent repair.

The canonical physical backup is now good enough to define target values where a register is understood, but unknown/evolving Sony state must not be blindly rolled back.

## 10. Immediate physical gate — read-only only

Before any persistent write, confirm the native registry values on the running Frank through the proved access-class-5 service CLI:

```text
Ctrl+C
Password: bp2012somt80

setreg_rw r DMS_OUTPUT
setreg_rw r NMS_OUTPUT
setreg_rw r NMS_INPUT
setreg_rw r D_USB_CLI_FLAG
setreg_rw r FORCE_UPG
```

Expected from the current physical raw dump:

```text
DMS_OUTPUT      = 0
NMS_OUTPUT      = 0
NMS_INPUT       = 0
D_USB_CLI_FLAG  = 255 / 0xFF
FORCE_UPG       = 0
```

Canonical physical pre-DeepSeek bytes are:

```text
DMS_OUTPUT      = 1
NMS_OUTPUT      = 1
NMS_INPUT       = 1
D_USB_CLI_FLAG  = 0
FORCE_UPG       = 0xFF at raw storage level
```

The read-only result is the next discriminant. **No `setreg_rw w` is authorized yet.** After readback, the exact native restoration set and any value-semantics nuance (especially `FORCE_UPG`) must be reviewed, then the operator must explicitly authorize persistent changes.

After authorized restoration, acceptance still requires a true cold boot, original quiet UART behavior, direct-root r3 telnet PASS, and no unintended runtime regression. Only then resume FunctionStatus Gate A v5 and native PARTY/AirPlay work.
