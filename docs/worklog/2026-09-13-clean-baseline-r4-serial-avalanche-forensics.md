# 2026-09-13 — Clean baseline r4: serial-avalanche forensics

## Executive result

The clean M16.R.0258 r3 updater passed physical deployment on Frank and direct-root telnet is fully functional. The remaining repeated serial output was then investigated independently from telnet.

The historical “key-debug avalanche” label was disproved by direct runtime evidence: the exact `bdpdrv.ko` global `b_s_key_debug` was read as `0`/OFF while the avalanche remained present.

The real emitter was statically traced to two unconditional `c_dbg_stmt()` calls inside `pb_normal_view_key_ui()` in `bdpprog`. Clean baseline r4 is therefore r3 plus exactly two ARM NOPs, eight changed bytes total, suppressing only those two stray prints.

## r3 physical result

Physical flash through the normal Sony optical/UI updater: PASS.

Runtime acceptance:

```text
telnet TCP/23: accepts
direct shell: #
login/password: none
```

r3 `bdpprog`:

```text
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b
```

This permanently closes r1/r2 telnet experiments. r3 telnet design is the accepted clean root design.

## Why the cliprog test did not test keycheck_fn

An attempted:

```sh
printf 'keycheck_fn\nquit\n' | /usr/local/bin/cliprog
```

returned:

```text
open cli device OK!
Cannot do ioctl to device!
```

Subsequent reverse showed the transport mismatch: `cliprog` talks to the kernel `/dev/drvcli` CLI, while `keycheck_fn` belongs to the `bdpprog` userspace/service CLI. Therefore that failure is not evidence that `keycheck_fn` ran or failed.

Do not repeat this route.

## `/dev/kmem` access correction

Direct `dd`/seek reads against `/dev/kmem` returned `EINVAL`, including page-aligned attempts. Frank's `kmem.ko` is not consumed as a normal seekable byte device by the approved project probes.

The already validated access ABI is:

```text
open /dev/kmem O_RDWR
 -> ioctl 0x40046B00 with 24-byte fake handle
 -> mmap MAP_SHARED
 -> clear selection ioctl
```

A dedicated static ARMv6/soft-float read-only probe reused that exact ABI.

## Runtime falsification of IFCON key-debug hypothesis

Runtime section base:

```text
bdpdrv .bss = 0xbf6dd2c0
```

Exact module symbol relation:

```text
b_s_key_debug = .bss + 0x10399A
runtime KVA   = 0xbf7e0c5a
size          = 1 byte
```

Physical probe output:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

Classification: **RUNTIME✓**.

Conclusion: `b_s_key_debug` is not responsible for the observed repeated serial lines. The previous historical description “key debug still active” is superseded for this phenomenon. Do not modify `b_s_key_debug`, `keycheck_fn`, Force-UPG, or guessed `fast_init_param` bytes to address this serial output.

## Real serial emitter

Historical physical logs repeatedly show:

```text
aw2s_input_key= <large decimal>
aw2s_input_kongge= <large decimal>
```

Exact strings in the M16.R.0257-derived `bdpprog`:

```text
file 0x010B47FA  aw2s_input_key= %d
file 0x010B480D  aw2s_input_kongge= %d
```

They are used in:

```text
pb_normal_view_key_ui @ VA 0x005BBAF4
```

Exact print calls:

```text
VA 0x005BBB3C  LDR r0, ="aw2s_input_key= %d"
VA 0x005BBB40  BL  c_dbg_stmt

VA 0x005BBB78  LDR r0, ="aw2s_input_kongge= %d"
VA 0x005BBB7C  BL  c_dbg_stmt
```

The `%d` argument is a pointer/wide-buffer address, explaining the large decimal values. The `c_dbg_stmt()` return values are not consumed.

Six direct callers of `pb_normal_view_key_ui()` were identified, explaining why normal playback/UI activity can trigger the prints repeatedly.

A global `c_dbg_stmt`/print disable was rejected because it would suppress unrelated Sony diagnostics.

## r4 patch

