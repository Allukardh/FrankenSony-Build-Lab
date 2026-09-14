# Frank — canonical current state

**Canonical scope:** current ChatGPT-led FrankenSony engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical firmware:** **M16.R.0259 reset-proof baseline**.  
**Direct-root telnet TCP/23:** **PHYSICAL PASS**.  
**Quiet global UART:** **PHYSICAL PASS**.  
**Sony service CLI via Ctrl+C/password/Command>:** **PHYSICAL PASS**.  
**True AC cold boot:** **PHYSICAL PASS**.  
**True Sony Factory Init survival:** **PHYSICAL PASS**.  
**AirPlay FunctionStatus Gate A v5:** **PHYSICAL PASS / CLOSED**.  
**Gate B:** **INTENTIONALLY PAUSED**.  
**Active project gate:** **M16.R.0260 offline build/audit — selective `usb_print` + deliberate FRANK_OMNI**.

> **Restart point:** read this file, then `docs/worklog/2026-09-14-cli-access-rights-usb-print-frank-omni-0260-design.md`. The 0259 baseline and Gate A are CLOSED. Gate B is paused by design until 0260 is accepted. Do not reopen raw MTD repair, whole fast-init restore, r4 `aw2s_*` suppression, IFCON key-debug, old XIF standalone emulation, or `/proc/<pid>/mem` FunctionStatus reads unless contradictory physical evidence appears.

## 1. Canonical physical baseline — M16.R.0259

Final accepted updater:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

Physical acceptance:

```text
normal Sony update installation      PASS
normal boot                          PASS
true AC cold boot                    PASS
true Sony Factory Init               PASS
post-reset first boot                PASS
post-reset final AC cold boot        PASS
quiet normal UART                    PASS
direct-root telnet                   PASS
Ctrl+C service CLI                   PASS
bp2012somt80 authentication          PASS
visible Command>                     PASS
visible service-command responses    PASS
former global menu/UI/kernel flood   ABSENT
manual NMS repair after reset        NOT REQUIRED
```

This remains the production foundation for all subsequent FrankenSony work.

## 2. Persistent root and service-access architecture

Persistent root hook:

```text
bdpprog command slot -> /bin/franktel &
/bin/franktel -> /usr/sbin/telnetd -l /bin/sh
TCP/23 -> direct root #
```

Persistent service-CLI TX patch in final `bdpprog`:

```text
cli_boot_print_str @ VA 0x00F668F8
file offset 0x00F5E90C
01 00 00 0A -> 00 00 A0 E1
```

Effect:

```text
cli_boot_print_str -> SerPrintStr -> /dev/drv_uart2
```

Final accepted 0259 `bdpprog`:

```text
size    25,946,932
SHA256  0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5     362dd6cac3be66fbc9d06616576a7846
```

Reset-proof kernel policy:

```text
VA 0xC0008734
ANDS r2,r3,#1 -> MOVS r2,#1
=> force global log disabled path

VA 0xC000875C
TST r3,#2 -> TST r3,#0
=> force service CLI input enabled path
```

Final kernel SHA256:

```text
1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Final rootfs SHA256:

```text
fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
```

Final MediaTek `4.bin` SHA256:

```text
50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
```

Superseded older 0259 package — **DO NOT FLASH**:

```text
SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
```

## 3. Gate A v5 — PHYSICAL PASS / CLOSED

The earlier independent `libX2.so` path was investigated through Gate A v1-v4 and physically reached the first complex Sony host-runtime dependency:

```text
sRM_GetGlobalUniqueMsgGrpName
```

Conclusion:

```text
standalone libX2 process equivalence to initialized bdpprog = DISPROVED
```

Do not emulate `sRM`/`sMsg` or extend that shim.

Gate A v5 then identified the native source guard:

```text
registry numeric ID  95 (0x5f)
Sony item name        FUNCTION_OF_SYSCON
getter                info_function_of_syscon_get() @ 0x0057DF64
```

Physical observations on accepted 0259:

```text
TV selected manually     -> FUNCTION_OF_SYSCON 0x04 -> PASS
AUDIO selected manually  -> FUNCTION_OF_SYSCON 0x09 -> PASS
```

Therefore:

```text
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
```

External process-memory observation is CLOSED because both `pread(/proc/<pid>/mem)` and `lseek()+read(/proc/<pid>/mem)` returned `ESRCH` on the vendor kernel. Do not escalate to ptrace, `/dev/mem`, injection or process writes merely to observe FunctionStatus.

Primary acceptance record:

```text
docs/worklog/2026-09-14-gateA-v5-physical-pass.md
```

## 4. AirPlay product invariant — preserved, sequencing changed

AirPlay Classic transport/Shairport Sync 5.5.1 is already runtime/physical PASS. Native 44.1 kHz is solved.

Accepted product target remains:

```text
AirPlay/Shairport PCM
 -> Sony PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

