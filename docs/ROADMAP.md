# Frank roadmap

This roadmap tracks only the current engineering process. Historical DeepSeek/Cherry plans are not inherited automatically.

## Priority 0 — M16.R.0259 reset-proof baseline — CLOSED

Accepted production baseline:

```text
M16.R.0259
Sony M16.R.0257-derived runtime
+ persistent direct-root telnet
+ global UART flood forced OFF in kernel
+ Sony service-CLI RX forced ON in kernel
+ Sony service-CLI TX forced through SerPrintStr -> /dev/drv_uart2
+ true Factory Init survival
```

Canonical updater:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

No further UART restoration, fast-init repair, raw NAND work or service-access recovery is required.

## Priority 1 — M16.R.0260 selective CLI + FRANK_OMNI — ACTIVE / OFFLINE ONLY

Approved goals:

```text
A. selective persistent usb_print visibility through SerPrintStr
B. deliberate FRANK_OMNI session mode with classes 0..7
```

Normal state remains:

```text
bp2012somt80 -> native right 5 / boot
quiet global UART
root telnet unchanged
```

Deliberate transition:

```text
right5 --omni + x_cli_passwd(6)--> right0 / FRANK_OMNI
right0 / FRANK_OMNI --omni-------> right5 / boot
```

FRANK_OMNI is RAM/session-only. No fast-init/NAND persistence is introduced.

### 0260 offline gate

Required before any physical flash:

```text
accepted 0259 input hash exact
all candidate preimages revalidated on accepted 0259 bdpprog
kernel byte-identical to 0259
rootfs semantic diff only /usr/local/bin/bdpprog
0259 telnet + CLI-TX patches preserved
usb_print replacement contained in original 0x74-byte footprint
next function at 0x00F6652C unchanged
fd>=0 USB/FD path preserved
fd<0 -> SerPrintStr
sumtk/omni record + handler preimages exact
right0 toggle edits exact
ACL 8-instruction preimage/replacement exact
ACL full 8x8 truth-table PASS
dynamic password index-6 formula PASS
Sony ~cipher helper round-trip PASS
FRANK_OMNI/sumtk strings exact
Sony updater metadata/checksums PASS
clean-room byte-for-byte rebuild PASS
independent audit PASS
```

No flash until every item is PASS.

Primary design record:

```text
docs/worklog/2026-09-14-cli-access-rights-usb-print-frank-omni-0260-design.md
```

## Priority 2 — AirPlay Classic native integration — PAUSED

Gate A is already **PHYSICAL PASS / CLOSED**:

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = 4
AUDIO = 9
```

Current AirPlay state:

```text
Classic transport/Shairport Sync 5.5.1       PASS
native 44.1 kHz                              PASS
native PARTY/AudioIn architecture            ACCEPTED TARGET
standalone-XIF model                         CLOSED
FunctionStatus Gate A v5                     PHYSICAL PASS / CLOSED
PARTY lifecycle Gate B                       INTENTIONALLY PAUSED
first native PCM Gate C                      BLOCKED
```

After 0260 physical acceptance, resume Gate B exactly where paused. Gate B still contains zero PCM and must validate native PARTY lifecycle/source isolation while AUDIO remains FunctionStatus 9.

Expected package sequencing:

```text
M16.R.0259 -> accepted reset-proof baseline
M16.R.0260 -> selective usb_print + deliberate FRANK_OMNI
M16.R.0261 -> next expected AirPlay integration package after Gate B/C
```

## Priority 3 — remaining legacy feature audit/reimplementation

After AirPlay Classic, independently evaluate historical features. Do not import old builds wholesale.

## Priority 4 — AirPlay 2

Only after Classic uses the accepted native audio backend.

## Priority 5 — additional modern media/network features

Candidates include Spotify Connect, exFAT, Samba/CIFS, DLNA renderer/native reuse, Miracast/Wi-Fi Direct and Bluetooth improvements when justified.

## Deferred audio refinements

Bass/LFE/crossover/EQ refinements remain deferred until the native main playback path is stable.
