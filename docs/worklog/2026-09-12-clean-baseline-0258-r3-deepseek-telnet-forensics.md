# 2026-09-12 — Clean baseline 0258 r3: DeepSeek telnet forensics and clean reproduction

## Trigger

Physical 0258 r2 update completed but telnet still returned connection refused. The operator requested a direct comparison against the historical DeepSeek-produced firmware because its persistent direct-root telnet had been stable and became available early in boot.

The goal was not to imitate old modifications blindly, but to identify exactly what the historical build did correctly and preserve that behavior without its collateral corruption.

## Preserved historical evidence examined

Authoritative historical sources used:

- preserved `rootfs_v2/usr/local/bin/bdpprog` from the legacy working tree;
- exact official M16.R.0257 `bdpprog`;
- preserved 16-byte-only hook reference;
- historical canonical implantation notes describing 0258/0259/0260 behavior;
- exact official rootfs and `/usr/sbin/telnetd`.

Identities:

```text
official bdpprog
MD5    d8be7d03760d3fdf8b85c08fb50ad163
SHA256 4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8

historical 16-byte hook only
MD5    f62c07a4f95ac52c88c10dd9108c473a
SHA256 8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb

legacy rootfs_v2 bdpprog
MD5    9ef93a4d6008baab837c77423dadfb1b
SHA256 b55fccc65f3824b6d2a2302dafe6a25745f32d41f28752e12c2225a2785a5e38
```

## Exact byte-forensics result

`rootfs_v2` differs from official by exactly 29 byte positions:

```text
0x00A9F9B0..0x00A9F9BB  12-byte known hook stub
0x00F5E424..0x00F5E427   4-byte branch into stub
0x01715C38..0x01715C44  13 changed byte positions caused by overlong command
```

The command area at `0x01715C26` proves what the stable 0259/0260 actually executed.

Official:

```text
/usr/sbin/telnetd &\0telnetd invoked ok\0telnetd invoked failed\0...
```

Historical working `rootfs_v2`:

```text
/usr/sbin/telnetd -l /bin/sh &\0oked ok\0telnetd invoked failed\0...
```

Therefore:

1. the physically proven direct-root argv is exactly:

```text
/usr/sbin/telnetd -l /bin/sh &
```

2. DeepSeek's longer replacement ran past Sony's original 19-byte command allocation;
3. the overwritten bytes belonged to the adjacent diagnostic string `telnetd invoked ok`, not executable code;
4. that explains why telnet remained stable despite the dirty overwrite;
5. the overrun is not accepted for the new clean baseline.

## Sony telnetd identity / BusyBox detail

The official rootfs contains `/usr/sbin/telnetd` as a hardlink to the BusyBox 1.17.2 multicall inode family, not a standalone dedicated telnet implementation.

Exact extracted file:

```text
size   584,608
MD5    6c575c810179ec868590ffae3fe52d8a
SHA256 d84cd07f50c84a3538fff1aeb3f64aa355b8cfaf015de230e2756a9968c42e24
```

This closes the r1 failure: aliasing the same multicall executable as `/bin/t` changed `argv[0]` to `t`, causing `t: applet not found`.

It also invalidates r2 as a trusted design. r2 preserved basename `telnetd`, but compressed the known-good argument syntax from `-l /bin/sh` to unvalidated `-l/bin/sh`; physical result remained connection refused.

## r3 design decision

Do not alter the Sony BusyBox telnetd and do not repeat the historical overrun.

Keep launch timing/16-byte hook unchanged, but place only a short wrapper invocation inside Sony's original string allocation:

```text
bdpprog command:
/bin/franktel &
```

`/bin/franktel` is a 44-byte executable shell script:

```sh
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

This gives the telnetd executable the same basename and the exact separate `-l` / `/bin/sh` arguments that were physically proven in 0259/0260.

Safety improvement over the historical build:

```text
Sony command allocation = 19 bytes
r3 command              = 15 bytes
remaining 4 bytes       = NUL
Sony terminator         = unchanged
adjacent log string     = unchanged byte-for-byte
```

No `/bin/t` or `/telnetd` alias exists in r3.

## r3 bdpprog

```text
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b
```

The only permitted mutation regions relative to official are:

- 12-byte known hook stub;
- 4-byte known branch;
- Sony's own 19-byte telnet command allocation.

No byte after the command allocation is changed. The exact `telnetd invoked ok\0` sequence remains present at its official location.

## r3 rootfs

Built again from the exact official 0257 rootfs, not from r1 or r2.

Route:

```text
sqfs2tar -r . official-rootfs
 -> preserve hardlinks in tar
 -> replace only usr/local/bin/bdpprog
 -> add executable bin/franktel
 -> tar2sqfs -c gzip
```

Sony original compressor is SquashFS compression ID 1 = gzip, block size 131072.

Semantic `sqfsdiff` vs official:

```text
> bin/franktel
/res/X2/__system/img has a basic type
/res/X2/__system/xml has a basic type
/usr/local/bin/arm2/image_arm2.bin has an extended type
regular file /usr/local/bin/bdpprog differs
/usr/local/lib/pkgconfig/libwebp.pc has an extended type
```

The four inode-type differences are the same non-semantic control differences already established for the audited squashfs-tools-ng reconstruction route.

Identity:

```text
size   77,791,232
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b
```

## MediaTek 4.bin

```text
rootfs offset 0x002C9950
rootfs old    77,783,040
rootfs new    77,791,232
delta         +8,192
PITIT old     0x04D36B40
PITIT new     0x04D38B40
inner XOR-u32 0x0D9F8D55

size   80,972,848
SHA256 06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53
```

BIT/PITIT/XoRS/SRoX post-reparse PASS.

## Sony outer package

Updater metadata remains `M16.R.0258`. This is a rebuild correction, not a new feature deployment; 0259 remains reserved.

Members:

```text
49c731872ab4ca2d96148b8ce2d18d2cce51505d58510b0e38b4615c23af0002  UPDATE/MSB16-FW.BIN  82,810,144
3e59083637bdeb7b44e974f424c15b610ec409638845f0054f536c6b405397a0  UPDATE/MSB16-FW.ID   160
303c85b29bd99f61a9e4759cc2fe8c8db2ebf8529e4bb56c7411452b68a23706  UPDATE/MSB16-FW_MB.BIN 26,424,128
52c23ad3db47c72469935b20bb180f90295bf47e9009f088387379f01931374c  UPDATE/MSB16-FW_MB.ID  160
```

Final r3 ZIP:

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
size   107,023,773
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

## Independent r3 audit PASS

The final package was independently reopened and verified for:

- ZIP member order;
- MAIN/MB 0258 version metadata;
- Sony raw XOR-u64 checksums and ID sizes;
- exact embedded 4.bin structure;
- MediaTek inner XOR;
- BIT/PITIT rootfs ID 17;
- exact r3 rootfs identity;
- exact r3 bdpprog identity;
- exact 16-byte hook bytes;
- `/bin/franktel` exact 44-byte script content;
- `/usr/sbin/telnetd` exact official SHA256;
- `/usr/sbin/telnetd` remains native Sony/BusyBox path, no alias replacement;
- original `bdpdrv.ko` identity;
- Heartily Demo identity;
- command-string mutation stays inside Sony's 19-byte allocation;
- adjacent `telnetd invoked ok` diagnostic string remains exact.

Classification: **OFFLINE BUILD/AUDIT PASS / PHYSICAL PENDING**.

## Physical next action

Flash r3 through the same normal Sony optical-media/UI path.

Expected serial command:

```text
[IPCD]CMD: /bin/franktel &
```

The internal wrapper then invokes:

```text
/usr/sbin/telnetd -l /bin/sh
```

Acceptance:

1. no BusyBox applet error;
2. TCP/23 accepts connections;
3. telnet opens directly to root `#` without username/password;
4. `/usr/bin/md5sum /usr/local/bin/bdpprog` returns `ef89fe9653bb4f509a9d320c3ac53a00`;
5. only after persistent root passes, resume key-debug sanitization.

r1 and r2 are both REJECTED for further flashing.
