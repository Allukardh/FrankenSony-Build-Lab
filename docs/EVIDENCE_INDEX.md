# Frank evidence index

This index connects current canonical conclusions to repository artifacts and preserved external evidence. Read `docs/CANONICAL_STATE.md` first; filenames alone do not define project state.

## Current restart evidence

Primary current checkpoint:

```text
docs/worklog/2026-09-14-cli-access-rights-usb-print-frank-omni-0260-design.md
```

It records the approved M16.R.0260 design:

```text
M16.R.0259 remains accepted physical baseline
Gate A v5 remains PHYSICAL PASS / CLOSED
Gate B intentionally paused
0260 = selective usb_print + deliberate FRANK_OMNI
right5 remains default
omni uses native x_cli_passwd(6)
right0 becomes FRANK_OMNI / classes 0..7 only after explicit elevation
no physical flash before complete offline PASS + independent audit
```

Supporting accepted physical checkpoints:

```text
docs/worklog/2026-09-14-gateA-v5-physical-pass.md
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
```

Closed Gate A history/pivots remain preserved in:

```text
docs/worklog/2026-09-12-gateA-runtime.md
docs/worklog/2026-09-14-gateA-v5-physical-symbol-lookup.md
docs/worklog/2026-09-14-gateA-v5-procmem-closed-native-registry-pivot.md
```

Quiet-UART/service-access physical history remains preserved in:

```text
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
docs/worklog/2026-09-13-factory-reset-proof-uart-cli-pivot.md
```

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

### Final accepted 0259 `bdpprog`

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

Accepted quiet/service architecture:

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

### Final reset-proof kernel

```text
SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Kernel policy:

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

Superseded 0259 candidate — **DO NOT FLASH**:

```text
SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
```

## Gate A v5 — canonical physical evidence

The canonical running 0259 host identity was physically verified before source work:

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
pread(/proc/<pid>/mem)         -> ESRCH
lseek()+read(/proc/<pid>/mem)  -> ESRCH
route                          -> CLOSED
```

Accepted native source guard:

```text
registry numeric ID  95 (0x5f)
Sony item name        FUNCTION_OF_SYSCON
TV                    0x04
AUDIO                 0x09
```

Therefore:

```text
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
Gate A = PHYSICAL PASS / CLOSED
```

No persistent write, XIF emulation, PARTY lifecycle or PCM occurred in Gate A.

## M16.R.0260 static design evidence

Source identities:

```text
official Sony 0257 bdpprog SHA256
4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8

accepted running 0259 bdpprog SHA256
0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
```

The 0260 build must start from the accepted 0259 package and exact accepted 0259 `bdpprog`. Candidate offsets/preimages derived during static reverse are not accepted for patching until revalidated against that binary.

### Native right model

```text
0 supervisor
1 admin
2 guest
3 factory
4 diag
5 boot
6 cec
7 driver
```

Stock command-class matrix:

```text
right0 -> 0,1,2,3,7
right1 -> 1,2,3,7
right2 -> 2,3,7
right3 -> 3,7
right4 -> 4
right5 -> 5
right6 -> 6,7
right7 -> 7
```

No stock right is universal.

### Selective `usb_print`

Static target:

```text
usb_print VA 0x00F664B8 .. 0x00F6652B
size 0x74 / 116 bytes
```

Approved replacement semantics:

```text
format into existing 4096-byte buffer
fd >= 0 -> preserve write(fd,...)
fd < 0  -> SerPrintStr(buffer)
```

The next function at `0x00F6652C` must remain untouched. `d_diag_printf` remains a separate route.

### FRANK_OMNI

Approved session model:

```text
bp2012somt80 -> native right5 / boot
omni + native dynamic password index6 -> right0 / FRANK_OMNI
patched right0 -> classes 0..7
omni again -> right5 / boot
```

No fast-init/NAND persistence. No fixed FRANK master password.

Approved patch intent includes:

```text
sumtk record class 7 -> 5
sumtk string -> omni
right5 rejection removed only in sumtk handler
right0 same-right path reused as downgrade to right5
right0 ACL universalized only for current right0
supervisor string -> FRANK_OMNI
```

### Dynamic password helper target

Index-6 value:

```text
0x40000000
| (month  % 10)
| ((day   % 10) << 4)
| (((year / 100) % 10) << 8)
| ((year  % 10) << 12)
| ((hour   % 10) << 16)
| ((minute % 10) << 20)
| ((second % 10) << 24)
```

The host helper must invert Sony `cli_decrypt_cmd()` and emit the printable `~ciphertext` accepted by `x_cli_passwd(6)`. The production implementation must be independently audited and round-trip tested before physical use.

## Active evidence target — 0260 offline gate

Evidence required now:

```text
exact accepted 0259 package input
exact accepted 0259 bdpprog identity
revalidated patch preimages
selective usb_print proof
FRANK_OMNI handler/ACL proof
full 8x8 ACL truth-table
password-6 calculator tests
Sony ~cipher round-trip tests
updater metadata/version/hash validation
clean-room byte-for-byte rebuild
independent audit
```

Until all are PASS:

```text
0260 FLASH NOT AUTHORIZED
Gate B remains intentionally paused
Gate C remains blocked
```

## AirPlay Classic / PARTY architecture evidence

Primary reverse sources:

```text
diagnostics/xif-party-probe/REVERSE_NOTES.md
docs/airplay/HOST_CONTEXT_BRIDGE.md
docs/airplay/README.md
```

Accepted target remains:

```text
PB_MEDIA_AUDIO_PARTY = 29
PARTY -> common AudioIn/MPC path
PARTY LPCM S16 stereo
4 bytes/frame
native sample-rate enum 1 = 44100
```

Static reverse also proves PARTY skips physical input switching while remaining upstream of the common Sony playback/SOUND EFFECT path.

Gate B resumes only after 0260 acceptance; it still contains zero PCM.

## Drive/archive policy

Large/proprietary binaries and raw historical material remain in Drive. GitHub `main` is canonical. Drive is exchange/archive, not a competing live state.