Only the two proven stray print calls are NOPed using ARM `MOV r0,r0` / `E1A00000`:

```text
file 0x005B3B40: 44 F8 26 EB -> 00 00 A0 E1
file 0x005B3B7C: 35 F8 26 EB -> 00 00 A0 E1
```

R3 -> R4 `bdpprog` exact changed byte count: **8**.

R4 `bdpprog`:

```text
size   25,946,932
MD5    d07c81cf3235b85006aa2aa2caafa395
SHA256 f3d19cee5a36c4a43e594d152baccdda007c0d0345d7344ceb021c41a88a4bfc
```

The r3 telnet hook, `/bin/franktel`, official Sony `/usr/sbin/telnetd`, `bdpdrv.ko`, and all other semantic rootfs content remain unchanged.

SquashFS semantic R3 -> R4 diff:

```text
regular file /usr/local/bin/bdpprog differs
```

## r4 package identities

Rootfs:

```text
size   77,791,232
SHA256 afe1d1f65ba841ce4bd33bfa1839e0f0b63c6be0dfff3750d0bdd70646a0a892
```

MediaTek `4.bin`:

```text
size   80,972,848
SHA256 80f3b169fef3112c2fa985a540e35df16505f3af56f7e19a64384d8cd7ff847d
inner XOR-u32 0x707130fa
BIT/PITIT/XoRS/SRoX PASS
```

Sony MAIN:

```text
UPDATE/MSB16-FW.BIN
size   82,810,144
SHA256 b7f185c7e3104eb6ca5ee730581de58e587354502c5a07a3446d49b5166c16da

UPDATE/MSB16-FW.ID
size   160
SHA256 e4f1f9a20f93f729f7b2c130af039f281ca85d5435025e957cec70ea7eea066b

MAIN XOR-u64 0xf9860cca41cd0425
```

Sony MB remains byte-identical to r3:

```text
UPDATE/MSB16-FW_MB.BIN
SHA256 303c85b29bd99f61a9e4759cc2fe8c8db2ebf8529e4bb56c7411452b68a23706

UPDATE/MSB16-FW_MB.ID
SHA256 52c23ad3db47c72469935b20bb180f90295bf47e9009f088387379f01931374c

MB XOR-u64 0xfbe68d5997ae97b5
```

Final package:

```text
UPDATA_M16R0258_CLEAN_ROOT_R4.zip
size   107,024,030
SHA256 bb7a458099c44d9da7377fe4929f36db5c6e00266c833a975894c35c42dc6280
MD5    086705fef3dfa7b8c0122aacca889d89
```

Updater metadata remains **M16.R.0258**. r4 is a clean-baseline correction, not a new feature version. Reserve 0259 for meaningful feature deployment.

## Independent audit

Reverse audit reopened the final ZIP and revalidated:

- Sony MAIN/MB version/checksum/size;
- exact embedded MediaTek `4.bin`;
- inner XOR + BIT/PITIT;
- exact r4 rootfs and `bdpprog`;
- exact physically proven r3 telnet hook;
- exact `/bin/franktel` wrapper;
- byte-identical official `/usr/sbin/telnetd`;
- byte-identical official `bdpdrv.ko`;
- exact two NOPs;
- R3 -> R4 semantic rootfs delta only `usr/local/bin/bdpprog`;
- R3 -> R4 executable delta exactly eight bytes.

Result:

```text
INDEPENDENT_R4_AUDIT=PASS
```

## Next physical gate

Flash r4 only through the normal Sony optical/UI updater.

Acceptance:

1. update accepted normally;
2. direct-root telnet still opens `#` without login;
3. `/usr/bin/md5sum /usr/local/bin/bdpprog` returns `d07c81cf3235b85006aa2aa2caafa395`;
4. under the same playback/UI activity, serial no longer emits repeated `aw2s_input_key=` / `aw2s_input_kongge=` lines;
5. normal UI/key behavior remains unchanged.

If PASS, the clean baseline is complete and the project resumes AirPlay Gate A v5 / native PARTY-AudioIn path. No further IFCON key-debug/NAND investigation is required for this serial avalanche.
