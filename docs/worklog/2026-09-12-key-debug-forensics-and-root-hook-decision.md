# Key-debug forensics and clean-root hook decision

Date: 2026-09-12

## Scope

This note closes two prerequisites of the clean-baseline gate:

1. reconstruct the historical event that first caused the persistent serial key-debug avalanche;
2. decide whether persistent root can be implemented without modifying `bdpprog` using a boot script that is provably executed on every relevant Frank boot.

Raw historical authority remains the preserved Cherry SQLite; this file records only conclusions independently reconciled against the exact M16.R.0257 artifacts.

## 1. Historical event that started the key-debug avalanche

The exact Frank Cherry session is:

```text
ba450eaf-bb63-4878-b41b-eec736737d98
```

Historical Cherry instructions first attempted to set Force UPG in `fast_init_param` (`/dev/mtdblock24`) at byte offset `0x3E3` / decimal `995`:

```sh
dd if=/dev/mtdblock24 of=/mnt/sda1/fast_init_param_before.bin bs=4096 2>/dev/null
printf '\x01' | dd of=/dev/mtdblock24 bs=1 seek=995 conv=notrunc 2>/dev/null
```

When the one-byte write did not behave reliably, the historical flow copied the partition to USB, edited byte 995, then attempted to write it back using an unsafe large block size:

```sh
dd if=/dev/mtdblock24 of=/mnt/sda1/fip.bin bs=4096 2>/dev/null
printf '\x01' | dd of=/mnt/sda1/fip.bin bs=1 seek=995 conv=notrunc 2>/dev/null
dd if=/mnt/sda1/fip.bin of=/dev/mtdblock24 bs=131072 2>/dev/null
sync
```

That operation hung. Immediately after the subsequent forced restart the operator observed the serial console flooding with real-time key/debug output while interacting with Frank. This is the first historically correlated onset of the avalanche.

### Safety conclusion

Never use:

```text
dd bs=131072 ... /dev/mtdblock24
```

A later historical attempt with the same block size also produced a kernel fault. Any future `fast_init_param` work must be byte-level and evidence-driven, with a verified backup and rollback path.

## 2. Force UPG byte 995 is not the persistent key-debug state

The historical session later explicitly wrote zero to offset 995 and rebooted. The operator reported that the key-debug avalanche **did not stop**.

Therefore:

```text
Force UPG +0x3E3 event  -> strongly correlated with first onset
Force UPG +0x3E3 value  -> NOT sufficient to explain persistent key-debug
```

The old conclusion that `fast_init_param[995] != 0` itself continuously controls key-debug is **SUPERSEDED**.

Current boot evidence also shows normal boot / `Not Force UPG mode!` while the legacy system still exhibits the runtime key-debug behavior.

Do not blindly reset `fast_init_param` to fix key-debug.

## 3. Exact official M16.R.0257 key-debug control path

Independent static reverse of the exact official/project M16.R.0257 `bdpprog` proves a real Sony userspace control surface:

```text
d_ifcon_set_key_dbg @ 0x007916D0
```

It sends a one-byte value through Sony `rm_set`, using command/subcommand `0x100`.

Four direct callers exist in the exact binary:

```text
0x00646AEC
0x00646B1C
0x0064C854
0x0064C888
```

The first pair belongs to the Sony boot/service command path identified by strings and command table entries:

```text
keycheck_on
<Booting> KeySircs Check

keycheck_fn
<Booting> KeySircs Check Finish
```

The handler sends both values:

```text
0 -> d_ifcon_set_key_dbg(0)
1 -> d_ifcon_set_key_dbg(1)
```

The second pair belongs to the Sony diagnostic `Key SIRCS` test, including a normal quit/disable path.

### Driver side

In the exact M16.R.0257 `bdpdrv.ko`:

```text
_ifcon_set_key_dbg @ 0x002FD5C8
```

stores the one-byte request into the driver's runtime state. The target storage is `.bss`-backed and therefore starts zero in a normal module load.

