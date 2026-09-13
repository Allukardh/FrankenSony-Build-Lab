# 2026-09-13 — Sony native registry readback PHYSICAL PASS

## Scope

Read-only physical validation of the built-in Sony `setreg_rw` service path on the running Frank. No persistent write was executed.

Operator entered the access-class-5 `bdpprog` CLI through UART with the previously reversed credential and obtained:

```text
CLI is ON
Command>
```

Then executed only:

```text
setreg_rw r DMS_OUTPUT
setreg_rw r NMS_OUTPUT
setreg_rw r NMS_INPUT
setreg_rw r D_USB_CLI_FLAG
setreg_rw r FORCE_UPG
```

Captured output identity:

```text
file    saida(20260913-174254)
size    827 bytes
MD5     4d0aac15d53fd724c286fc9ac7ecc3a4
SHA256  7facf87656e93e9ced1fe7a490673c90fbb2d9b8f6aa817bca3ec790308d1889
```

## Physical result

```text
DMS_OUTPUT
  u4DevId = 24
  u8Offset = 0x142
  u4MemLen = 0x1
  value = 0x00

NMS_OUTPUT
  u4DevId = 24
  u8Offset = 0x143
  u4MemLen = 0x1
  value = 0x00

NMS_INPUT
  u4DevId = 24
  u8Offset = 0x144
  u4MemLen = 0x1
  value = 0x00

D_USB_CLI_FLAG
  u4DevId = 24
  u8Offset = 0x3E5
  u4MemLen = 0x1
  value = 0xFF

FORCE_UPG
  u4DevId = 24
  u8Offset = 0x3E3
  u4MemLen = 0x1
  value = 0x00
```

## Classification

**PHYSICAL PASS.**

This closes the remaining uncertainty that `setreg_rw` might address a parallel abstraction rather than the persistent fast-init bytes. The running official Sony service path itself reports device 24, the exact reversed offsets and one-byte accesses, and every returned value matches the independent current raw `fast_init_param_before_keydebug.bin` dump.

Thus the following mappings are now both OFFLINE-PROVED and PHYSICALLY-PROVED:

```text
DMS_OUTPUT      -> mtd24 +0x142
NMS_OUTPUT      -> mtd24 +0x143
NMS_INPUT       -> mtd24 +0x144
FORCE_UPG       -> mtd24 +0x3E3
D_USB_CLI_FLAG  -> mtd24 +0x3E5
```

## Canonical comparison

Trusted pre-DeepSeek canonical fast-init MD5 `34c16c88f773ff911783aa0bb8e72c0f` contains:

```text
DMS_OUTPUT      0x01
NMS_OUTPUT      0x01
NMS_INPUT       0x01
FORCE_UPG       0xFF
D_USB_CLI_FLAG  0x00
```

Current physical Sony-native readback is:

```text
DMS_OUTPUT      0x00
NMS_OUTPUT      0x00
NMS_INPUT       0x00
FORCE_UPG       0x00
D_USB_CLI_FLAG  0xFF
```

No write is authorized merely by this comparison. `FORCE_UPG` is a one-shot state field and other fast-init bytes are demonstrably lifecycle-managed by Sony; restoration must remain register-specific and semantics-aware rather than byte-for-byte rollback of the 0x420 record.

## Additional restoration-scope finding

`fast_init +0x3E2` must not be treated as arbitrary DeepSeek residue. Historical physical runtime logs show it being read inside `IFCON_CEC` initialization immediately around HDMI-CEC hot-plug/state processing and associated native partition writes. It is therefore a Sony lifecycle-managed field and is excluded from blind restoration.

`D_DIAG_MODE` at `+0x149` remains a named persistent flag whose canonical value is `0x00` while the current raw dump is `0xFF`. The next physical step is one additional read-only native query:

```text
setreg_rw r D_DIAG_MODE
```

Only after that result should the exact persistent restoration set be finalized and presented for explicit operator authorization.

## Safety state

```text
persistent writes performed in this gate = NONE
raw dd writes                            = NONE
authorized write set                     = NOT YET FINALIZED
```