Source policy remains:

```text
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
```

AirPlay belongs exclusively to the user-selected **AUDIO** source. There is no automatic source switching. While another source is selected, AirPlay may remain network-connected but must not become audible through PARTY.

The product must preserve Sony's native `SOUND EFFECT` authority:

```text
SOUND MODE
DOLBY PRO LOGIC
DTS NEO:6 MUSIC
DTS NEO:6 CINEMA
2ch STEREO
OFF
```

No late EffectSound/AudMix injection is accepted as the product route.

Gate B is not cancelled. It is deliberately paused while the CLI-access optimization is built and accepted as 0260. AirPlay package work resumes under M16.R.0261.

## 5. Native PARTY architecture — accepted static target

Static reverse proves:

```text
PB_MEDIA_AUDIO_IN    = 25
PB_MEDIA_AUDIO_USB   = 28
PB_MEDIA_AUDIO_PARTY = 29
```

PARTY enters the common AudioIn playback path and is configured as:

```text
codec        LPCM
channel      stereo
sample size  16 bit
sample rate  native PARTY frequency
frame size   4 bytes = S16 L + S16 R
```

Native PARTY sample-rate enum:

```text
0 = 32000
1 = 44100
2 = 48000
```

Classic AirPlay maps naturally to `1 = 44100`.

PARTY deliberately skips physical input switching but still enters the common Sony playback/SOUND EFFECT path. This remains the accepted ingress architecture for the later AirPlay gates.

## 6. Correct native Sony access-right model

The right-name pointer table at VA `0x016EE308` resolves to:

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

The decisive parser ACL is `_search_tbl()` around VA `0x00F7EC50`.

Stock execution matrix:

| Current right | Accepted command classes |
|---:|---|
| 0 supervisor | 0, 1, 2, 3, 7 |
| 1 admin | 1, 2, 3, 7 |
| 2 guest | 2, 3, 7 |
| 3 factory | 3, 7 |
| 4 diag | 4 only |
| 5 boot | 5 only |
| 6 cec | 6, 7 |
| 7 driver | 7 only |

No stock Sony right covers all classes 0..7. The accepted fixed login `bp2012somt80` is native **right 5 / boot**.

Native right-changing commands include:

```text
whoami   class 7 -> prints current right name
suadmin  class 7 -> x_cli_passwd(5) -> right 1
sumtk    class 7 -> x_cli_passwd(6) -> right 0
```

Stock `sumtk` rejects current rights 4, 5 and 6, so a normal right-5 session cannot use it without the approved 0260 changes.

`x_cli_sup_parser()` temporarily sets right 0 only; because stock right 0 still excludes classes 4/5/6, it is not OMNI.

## 7. Active M16.R.0260 design

M16.R.0260 is reassigned from AirPlay to two tightly bounded CLI improvements:

```text
A. make Sony CLI usb_print() selectively persistent without re-enabling global diagnostics
B. add an explicit temporary FRANK_OMNI mode covering command classes 0..7
```

Normal operation must remain:

```text
Ctrl+C -> native Sony authentication
bp2012somt80 -> native right 5 / boot
quiet global UART
root telnet unchanged
```

### 7.1 Selective `usb_print`

`usb_print @ 0x00F664B8` uses global CLI fd `0x018C7A3C`.

Stock behavior:

```text
fd >= 0:
  x_vsnprintf -> existing 4096-byte buffer @ 0x01B85FA4 -> write(fd,...)

fd < 0:
  vdbg_printf(0, fmt, va_list)
```

Accepted 0259 suppresses that global debug fallback, while dedicated `cli_boot_print_str -> SerPrintStr -> /dev/drv_uart2` remains visible.

Approved 0260 behavior:

```text
always format into the existing 4096-byte CLI buffer

fd >= 0:
  preserve write(fd, buffer, strlen(buffer))

fd < 0:
  SerPrintStr(buffer)
```

The replacement must fit entirely inside the original `usb_print` footprint:

```text
VA 0x00F664B8 .. 0x00F6652B
size 0x74 = 116 bytes
```