The RM dispatcher for command `0x100` writes that same runtime byte.

### Correct architecture model

Key-debug is therefore an intentional Sony runtime feature:

```text
bdpdrv loads
 -> runtime key-debug flag starts 0
 -> Sony userspace/service/diagnostic path can send 1
 -> serial key/debug avalanche becomes active
 -> Sony OFF/finish path can send 0
```

This supersedes historical claims that the official driver is intrinsically default-on or that the userspace wrapper has no real callers.

Do **not** patch `bdpdrv.ko` merely to suppress the output.

## 4. Clean-baseline acceptance consequence

The clean baseline keeps the exact official M16.R.0257 `bdpdrv.ko` unchanged and imports no historical key-debug/diagnostic patches or scripts.

After the clean UI/CD update:

```text
cold boot
 -> normal boot behavior
 -> key-debug avalanche absent
 -> persistent direct-root telnet works
```

is required for PASS.

If the avalanche remains, stop the AirPlay gate. That result proves that an enabling condition survives outside the replaced rootfs/package scope or that an official startup/service path is being driven by persistent state. Use the native Sony OFF/finish path as a diagnostic/control lead and identify the enabling state before modifying NAND.

## 5. Persistent root: script-first preference evaluated

The exact M16.R.0257 `4.bin` identifies separate partitions:

```text
ID 16 = initrd_1
ID 17 = rootfs_normal_1
```

The official `rootfs_normal_1` contains SysV `init`, but it does **not** contain `/etc/inittab`; `/etc` and the actual early boot orchestration come from another layer. `initrd_1` is a separate proprietary/encoded image and the current clean-baseline work has no independently proven method to edit it safely.

Inventory of shell scripts inside `rootfs_normal_1` does not reveal an unconditional, evidence-backed boot hook. Historical writable UBIFS locations were likewise not proven as a guaranteed autorun surface.

Therefore a rootfs-only startup script cannot currently be proven to execute on every relevant Frank boot without opening a new, unnecessary initrd reverse-engineering project.

## 6. Root implementation decision

The operator previously approved fallback to the historically proven `bdpprog` hook if the script path could not be proven reliable. That condition is now met.

The clean baseline will therefore use the minimal hook rebuilt **from the exact official M16.R.0257 `bdpprog`**:

```text
12-byte trampoline/cave @ file 0x00A9F9B0 / VA 0x00AA79B0
4-byte branch          @ file 0x00F5E424 / VA 0x00F66424
```

The code bytes are exactly the already-audited historical 16-byte hook. The old overlong telnet-string corruption is not reused.

Instead, the unique 19-byte Sony command string:

```text
/usr/sbin/telnetd &
```

is replaced in-place by the same-length string:

```text
/bin/t -l /bin/sh &
```

and the rootfs adds:

```text
/bin/t -> /usr/sbin/telnetd
```

The following NUL remains untouched and ELF size/layout do not change.

Local clean build audit already verifies:

```text
official bdpprog SHA256
4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8

clean-root candidate SHA256
6560bda52a63ddd361ec8700033d41914855915d699d8c6302cd78569b08e557

candidate MD5
3a91fb71d0401629035b0188e316e109
```

Total official -> candidate byte differences: 30 bytes:

```text
16 code-hook bytes
14 differing bytes inside the equal-length 19-byte command replacement
```

No other `bdpprog` bytes change.

## 7. Next build gate

Before producing any CD package:

1. rebuild SquashFS from exact M16.R.0257;
2. preserve `Heartily Demo.mp3`, permissions, owners, links and all unrelated content;
3. add only the audited `bdpprog` candidate and `/bin/t` symlink;
4. semantic-diff old/new rootfs;
5. repack MediaTek `4.bin` and repair its inner checksum;
6. repack Sony main BIN/ID;
7. update both BIN and ID version fields, main and motherboard, to the minimum updater-visible version independently proven sufficient;
8. produce hashes and a final package manifest;
9. perform no device write until that final audit passes.
