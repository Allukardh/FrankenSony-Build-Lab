# Clean baseline build — offline PASS, physical acceptance pending

Date: 2026-09-12

## Status

The clean M16.R.0257-derived engineering baseline has now been built from the archived exact M16.R.0257 update and independently audited offline.

This is **not yet a physical PASS**. The remaining gate is the normal Sony UI/CD update on Frank followed by direct-root telnet, binary-identity and key-debug cold-boot acceptance tests.

## Product baseline scope

Accepted firmware scope is deliberately minimal:

```text
Sony M16.R.0257-derived firmware
+ persistent direct-root telnet
+ no username/password prompt
+ no inherited 0258/0259/0260 experiments
```

The rootfs functional delta is exactly:

```text
1. usr/local/bin/bdpprog
   - rebuilt from the exact official M16.R.0257 bdpprog
   - historical 16-byte proven telnet hook only
   - original 19-byte command `/usr/sbin/telnetd &`
     replaced with equal-length `/bin/t -l /bin/sh &`

2. bin/t -> /usr/sbin/telnetd
```

No other rootfs file is intentionally modified.

## Exact `bdpprog` identities

Official M16.R.0257:

```text
SHA256 4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
MD5    d8be7d03760d3fdf8b85c08fb50ad163
```

Clean-root candidate:

```text
SHA256 6560bda52a63ddd361ec8700033d41914855915d699d8c6302cd78569b08e557
MD5    3a91fb71d0401629035b0188e316e109
```

Patch details:

```text
stub file offset  0x00A9F9B0   12 bytes
main file offset  0x00F5E424    4 bytes
command file off  0x01715C26   19-byte equal-length replacement
```

There are 30 bytes whose values differ from the official ELF: 16 code-hook bytes plus 14 differing byte values inside the equal-length 19-byte command replacement. The following NUL is preserved.

## SquashFS decision

The selected production rebuild route prioritizes filesystem semantics over compressed byte-size similarity.

Original rootfs:

```text
size   77,783,040
SHA256 b357ee9df8ff369248f3fb050d51b6cb38c7f1fc2d7e86da91f2ec2fa1b674a1
```

Clean-root rootfs:

```text
size   77,983,744
SHA256 e7d1a79777fb02ce3161b526bf52afe2acc8160268f9478680de05042c09cc6b
```

Delta: +200,704 bytes compressed.

The control rebuild preserves names, contents, ownership, permissions, symlinks and hardlink semantics. `sqfsdiff` on the clean image reports only `/bin/t`, the `bdpprog` content change and four known basic/extended inode representation differences that are also present in the no-content-change control rebuild.

`Heartily Demo.mp3` is preserved:

```text
SHA256 595235b694dd941105f2415e991c2b9c26913bc5952394603f12e2ebd0f93b53
```

The old MinGW-build deletion of this file is not inherited.

## MediaTek `4.bin`

Original exact 4.bin:

```text
SHA256 31fc6d35a9323ac6bc81e86ee027a3082bff327ed0676db29ed6265bc9edccf4
size   80,964,656
```

Clean-root 4.bin:

```text
SHA256 fce7e6c05bf3d822087980343503ee4a36b4260880e3581ca376953b2af52260
size   81,165,360
```

Validated invariants:

```text
rootfs partition id     17
rootfs offset           0x002C9950
old rootfs size         77,783,040
new rootfs size         77,983,744
delta                   +200,704
PITIT old offset        0x04D36B40
PITIT new offset        0x04D67B40
inner XOR-u32           0x563F7937
XoRS/SRoX markers       PASS
BIT/PITIT reparse       PASS
```

## Sony outer package and updater version

Static updater reverse established that runtime M16.R.0257 compares the incoming ID version against the compiled current version. Therefore the minimum clean updater-visible metadata version is M16.R.0258; 0261 is unnecessary.

Both BIN and ID version fields are set consistently to M16.R.0258 for main and motherboard packages. The runtime product/UI version remains derived from Sony's M16.R.0257 application strings.

Final files:

```text
f8e4599c813a3b61b695889842d2d35edfbab6a04cbaf265f92721df916e703b  UPDATE/MSB16-FW.BIN       83,002,656
d2da8f5dd50a851a32f20703ef8e4dc998cf3300edb98d2be4741b869455ce92  UPDATE/MSB16-FW.ID               160
303c85b29bd99f61a9e4759cc2fe8c8db2ebf8529e4bb56c7411452b68a23706  UPDATE/MSB16-FW_MB.BIN    26,424,128
52c23ad3db47c72469935b20bb180f90295bf47e9009f088387379f01931374c  UPDATE/MSB16-FW_MB.ID            160
```

Checksums stored in IDs and independently recomputed from raw BINs:

```text
main XOR-u64  0x539C7CD757C190E0
MB XOR-u64    0xFBE68D5997AE97B5
```

Final ZIP:

```text
name   UPDATA_M16R0258_CLEAN_ROOT.zip
size   107,218,140
SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5    a5d6fd030413fc08fea17e48f31b611c
```

ZIP entry order, DEFLATE method and original Sony DOS timestamps were preserved.

## Independent audit

A second validator, separate from the builder, reopened the final ZIP and independently checked:

```text
ZIP members/order                  PASS
main BIN/ID version                PASS
main raw XOR-u64 vs ID             PASS
main size vs ID                    PASS
MB BIN/ID version                  PASS
MB raw XOR-u64 vs ID               PASS
MB size vs ID                      PASS
embedded 4.bin exact identity      PASS
inner XoRS/SRoX                    PASS
inner XOR-u32                      PASS
BIT/PITIT parse                    PASS
embedded rootfs exact identity     PASS
final bdpprog exact identity       PASS
final bdpdrv.ko official identity  PASS
Heartily Demo preserved            PASS
/bin/t symlink                     PASS
```

Exact official `bdpdrv.ko` retained:

```text
SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

No key-debug kernel neutralization patch is present.

## Key-debug forensic correction

The historical DeepSeek sequence that introduced the serial avalanche coincided with direct manipulation of `fast_init_param` / Force UPG. However later evidence proved that `fast_init_param+0x3E3` itself is not a persistent simple key-debug toggle: Force UPG was cleared while the serial key-event avalanche remained.

Fresh reverse of exact official M16.R.0257 closes the runtime mechanism:

```text
d_ifcon_set_key_dbg @ 0x007916D0
rm_set subcommand   0x100
argument size       1 byte
0 = OFF
1 = ON
```

The Sony CLI contains the complementary commands:

```text
keycheck_on   -> KeySircs Check
keycheck_fn   -> KeySircs Check Finish
```

Both map to handler `0x00646AC0`; the `keycheck_fn` branch explicitly calls `d_ifcon_set_key_dbg(0)`.

The command table containing these entries is attached through `diagmode_cli_attach_cmd_tbl()` / `c_cli_attach_cmd_tbl()` in the normal command environment. Official `cliprog` opens `/dev/drvcli` and sends newline-terminated commands through ioctl request `0xC0045102`.

Therefore the clean package does **not** patch `bdpdrv.ko` and does **not** import DeepSeek's writer-neutralization workaround.

### Physical key-debug acceptance procedure

After the Sony UI/CD update:

1. Observe serial during first normal boot.
2. If the old key-event avalanche is already absent, do not alter anything.
3. If it remains, use the clean persistent root shell and exercise the native Sony OFF command:

```sh
printf 'keycheck_fn\nquit\n' | /usr/local/bin/cliprog
```

This command path is **[FIRMWARE✓ / PHYSICAL PENDING]** until executed on Frank.

4. Confirm the avalanche stops immediately.
5. Perform a real cold AC power cycle and observe serial again.
6. PASS only if normal boot remains free of the key-debug avalanche.

If key-debug returns after a cold boot, stop and investigate the remaining persistent trigger before Gate A v5. Do not patch away printk/output and do not blindly reset NAND.

## Physical acceptance gate

The clean-baseline gate passes only when all are true:

```text
normal Sony UI/CD update             PASS
telnet appears early in boot          PASS
telnet opens directly to root #       PASS
no username/password                  PASS
running bdpprog expected identity     PASS
bdpdrv.ko official identity           PASS
normal Frank operation                PASS
key-debug avalanche absent cold boot  PASS
```

Only after this gate passes may Gate A v5 resume with FunctionStatus TV=4 / AUDIO=9.
