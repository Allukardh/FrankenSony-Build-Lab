# Frank evidence index

This index connects current canonical conclusions to repository artifacts and preserved external evidence. Read `docs/CANONICAL_STATE.md` first; filenames alone do not define project state.

## Current restart evidence

Primary current checkpoint:

```text
docs/worklog/2026-09-14-gateA-v5-physical-pass.md
```

It records the native Sony FunctionStatus physical acceptance:

```text
TV selected manually     -> FUNCTION_OF_SYSCON: 0x04 -> PASS
AUDIO selected manually  -> FUNCTION_OF_SYSCON: 0x09 -> PASS
Gate A                    -> PHYSICAL PASS / CLOSED
```

Baseline checkpoint:

```text
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
```

It records:

```text
normal update/boot                   PASS
true AC cold boot                    PASS
true Sony Factory Init               PASS
post-reset final AC cold boot        PASS
direct-root telnet                   PASS
Ctrl+C/password/Command>             PASS
service-command output               PASS
former global UART flood             ABSENT
manual NMS repair after reset        NOT REQUIRED
```

Gate A history/pivots:

```text
docs/worklog/2026-09-12-gateA-runtime.md
docs/worklog/2026-09-14-gateA-v5-physical-symbol-lookup.md
docs/worklog/2026-09-14-gateA-v5-procmem-closed-native-registry-pivot.md
```

These record, respectively:

- standalone-XIF host-context boundary and pivot;
- physical `.dynsym` resolution of `_u1_Func_Status`;
- rejection of `/proc/<pid>/mem` after `pread` and `lseek()+read` both returned `ESRCH`;
- pivot to native registry ID 95 / `FUNCTION_OF_SYSCON`.

## M16.R.0259 — canonical accepted package

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

Classification:

```text
offline build/audit                  PASS
clean-room byte-for-byte rebuild     PASS
normal physical boot                 PASS
AC cold boot                         PASS
Factory Init survival                PASS
post-reset AC cold boot              PASS
CANONICAL PRODUCTION BASELINE        YES
```

### Final `bdpprog`

```text
size    25,946,932
SHA256  0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5     362dd6cac3be66fbc9d06616576a7846
```

Persistent CLI-TX patch:

```text
cli_boot_print_str @ VA 0x00F668F8
file offset 0x00F5E90C
01 00 00 0A -> 00 00 A0 E1
```

### Final reset-proof kernel

```text
SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Kernel policy changes:

```text
VA 0xC0008734
ANDS r2,r3,#1 -> MOVS r2,#1
=> global log disabled path

VA 0xC000875C
TST r3,#2 -> TST r3,#0
=> service CLI input enabled path
```

### Final rootfs / MTK object

```text
rootfs SHA256  fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
4.bin SHA256   50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
```

Superseded 0259 candidate — DO NOT FLASH:

```text
SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
```

## Quiet UART + Sony service CLI evidence

Primary worklogs:

```text
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
docs/worklog/2026-09-13-factory-reset-proof-uart-cli-pivot.md
```

Accepted architecture:

```text
global normal UART flood OFF
Sony CLI RX ON
Sony CLI TX -> SerPrintStr -> /dev/drv_uart2
```

Temporary runtime commands used only for diagnostic visibility:

```text
log_stop
log_stop_fn
```

They are not persistent configuration changes.

## Gate A v5 — canonical physical evidence

Static source/routing evidence:

```text
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
```

Canonical running 0259 host identity was physically verified before source work:

```text
bdpprog MD5 362dd6cac3be66fbc9d06616576a7846
```

Physical symbol evidence:

```text
ELF_SYMTAB_SECTIONS=0
ELF_DYNSYM_SECTIONS=1
FUNC_STATUS_DYNSYM_MATCHES=1
FUNC_STATUS_SYMBOL_MATCHES=1
FUNC_STATUS_SYMBOL_CONFLICT=0
FUNC_STATUS_SYMBOL=_u1_Func_Status
FUNC_STATUS_ADDR=0x018e3823
FUNC_STATUS_SYMBOL_SIZE=1
```

External process-memory route result:

```text
pread(/proc/<pid>/mem)      -> ESRCH
lseek()+read(/proc/<pid>/mem) -> ESRCH
route                       -> CLOSED
```

Native Sony registry reverse:

```text
registry numeric ID  95 (0x5f)
Sony item name        FUNCTION_OF_SYSCON
descriptor table      259 entries
```

Physical native reads:

```text
TV:
  FUNCTION_OF_SYSCON: 0x04
  PHYSICAL PASS

AUDIO:
  FUNCTION_OF_SYSCON: 0x09
  PHYSICAL PASS
```

No persistent write, XIF emulation, PARTY lifecycle or PCM occurred in Gate A.

## AirPlay Classic / PARTY architecture evidence

Primary reverse sources:

```text
diagnostics/xif-party-probe/REVERSE_NOTES.md
docs/airplay/HOST_CONTEXT_BRIDGE.md
docs/airplay/README.md
```

Accepted target:

```text
PB_MEDIA_AUDIO_PARTY = 29
PARTY -> common AudioIn/MPC path
PARTY LPCM S16 stereo
4 bytes/frame
native sample-rate enum 1 = 44100
```

Static reverse also proves PARTY skips physical input switching while remaining upstream of the common Sony playback/SOUND EFFECT path.

## Active evidence target — Gate B

Gate B is now ACTIVE and contains **zero PCM**.

Evidence to collect:

```text
AUDIO/FunctionStatus 9 guard
PARTY 44.1 kHz configuration
native PARTY start
PARTY state observation
source remains AUDIO/9
native PARTY stop
clean stopped/idle observation
source remains AUDIO/9
```

Preferred control plane is the native in-process `bdpprog` playback CLI. Exact command argument syntax/state semantics must be statically audited before physical execution.

Gate C PCM remains blocked.

## Drive/archive policy

Large/proprietary binaries and raw historical material remain in Drive. GitHub `main` is canonical. Drive is exchange/archive, not a competing live state.
