# Clean baseline pivot — 2026-09-12

## Why this checkpoint exists

The full archived `Reversa Frank 06.md` was reread end-to-end after the conversation rollover. The final decision in that chat occurred **after** the last `CANONICAL_STATE.md` checkpoint and after the Gate A v5 source/build commits, so the repository needed an explicit continuity correction.

Raw source:

```text
Frank AI Bridge/01_ARCHIVE/CONVERSATIONS/ChatGPT/Reversa Frank 06.md
Drive ID 1fwjJ3Oya2gFsPw-Sq-fmfz279NI07LuS
```

GitHub remains authoritative after this reviewed promotion.

## Gate A history immediately before the pivot

Standalone XIF v1-v4 is already closed as documented elsewhere. v4 physically reached the predicted genuine `bdpprog` host boundary and deliberately stopped at `sRM_GetGlobalUniqueMsgGrpName` with `RC=90`.

A replacement Gate A direction was then designed around the direct `bdpprog` byte symbol:

```text
_u1_Func_Status
TV    = 4
AUDIO = 9
```

A dynamic read-only v5 implementation was committed which parses `_u1_Func_Status` from the actual running ELF rather than hardcoding the M16.R.0257 address. Its source intentionally has no XIF, ptrace, process write, PARTY lifecycle or PCM capability.

**Important:** v5 was not physically executed before the later clean-baseline decision. It is preserved as a valid diagnostic design, not the current runtime action.

## Installed M16.R.0260 identity check — discriminating result

Real Frank, one `bdpprog` process:

```text
PID = 756
/usr/local/bin/bdpprog
/mnt/rootfs_normal/usr/local/bin/bdpprog
/proc/756/exe
```

All three produced the same MD5:

```text
9ef93a4d6008baab837c77423dadfb1b
```

That does **not** match either exact audited binary already held by the project:

```text
Official M16.R.0257 bdpprog
MD5 d8be7d03760d3fdf8b85c08fb50ad163
SHA256 4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8

Historical preserved 16-byte telnet patch
MD5 f62c07a4f95ac52c88c10dd9108c473a
SHA256 8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
```

Therefore the installed 0260 `bdpprog` is an unaudited third variant. No absolute `_u1_Func_Status` address from 0257 is to be used against it merely by assumption.

## Operator decision — clean baseline now

The operator explicitly chose to stop relying on the legacy DeepSeek 0260 as the active engineering baseline and move now to a clean firmware derived from official M16.R.0257.

Target baseline policy:

```text
official M16.R.0257
+ persistent root telnet only
+ direct root shell, no username/password prompt
+ only changes independently reviewed by the current project
```

Excluded from this baseline unless later reimplemented and justified:

```text
legacy key-debug experiments
legacy Sony-host blocking
legacy region-free changes
legacy fast_init_param / Force UPG changes
other accumulated 0258/0259/0260 experiments
```

This intentionally pulls the clean-firmware workstream forward instead of postponing it until after AirPlay.

## Minimal telnet design candidate

Historical review confirmed the preserved telnet hook changes only 16 bytes of `bdpprog` code: a branch at `main` plus a 12-byte trampoline/cave that executes the displaced prologue, invokes the telnet starter and returns.

A cleaner direct-root command design was identified without growing the original command string:

```text
original 19-byte command:
/usr/sbin/telnetd &

candidate exact-length replacement:
/bin/t -l /bin/sh &

rootfs addition:
/bin/t -> /usr/sbin/telnetd
```

Classification: **[DESIGN / NOT YET REBUILT]**. It must be reproduced from the official 0257 input, binary-diffed and fully manifested before becoming an accepted firmware patch.

## Update/recovery boundary

The known physically successful update method is retained:

```text
build update package
-> burn to CD
-> start firmware update from the normal Frank UI
```

Do **not** use telnet to write NAND/MTD/UBI as a shortcut.

The UI has historically continued to display M16.R.0257 even while DeepSeek-generated packages were internally bumped. The archive contains `bump_version.py`, repack scripts and 0259/0260 BIN/ID artifacts. The internal update-version mechanism must therefore be audited byte-for-byte before choosing the new package version.

No `0261` decision is accepted yet.

## Active offline gate

Before any new flash:

```text
1. identify and hash the exact official 0257 update inputs;
2. reproduce/validate extraction;
3. recover and audit the Sony + MediaTek repack chain;
4. audit 0257 -> 0259 -> 0260 version changes and ID/checksum semantics;
5. implement only the minimal telnet/root delta from official 0257;
6. repack deterministically;
7. produce a full diff/manifest where every changed byte/file is explained;
8. select the minimum updater-visible version proven necessary;
9. build and independently audit the final CD package;
10. only then perform the operator-driven UI flash.
```

After the clean firmware boots, verify first:

```text
telnet <Frank IP>
-> direct root shell (#)
-> no username/password

bdpprog/rootfs/modules
-> match the project-built baseline identities
```

Only then resume Gate A v5 (`TV=4`, manual AUDIO, `AUDIO=9`). Gate B and PCM remain blocked.

## Shell/runbook lesson preserved

The Frank service shell is unusually sparse. During the identity work:

```text
cksum / od / tr were absent
`busybox` command itself was absent
/usr/bin/md5sum was available
```

Do not assume BusyBox applets by name. Inventory tools first when a runbook depends on them.

Also, do not put `exit` in command blocks intended to be pasted directly into the interactive telnet shell: an `exit` terminates the shell serving that telnet session and looks like a dropped connection.
