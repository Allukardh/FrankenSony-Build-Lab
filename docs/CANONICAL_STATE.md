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
**Active project gate:** **Gate B — native PARTY lifecycle/source isolation, zero PCM**.

> **Restart point:** read this file, then `docs/worklog/2026-09-14-gateA-v5-physical-pass.md`, then `docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md`, then `diagnostics/xif-party-probe/REVERSE_NOTES.md`. The UART/CLI baseline and Gate A are CLOSED. Do not reopen raw MTD repair, whole fast-init restore, r4 `aw2s_*` suppression, IFCON key-debug, old XIF standalone emulation, or `/proc/<pid>/mem` FunctionStatus reads unless contradictory physical evidence appears.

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
normal boot                           PASS
true AC cold boot                     PASS
true Sony Factory Init                PASS
post-reset first boot                 PASS
post-reset final AC cold boot         PASS
quiet normal UART                     PASS
direct-root telnet                    PASS
Ctrl+C service CLI                    PASS
bp2012somt80 authentication           PASS
visible Command>                      PASS
visible service-command responses     PASS
former global menu/UI/kernel flood    ABSENT
manual NMS repair after reset         NOT REQUIRED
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

Final `bdpprog`:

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

## 3. AirPlay product invariant

AirPlay Classic transport/Shairport Sync 5.5.1 is already runtime/physical PASS. Native 44.1 kHz is solved.

Accepted product target:

```text
AirPlay/Shairport PCM
 -> Sony PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

Source policy:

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

## 4. Native PARTY architecture — accepted static target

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

PARTY deliberately skips physical input switching but still enters the common Sony playback/SOUND EFFECT path. This is the accepted ingress architecture.

## 5. Gate A v1-v4 — closed history

The independent `libX2.so` path was investigated through v1-v4. Gate A v4 physically reached the first complex Sony host-runtime dependency:

```text
sRM_GetGlobalUniqueMsgGrpName
```

Conclusion:

```text
standalone libX2 process equivalence to initialized bdpprog = DISPROVED
```

Do not emulate `sRM`/`sMsg` or extend the v4 shim.

## 6. Gate A v5 — PHYSICAL PASS / CLOSED

The first v5 implementation proved the canonical running 0259 `bdpprog` exports exactly one defined:

```text
_u1_Func_Status @ 0x018e3823
size 1
source .dynsym
```

External process-memory observation was rejected because both:

```text
pread(/proc/<pid>/mem)
lseek()+read(/proc/<pid>/mem)
```

failed with `ESRCH` on the vendor kernel. That route is CLOSED; do not escalate to ptrace, `/dev/mem`, injection or process writes merely to observe FunctionStatus.

Static reverse then identified the native Sony registry item consumed by the FunctionStatus getter:

```text
registry numeric ID  95 (0x5f)
Sony item name        FUNCTION_OF_SYSCON
getter                info_function_of_syscon_get() @ 0x0057DF64
```

Physical observations on the accepted 0259 baseline:

```text
TV selected manually:
  FUNCTION_OF_SYSCON: 0x04
  -> PHYSICAL PASS

AUDIO selected manually:
  FUNCTION_OF_SYSCON: 0x09
  -> PHYSICAL PASS
```

Therefore:

```text
TV    -> 4  PHYSICAL PASS
AUDIO -> 9  PHYSICAL PASS
Gate A     PHYSICAL PASS / CLOSED
```

The quiet 0259 baseline required temporary runtime diagnostic visibility via `log_stop` for the `setreg_rw r` output; `log_stop_fn` returns that temporary mode to normal. No persistent writes were involved.

Primary acceptance record:

```text
docs/worklog/2026-09-14-gateA-v5-physical-pass.md
```

## 7. Active Gate B — native PARTY lifecycle/source isolation, zero PCM

Gate B is now **UNBLOCKED / ACTIVE**.

Purpose:

```text
AUDIO(9) guard
 -> configure PARTY 44.1 kHz
 -> start native PARTY lifecycle
 -> verify PARTY state/lifecycle
 -> verify FunctionStatus remains AUDIO(9)
 -> stop PARTY
 -> verify clean stop
 -> verify FunctionStatus remains AUDIO(9)
```

Gate B must contain **zero PCM**.

Preferred host-context control surface is the native Sony `bdpprog` playback CLI, whose PARTY subtree statically resolves to in-process handlers including:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

Before physical execution, exact command syntax/arguments and state expectations must be audited from the canonical binary and documented. No PARTY physical command is implicitly authorized merely because Gate A passed.

## 8. Gate C — blocked

Only after Gate B passes may the project feed the first short controlled native PCM stream:

```text
LPCM stereo
16 bit
44.1 kHz
```

Gate C must verify native source isolation, correct speed/pitch, clean stop/flush, no stale audio, and Sony `SOUND EFFECT` behavior.

## 9. Restart rule

For the next chat/session, read in order:

```text
README.md
docs/CANONICAL_STATE.md
docs/worklog/2026-09-14-gateA-v5-physical-pass.md
diagnostics/xif-party-probe/REVERSE_NOTES.md
docs/ROADMAP.md
```

Then resume **Gate B**. Do not revalidate the 0259 baseline or Gate A without contradictory new physical evidence.
