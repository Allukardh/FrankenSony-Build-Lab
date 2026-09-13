# 2026-09-13 — M16.R.0259 reset-proof baseline: physical acceptance

## Executive result

The final reset-proof **M16.R.0259** package is now physically accepted on the real Sony BDV-E2100 "Frank".

Canonical package:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

The operator followed the complete acceptance sequence, including the decisive **true Sony Factory Init** test, and reported that all required behaviors remained correct afterward.

Classification:

```text
normal firmware installation        PHYSICAL PASS
normal boot                          PHYSICAL PASS
true AC cold boot                    PHYSICAL PASS
true Sony Factory Init               PHYSICAL PASS
post-reset first boot                PHYSICAL PASS
post-reset final AC cold boot        PHYSICAL PASS
persistent direct-root telnet        PHYSICAL PASS
quiet global UART                    PHYSICAL PASS
Ctrl+C Sony service CLI              PHYSICAL PASS
bp2012somt80 authentication          PHYSICAL PASS
visible Command>                     PHYSICAL PASS
visible service-command responses    PHYSICAL PASS
menu/source/volume flood absent      PHYSICAL PASS
manual NMS repair after reset        NOT REQUIRED
```

This closes the entire clean-baseline / UART / persistent-service-access workstream.

## 1. Accepted firmware architecture

M16.R.0259 is based on the accepted M16.R.0258 r3 clean-root baseline and adds firmware-owned UART/service behavior.

### Persistent direct-root telnet

Existing r3 mechanism remains:

```text
bdpprog command slot -> /bin/franktel &
/bin/franktel -> /usr/sbin/telnetd -l /bin/sh
```

Result:

```text
TCP/23 -> direct root #
```

### Persistent Sony service CLI TX

`bdpprog` patch:

```text
file offset 0x00F5E90C
01 00 00 0A    BEQ common_TX
        ->
00 00 A0 E1    NOP / MOV r0,r0
```

Effect:

```text
cli_boot_print_str()
 -> SerPrintStr()
 -> /dev/drv_uart2
```

The CLI therefore has visible `Password:`, `Command>` and service-command responses without enabling the global diagnostic flood.

### Reset-proof kernel UART policy

The M16.R.0257-derived kernel is patched at the two final policy decisions that consume the U-Boot fast-init flags.

Force global log disabled:

```text
VA 0xC0008734
01 20 13 E2    ANDS r2,r3,#1
        ->
01 20 B0 E3    MOVS r2,#1
```

Force service CLI input enabled:

```text
VA 0xC000875C
02 00 13 E3    TST r3,#2
        ->
00 00 13 E3    TST r3,#0
```

Therefore the custom firmware owns the behavior:

```text
global/kernel/userspace UART flood OFF
Sony service-CLI RX ON
```

independently of what a Factory Init leaves in `NMS_OUTPUT` / `NMS_INPUT`.

U-Boot and fast-init storage remain untouched by the package.

## 2. Why Factory Init was the decisive gate

The earlier runtime proof used the physically established register state:

```text
NMS_OUTPUT = 1 -> global log OFF
NMS_INPUT  = 0 -> service CLI RX ON
```

But Sony Factory Init can change those fast-init bytes. Historical evidence showed that `FF` and `00` both behave as "bit not set" because U-Boot tests exact equality to `1`.

Therefore a one-time NAND write could never be considered reset-proof: Factory Init is a later writer.

The final M16.R.0259 instead forces the desired *effective kernel state* in firmware. The operator's Factory Init test is the physical proof that this architectural change works as intended.

## 3. Physical acceptance sequence

The operator followed the requested order.

### Before Factory Init

After normal Sony update to M16.R.0259:

```text
normal boot -> quiet UART                         PASS
telnet TCP/23 -> direct root #                   PASS
Ctrl+C -> visible Password:                      PASS
bp2012somt80 -> visible Command>                 PASS
service command output                            PASS
menu/source/volume -> no former global flood      PASS
true AC cold boot -> repeat                       PASS
```

### Factory Init test

A true Sony restore-to-factory-defaults was then performed.

The operator intentionally did **not** repair `NMS_OUTPUT` or `NMS_INPUT` after reset.

After reset/reboot, and again after the final AC cold boot:

```text
quiet normal UART                                 PASS
direct-root telnet                                PASS
Ctrl+C Sony CLI                                   PASS
Password:/Command> visibility                     PASS
service-command responses                         PASS
normal Frank UI/menu operation                    PASS
former kernel/userspace/UI avalanche               ABSENT
```

This proves M16.R.0259 no longer depends on retained fast-init values for the FrankenSony UART/CLI feature.

## 4. Canonical identities

Final `bdpprog`:

```text
SHA256 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5    362dd6cac3be66fbc9d06616576a7846
```

Final reset-proof kernel uImage:

```text
SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
HCRC   0xC85FE886
DCRC   0xAA07391E
```

Final rootfs:

```text
size   77,791,232
SHA256 fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
```

Final MediaTek `4.bin`:

```text
size   80,972,848
SHA256 50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
inner XOR-u32 0xEA71A1B1
```

## 5. Superseded package

The earlier CLI-TX-only 0259 candidate remains permanently superseded and must not be flashed:

```text
SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
```

Its runtime CLI architecture was valid, but it still depended on mutable fast-init values for quiet-output / live-input gating.

## 6. Baseline status after this PASS

The accepted production foundation is now:

```text
M16.R.0259
Sony M16.R.0257-derived runtime
+ persistent direct-root telnet
+ global UART flood forced OFF in kernel
+ Sony service-CLI RX forced ON in kernel
+ Sony service-CLI TX forced through direct UART path
+ true Factory Init survival physically proved
```

No further UART restoration, NMS persistence repair, raw NAND repair or service-access work is required before AirPlay.

## 7. Project restart point

The clean-baseline workstream is CLOSED.

The next active engineering gate is the already prepared **AirPlay FunctionStatus Gate A v5**.

Its purpose is a narrow read-only source observation, validating the native `bdpprog` FunctionStatus state before PARTY lifecycle work:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

Gate A v1-v4 remain closed historical diagnostics. v4 proved that standalone `libX2.so` cannot safely recreate Sony host context and caused the architecture pivot to the native `bdpprog` path.

Resume from:

```text
README.md
docs/CANONICAL_STATE.md
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
docs/worklog/2026-09-12-gateA-runtime.md
```

Then continue Gate A v5. Do not reopen the UART/CLI baseline unless contradictory physical evidence appears.
