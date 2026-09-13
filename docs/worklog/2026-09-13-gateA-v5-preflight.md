# 2026-09-13 — AirPlay Gate A v5 preflight

## Scope

Gate A v5 is the narrow read-only physical observation that validates the native `bdpprog` FunctionStatus source guard before PARTY lifecycle work.

Required physical sequence:

```text
TV selected manually    -> FunctionStatus 4
AUDIO selected manually -> FunctionStatus 9
```

No PARTY lifecycle, PCM injection, source switching or XIF emulation belongs in this gate.

## Canonical baseline

Physical firmware remains the accepted **M16.R.0259 reset-proof baseline**.

Accepted running `bdpprog` identity from the canonical 0259 build:

```text
size    25,946,932
SHA256  0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5     362dd6cac3be66fbc9d06616576a7846
```

The older Gate A v5 README still referred to a historical “installed 0260” state from 2026-09-12. That stale wording was corrected before this build. The v5 implementation itself never depended on the old build identity because it resolves `_u1_Func_Status` dynamically from the exact executable backing the running `bdpprog` process.

README alignment commit:

```text
b5cd6a257b170c42d5e4b1d032e67bd354adae8d
```

## Probe design

Source:

```text
diagnostics/function-status-probe/frank_func_status_mem.c
```

The standalone probe:

```text
find exactly one bdpprog process
open /proc/<pid>/exe O_RDONLY
validate ELF32 little-endian ARM ET_EXEC
parse SHT_SYMTAB + linked string table
resolve exactly one _u1_Func_Status symbol
validate its address against a readable /proc/<pid>/maps entry
open /proc/<pid>/mem O_RDONLY
pread exactly one byte
report TV=4 / AUDIO=9 / OTHER
```

Safety boundary:

```text
process writes       NONE
ptrace               NONE
signals              NONE
hardcoded status VA  NONE
libX2/XIF            NONE
PARTY lifecycle      NONE
PCM/audio APIs       NONE
```

If `/proc/<pid>/mem` is denied by the old kernel, preserve the output and stop. Do not add ptrace automatically.

## CI audit correction

The first historical v5 CI run (`34707414080`) compiled the ARMv6 ELF successfully but the audit incorrectly rejected the source because the grep expression for `PTRACE_` matched the intended literal marker:

```text
PTRACE_USAGE=NONE
```

That was an audit false positive, not process-attach capability.

The workflow was corrected to reject actual `ptrace()` usage, `<sys/ptrace.h>`, write-open flags and real `PTRACE_*` request constants while allowing the declarative audit marker.

Workflow-fix commit:

```text
8beb9cfa4fc7700afc87991963fac0606e387c77
```

## Accepted build

GitHub Actions:

```text
run       34790857476
artifact  10328531511
name      frank-func-status-v5-armv6
status    SUCCESS
```

Artifact ZIP:

```text
size    261,543
SHA256  825f9d7c0b44e031eb7ed2ced12303f00448f514ba5d0bcde6a1c4ef96c84f49
```

Probe ELF:

```text
name    frank_func_status_mem
size    863,380
SHA256  1681d9cdf4ec3d4a2cb02f3e7e7e8c40d23245869a3e4f0ab2cbe4513d0d8de9
```

Independent post-download audit:

```text
ELF32 LSB ARM / EABI5                PASS
ARMv6 / arm1136jf-s                  PASS
soft-float ABI                       PASS
/lib/ld-linux.so.3                   PASS
DT_NEEDED libc.so.6 only             PASS
GLIBC symbol versions 2.4 / 2.7      PASS
required Gate A v5 markers           PASS
XIF/libX2 strings absent             PASS
PARTY/Playback/PCM strings absent    PASS
hardcoded historical status VA absent PASS
```

## Drive handoff

Uploaded to:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank-func-status-v5-armv6.zip
```

Drive ID:

```text
1CD0V9FfHksId4ibotw_DsEvMf0owErqu
```

The uploaded Drive file was downloaded again through the authenticated connector and independently hashed:

```text
size    261,543
SHA256  825f9d7c0b44e031eb7ed2ced12303f00448f514ba5d0bcde6a1c4ef96c84f49
DRIVE_BYTES_IDENTICAL=YES
```

## Physical acceptance pending

### TV — run first

Expected decisive lines:

```text
FUNC_STATUS_SYMBOL=_u1_Func_Status
FUNC_STATUS_DEC=4
FUNC_STATUS_NAME=TV
GATE_A_V5_READ_PASS
RC=0
```

Only after a clean TV result should the operator manually select AUDIO.

### AUDIO — run second

Expected decisive lines:

```text
FUNC_STATUS_SYMBOL=_u1_Func_Status
FUNC_STATUS_DEC=9
FUNC_STATUS_NAME=AUDIO
GATE_A_V5_READ_PASS
RC=0
```

TV=4 followed by AUDIO=9 closes Gate A source semantics and unblocks Gate B PARTY lifecycle/source-isolation work.

Until those two physical observations exist, Gate A v5 remains **ACTIVE / PHYSICAL PENDING**.
