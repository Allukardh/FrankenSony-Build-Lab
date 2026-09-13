# Clean M16.R.0258 r3 baseline tooling

These scripts reproduce and audit the project-controlled clean-root baseline for Frank without committing proprietary Sony binaries.

Current higher-level authority:

```text
docs/CANONICAL_STATE.md
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
```

The M16.R.0258 r3 package generated from this tooling is now the **physically accepted installed base** for M16.R.0259.

## Scope

The r3 firmware delta is intentionally minimal:

```text
official M16.R.0257-derived firmware
+ proven 16-byte persistent launch hook in bdpprog
+ short wrapper command inside Sony's original 19-byte string allocation
+ /bin/franktel wrapper invoking the physically proven telnetd argv
```

No region-free change, Sony-host block, Force-UPG/fast-init edit, IFCON key-debug patch, serial-print suppression or unrelated historical legacy experiment belongs to r3.

## r3 root/telnet — PHYSICAL PASS

```text
bdpprog command slot:
/bin/franktel &

/bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Physical result:

```text
TCP/23 -> direct root #
no username/password
```

## UART state — superseding result

The old pending-UART discussion attached to this baseline is now closed.

Sony-native persistent state physically proved on Frank:

```text
NMS_OUTPUT = 1 -> quiet global UART
NMS_INPUT  = 0 -> retain service-CLI RX
```

A true cold boot is original-like quiet and telnet root remains PASS.

Fresh reverse/RAM probes additionally proved that the Sony CLI remains alive while its common TX path is suppressed. A direct CLI TX-only experiment using Sony `SerPrintStr -> /dev/drv_uart2` produced visible `Command>` and service-command output without restoring the global/menu flood.

That persistent feature is intentionally promoted as **M16.R.0259**, not folded retroactively into r3. Reproducible tooling is in:

```text
patches/quiet-cli/
```

## Rejected r4

The temporary r4 candidate NOPed two `aw2s_*` trace callsites. It was never flashed and remains rejected because it suppresses two symptoms rather than controlling the global UART gate.

Do not reintroduce it.

## Canonical r3 identities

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
r3 firmware/rootfs audit = PASS
r3 telnet/root physical  = PASS
r3 quiet-UART cold boot  = PASS after native NMS_OUTPUT repair
r3 is canonical base for M16.R.0259
```