A proof-of-fit body was previously assembled at 92 bytes and can reuse the original literals at:

```text
0x00F66524 -> 0x018C7A3C
0x00F66528 -> 0x01B85FA4
```

The following function at `0x00F6652C` must remain byte-identical. `d_diag_printf` remains separate and must not be globally enabled.

### 7.2 Deliberate FRANK_OMNI

Approved model:

```text
normal session:
  bp2012somt80 -> right 5 / boot

explicit operator action:
  omni
  -> native x_cli_passwd(6) dynamic challenge
  -> right 0
  -> Frank ACL makes right 0 universal

explicit operator action again:
  omni
  -> right 5 / boot
```

FRANK_OMNI is RAM/session-only. It is not a boot default and introduces no fast-init/NAND state.

Approved patch intent:

```text
sumtk record class: 7 -> 5
sumtk string:       sumtk -> omni
right-5 reject in sumtk handler: disabled
right-0 same-right case: repurposed as immediate downgrade to right 5
right-0 ACL: classes 0..7
supervisor string:  supervisor -> FRANK_OMNI
```

Rights 1/2/3/4/5/6/7 retain their stock class semantics except for the single intentionally reclassified `omni` command.

## 8. Dynamic password index 6

`x_cli_passwd(6)` captures UTC once, prints:

```text
%02d/%02d/%04d %02d:%02d:%02d *
Password:
```

and computes the expected response from that captured timestamp before waiting for input. There is no seconds-race after the challenge is displayed.

Password value formula:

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

The entered response must begin with `~`; Sony `cli_decrypt_cmd()` transforms the supplied ciphertext before the result is parsed as base-16.

The production host helper must be generated from the accepted 0259 reverse, round-trip tested and independently audited before any physical use.

## 9. Active offline gate — mandatory before any 0260 flash

The 0260 build must start from the **accepted 0259 package and accepted 0259 `bdpprog`**, never from the official 0257 binary.

Required checks:

```text
accepted 0259 input hash exact                         PASS
candidate preimages revalidated on accepted 0259      PASS
kernel payload byte-identical to accepted 0259        PASS
rootfs semantic diff only /usr/local/bin/bdpprog      PASS
existing 0259 telnet + CLI-TX patches preserved       PASS
usb_print replacement stays inside original footprint PASS
next function at VA 0x00F6652C unchanged              PASS
USB fd>=0 semantics preserved                         PASS
usb_print fd<0 -> SerPrintStr                          PASS
sumtk/omni record preimage exact                       PASS
right-5 reject instruction preimage exact             PASS
right-0 toggle edits exact                             PASS
ACL 8-instruction preimage/replacement exact           PASS
ACL truth-table all 8x8 combinations                  PASS
FRANK_OMNI/sumtk string replacements exact             PASS
password-6 calculator static formula test              PASS
Sony ~cipher helper round-trip tests                   PASS
Sony updater BIN/ID/version/checksums                  PASS
clean-room rebuild byte-for-byte                       PASS
independent audit of produced artifact                 PASS
```

Until every item passes:

```text
0260 OFFLINE ONLY
FLASH NOT AUTHORIZED
```

## 10. Gate B / Gate C state

```text
Gate A -> PHYSICAL PASS / CLOSED
Gate B -> INTENTIONALLY PAUSED
Gate C -> BLOCKED
```

After 0260 physical acceptance, resume Gate B exactly where it was paused:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz configuration
 -> start native PARTY lifecycle
 -> verify state
 -> verify source still AUDIO(9)
 -> stop PARTY
 -> verify clean stop
 -> verify source still AUDIO(9)
```

Preferred host-context control surface remains the native Sony `bdpprog` playback CLI. Gate B contains zero PCM. Gate C remains the first controlled native PCM gate.

## 11. Version policy

```text
M16.R.0258 -> clean-root development baseline
M16.R.0259 -> accepted reset-proof root + quiet Sony CLI baseline
M16.R.0260 -> selective usb_print + deliberate FRANK_OMNI
M16.R.0261 -> next expected AirPlay integration package after Gate B/C
```

## 12. Restart rule

Read in order:

```text
README.md
docs/CANONICAL_STATE.md
docs/worklog/2026-09-14-cli-access-rights-usb-print-frank-omni-0260-design.md
```

Then continue the 0260 offline gate. Do not flash anything until the complete offline PASS and independent audit are recorded. Do not resume Gate B until 0260 acceptance closes the deliberate pause.
