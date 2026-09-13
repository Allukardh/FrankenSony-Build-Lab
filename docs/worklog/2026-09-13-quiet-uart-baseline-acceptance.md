# 2026-09-13 — Quiet UART baseline acceptance and service-CLI limitation

## Physical result

After the authorized Sony-native write:

```text
setreg_rw w NMS_OUTPUT 1
```

with immediate readback:

```text
DMS_OUTPUT = 0
NMS_OUTPUT = 1
NMS_INPUT  = 0
```

a true cold boot was performed.

Current boot capture:

```text
saida(20260913-182252)
```

Historical physical reference:

```text
BDV-E2100_boot_115200(COMO ERA).txt
```

The current boot now has the same relevant UART shape as the historical quiet reference:

```text
preloader / DRAM / ARM2 / early U-Boot
normal boot mode!
reads fast_init +0x142/+0x143/+0x144
fastboot setup
write dram: SBDV
UART quiet thereafter
```

Operating the Frank with the remote produces no continuing kernel/userspace/UI/playback/ACFG/`aw2s_*` output.

Classification:

```text
QUIET UART RESTORATION = PHYSICAL PASS
NMS_OUTPUT causal gate = PHYSICAL PASS
cold boot             = PASS
```

## Root/telnet acceptance

After the same cold boot, direct-root telnet TCP/23 was tested and remains fully functional.

```text
telnet root = PASS
```

The r3 root path is therefore unaffected by the NMS_OUTPUT repair.

## Service CLI preservation hypothesis — PHYSICAL FAIL

The project intentionally left:

```text
NMS_INPUT = 0
```

while setting:

```text
NMS_OUTPUT = 1
```

to test whether service input could remain active while background UART output was suppressed.

Observed:

1. `Ctrl+C` produced no visible `Password:` prompt.
2. To distinguish invisible output from disabled/unavailable input, a blind non-persistent test was performed:

```text
Ctrl+C
bp2012somt80
fldall_on
```

3. The front panel did not enter `Front All On`.

Therefore the Sony/bdpprog service CLI is not practically usable in the quiet state.

Classification:

```text
NMS_OUTPUT=1 + NMS_INPUT=0
  quiet background UART = PASS
  bdpprog service CLI    = FAIL / unavailable in practice
```

This proves an additional runtime/userspace dependency beyond the independently proved boot-word bit separation. Do not assume `NMS_INPUT=0` alone is sufficient to keep `Ctrl+C -> Password -> Command>` available when global NMS output is disabled.

## Console distinction remains

Three access layers remain conceptually distinct:

```text
Sony/bdpprog service CLI -> Command>        currently unavailable in quiet mode
U-Boot console            -> mt8561_base #  never obtained
Linux root                -> telnet #        PHYSICAL PASS
```

The quiet baseline should not be reverted merely to keep the service CLI permanently exposed. Linux root is the primary development/maintenance path for the FrankenSony project.

## Offline reverse check for maintenance-on-demand

The exact official M16.R.0257 `bdpprog` and `bdpdrv.ko` were re-opened after the physical test.

Confirmed binary identities:

```text
bdpprog official SHA256
4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8

bdpdrv.ko official SHA256
d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

Relevant code path:

```text
setreg_rw handler @ 0x00649d1c
  -> diagmode_cfg_registry_rw @ 0x006b0da8
  -> d_rw_registry @ 0x00795c58
  -> Sony resource-manager rm_set/rm_get
```

`d_rw_registry()` builds the Sony registry request and uses `rm_set` for writes and `rm_get` for reads. The historical `cliprog` route is not equivalent: it targets a different CLI (`drvcli.ko`) and cannot simply invoke the userspace `bdpprog` service commands.

Therefore there is no currently proved safe shell one-liner for changing `NMS_OUTPUT` from telnet while the service CLI is unavailable.

Future optional enhancement:

```text
frankreg / maintenance helper
  -> reproduce the exact Sony native registry API from root telnet
  -> NMS_OUTPUT 1 -> 0
  -> reboot into verbose/service-maintenance mode
  -> maintenance
  -> NMS_OUTPUT 0 -> 1
  -> reboot back to quiet mode
```

This helper must use the native Sony resource-manager path or another equivalently proved mechanism. Raw `dd` against mtd24 remains prohibited.

## Accepted operational baseline

Current state:

```text
Sony M16.R.0257-derived runtime/files
project updater M16.R.0258 r3
persistent direct-root telnet = PASS
quiet/original-like UART       = PASS
Sony normal runtime/UI         = PASS by operator use
NMS_OUTPUT                     = 1
NMS_INPUT                      = 0 (left untouched intentionally)
DMS_OUTPUT                     = 0 (left untouched)
service CLI in quiet mode      = unavailable
raw MTD writes                 = none
```

For product development, this is accepted as the clean operational baseline. The optional maintenance helper is not a prerequisite for resuming FunctionStatus Gate A v5 / native PARTY / AirPlay work.
