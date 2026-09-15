# 2026-09-14 — Gate B1 PARTY lifecycle attempt 1 / native UI physical proof

**Status:** PHYSICAL PARTIAL PASS — native PARTY UI proved; lifecycle capture incomplete  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI firmware  
**Gate:** B1 — native PARTY lifecycle/source stability, zero PCM

## 1. Evidence capture

Operator capture:

```text
file    saida(20260915-005815)
size    6652 bytes
MD5     b1a0e27069d2ea93ec495c45661649a2
SHA256  971bdefd36ae7a1e8524bdd0950fe7f8e48e8a1caf882c025acae27be4203c92
```

The previous capture `saida(20260915-004219)` was explicitly withdrawn by the operator and must not be used as evidence.

## 2. Executed sequence visible in capture

```text
whoami
 -> boot

omni
 -> Access right change successful!

setreg_rw r FUNCTION_OF_SYSCON
 -> FUNCTION_OF_SYSCON: 0x09

cd app
cd playback
cd party

get_party_state
 -> no visible diagnostic text

party_set_sample_rate 1
 -> command returned normally

party_listener_start
 -> command returned to prompt normally
```

No `party_data_send` or other PCM/data-send command appears in the capture.

## 3. Physical TV/UI observation

Immediately after `party_listener_start`, with no PCM sent, the operator observed the AUDIO screen change to a Sony PARTY presentation.

Observed elements:

```text
upper-left:
  musical-note symbol
  "PARTY Host"

upper-right:
  musical-note symbol
  "Main"
  "S24.6Mbps" (operator transcription)
```

This is the first physical proof that entering native PARTY media type 29 changes the Frank TV/UI away from the plain AUDIO presentation and into the Sony PARTY display path before any PCM payload is sent.

Classification:

```text
PB_MEDIA_AUDIO_PARTY native visual path   PHYSICAL PASS
PARTY UI appears without PCM              PHYSICAL PASS
custom FrankenSony player required        DISPROVED AS DEFAULT ASSUMPTION
exact metadata/widget population          NOT YET TESTED
```

## 4. Why the screen says "PARTY Host" during `party_listener_start`

Fresh static audit of `pb_normal_show_party_mode_id @ 0x005B74A0` shows that the function has no listener/singer role argument and does not branch on PARTY role before selecting the displayed mode label.

It always loads the same Sony localized resource ID (`0x0ABC`) and writes it to the PARTY mode-identification widget whenever the media-29 normal display is shown.

Therefore:

```text
screen label "PARTY Host"
 != proof that singer/host mode was entered
```

The CLI command still calls:

```text
party_listener_start
 -> _playback_cli_party_listener @ 0x0058D348
 -> pbk_party_listener_start @ 0x00583058
```

and `pbk_party_listener_start` constructs a native playback request with media type 29.

The visible "PARTY Host" label is classified as a fixed Sony PARTY presentation label on this firmware/locale, not a reliable runtime-role indicator.

## 5. Why `get_party_state` printed nothing

`_playback_cli_get_party_state @ 0x0058D2D0` emits its state through `c_dbg_stmt`.

Its static mapping is:

```text
pb_party_mode() == 0 -> "LISTENER"
pb_party_mode() == 1 -> "SINGER" / "SHY SINGER"
otherwise            -> "IDLE"
```

This attempt did not enable the temporary diagnostic path (`log_stop`) before calling `get_party_state`, so the state text was not visible even though the command executed.

This is a diagnostic-visibility issue, not evidence of a PARTY state failure.

## 6. Gate B1 classification

What is proved by this attempt:

```text
FRANK_OMNI access                         PASS
initial source AUDIO / 0x09              PASS
PARTY 44.1 kHz setter returns             PASS / no visible fault
party_listener_start returns              PASS / no crash/reboot
native Sony PARTY screen appears          PHYSICAL PASS
PCM/data sent                             NO
```

What remains unproved in this capture:

```text
initial state visibly IDLE                NOT CAPTURED
post-start state visibly LISTENER         NOT CAPTURED
source while listener active = 0x09       NOT CAPTURED
party_stop                                NOT EXECUTED IN CAPTURE
final state visibly IDLE                  NOT CAPTURED
source after stop = 0x09                  NOT CAPTURED
UI cleanup after stop                     NOT CAPTURED
```

Therefore Gate B1 lifecycle remains **ACTIVE / NOT YET CLOSED**.

## 7. Immediate continuation

If the same CLI session/listener is still active, first enable diagnostic visibility and complete a safe stop/cleanup check. Then perform one clean full zero-PCM run with diagnostic visibility enabled from the start so the canonical state sequence is physically recorded:

```text
IDLE -> LISTENER -> IDLE
```

No PCM is permitted until Gate C.
