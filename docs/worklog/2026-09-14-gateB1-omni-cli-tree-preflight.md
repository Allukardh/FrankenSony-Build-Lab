# 2026-09-14 — Gate B1 OMNI CLI-tree preflight

**Status:** PHYSICAL PARTIAL PASS / TREE PATH CORRECTED  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI firmware  
**Gate:** B1 — native PARTY lifecycle, zero PCM

## 1. Physical capture

Operator capture:

```text
file    saida(20260914-214436)
size    1877 bytes
MD5     c5dc6a4bf84b906a2567ab28cfd790da
SHA256  ce77fc9b002b2fe5c4339d49f686aac0133bfd78faf0f0adaa0f9f5519eef551
```

Relevant output:

```text
Command>whoami
boot

Command>omni
Access right change successful!

Command>whoami
FRANK_OMNI

Command>ls
[Help]
exec:                   execute linux command
basic(b):               Basic
app:                    Application
mw:                     Middleware
mmw:                    Multimedia Middleware
drv:                    Driver
mtktool(0):             MTK tool
gracenote(gn):          gn commands
bivl(bivl):             bivl commands
testcli(testcli):       testcli commands
psesony(psesony):       psesony commands
streamap(streamap):     streamap commands
sonybws(sonybws):       Browser application commands

Command>cd playback
Invalid directory

Command>cd party
Invalid directory
```

## 2. Classification

```text
normal login right5 / boot       PHYSICAL PASS
omni elevation                   PHYSICAL PASS
right0 identity FRANK_OMNI       PHYSICAL PASS
root CLI listing                 PHYSICAL PASS
playback at CLI root             DISPROVED
PARTY handler reached            NO
PARTY lifecycle changed          NO
PCM sent                         NO
side effect                      NONE OBSERVED
```

The result is not an OMNI failure and not a PARTY failure. `playback` is simply not a root-level CLI directory.

## 3. Static resolution of the real path

`playback_cli_attach_cmd_tbl @ 0x0058EC84` loads the playback command table at `0x01859E40` and invokes:

```text
c_cli_attach_cmd_tbl(playback_table, 2, 2, 0)
```

Reverse of `cli_parser_attach_cmd_tbl @ 0x00F7EE00` maps the first attachment-group argument as:

```text
0 = root
1 = basic
2 = app
3 = mw
4 = mmw
5 = drv
```

This is independently cross-validated against the root records used by the physical `ls` output:

```text
basic -> Basic
app   -> Application
mw    -> Middleware
mmw   -> Multimedia Middleware
drv   -> Driver
```

Therefore the exact PARTY navigation path is:

```text
root
 -> app
 -> playback
 -> party
```

The corrected read-only preflight is:

```text
cd app
ls
cd playback
ls
cd party
ls
```

If a fresh session is needed first:

```text
Ctrl+C
Password: bp2012somt80
omni
whoami
cd app
ls
cd playback
ls
cd party
ls
```

No PARTY handler or PCM is executed by this navigation/listing sequence.

## 4. Gate B1 status

Gate B1 remains **ACTIVE / PHYSICAL PENDING**. The access-right blocker is closed by M16.R.0260; the only remaining pre-lifecycle discriminant is physical visibility of the corrected `app/playback/party` tree.

After that preflight passes, Gate B1 may execute only the audited zero-PCM lifecycle sequence.
