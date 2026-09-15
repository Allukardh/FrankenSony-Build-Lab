# 2026-09-14 — Gate B1 native PARTY lifecycle physical acceptance

**Status:** PHYSICAL PASS / CLOSED  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI firmware  
**Gate:** B1 — native PARTY lifecycle/source stability, zero PCM

## 1. Final accepted evidence

Final operator capture:

```text
file    saida(20260915-015218)
size    13047 bytes
MD5     d286e64d1e952ffa59e064b5fa328436
SHA256  4a2691f94f3c92229ff585a0f0f1f46b3424503818bd691b3dcd654f2ef4f2dd
```

The earlier `saida(20260915-004219)` was explicitly withdrawn by the operator and remains ignored.

Supporting captures:

```text
saida(20260915-005815)
size    6652
MD5     b1a0e27069d2ea93ec495c45661649a2
SHA256  971bdefd36ae7a1e8524bdd0950fe7f8e48e8a1caf882c025acae27be4203c92

saida(20260915-013918)
size    5786
```

## 2. Physical result

The final clean rerun performed:

```text
party_set_sample_rate 1
party_listener_start
cd /
setreg_rw r FUNCTION_OF_SYSCON
...
party_stop
cd /
setreg_rw r FUNCTION_OF_SYSCON
log_stop_fn
```

Observed CLI/source result:

```text
party_listener_start               accepted; no crash/reboot
FUNCTION_OF_SYSCON during PARTY    0x09 / AUDIO
party_stop                         accepted; no crash/reboot
FUNCTION_OF_SYSCON after stop      0x09 / AUDIO
log_stop_fn                        normal completion
PCM/data send                      NONE
```

Observed TV/UI result from operator:

```text
listener start  -> Sony PARTY presentation appears
party_stop      -> Sony PARTY presentation disappears cleanly
```

The PARTY presentation observed in the first start contained:

```text
upper-left:  musical-note icon + "PARTY Host"
upper-right: musical-note icon + "Main" + "S24.6Mbps" (operator transcription)
```

No PCM was sent in any B1 lifecycle run.

## 3. Why silent get_party_state does not block acceptance

`get_party_state` remained textually silent even while `log_stop` was active. This is not an operator error and not evidence that PARTY failed.

Static reverse shows the handler reports through `c_dbg_stmt`, whose filtering is independent from the `d_diag_printf`/diagnostic visibility affected by `log_stop`. The same session visibly produced other diagnostic/UI/LIRC output, proving `log_stop` was active.

Do not alter firmware or enable another global logger merely to make the state string visible.

The lifecycle state is instead proved by stronger native behavior plus static invariants:

```text
pb_party_init accepts start only from internal IDLE state
successful listener path sets PARTY mode LISTENER
native media-29 UI appearing proves the listener playback path was entered
party_stop/uninit hides PARTY widgets and returns PARTY state to IDLE
successful subsequent party_listener_start proves the prior stop returned to an acceptable IDLE state
```

Thus the physical sequence is equivalent to:

```text
IDLE -> LISTENER -> IDLE
```

without relying on the filtered debug string.

## 4. Source-stability proof

Gate B1 required PARTY lifecycle not to steal or alter the selected source.

Physical reads proved:

```text
before/entry context     AUDIO / FUNCTION_OF_SYSCON = 0x09
during active PARTY      AUDIO / FUNCTION_OF_SYSCON = 0x09
after party_stop         AUDIO / FUNCTION_OF_SYSCON = 0x09
```

Therefore native PARTY listener playback can be entered/exited while the user-visible Sony source remains AUDIO.

## 5. Native UI acceptance promoted

The prior static UI proof is now physically validated at the lifecycle level:

```text
PB_MEDIA_AUDIO_PARTY=29
 -> Sony normal playback UI appears on real Frank
 -> no PCM required for display ownership
 -> party_stop removes the PARTY presentation cleanly
```

This closes the earlier uncertainty about whether the PARTY UI path was merely dormant/static.

Classification:

```text
Sony native PARTY UI architecture    STATIC PASS + PHYSICAL PASS
custom FrankenSony AirPlay UI        FALLBACK ONLY
```

Metadata field rendering remains a later controlled validation; B1 did not inject synthetic metadata.

## 6. Gate B1 acceptance matrix

```text
M16.R.0260 FRANK_OMNI access         PASS
root/app/playback/party tree         PASS
44.1 kHz config request              PASS
listener start                       PASS
native PARTY UI entry                PASS
source remains AUDIO while active    PASS
party_stop                           PASS
native PARTY UI cleanup              PASS
source remains AUDIO after stop      PASS
restart after prior stop             PASS
PCM sent                             NO
crash/reboot/hang                    NO
```

**Gate B1 is PHYSICAL PASS / CLOSED.**

## 7. Next gate

Proceed to **Gate B2**, still with zero PCM:

```text
1. prove Sony-native automatic transition from a non-AUDIO source to AUDIO(9)
2. prove the complete user-visible source transition, not only a target-function write
3. reverse and physically prove a Sony-native HOME return path
4. keep AUDIO activation and HOME return independent from PCM
```

Known AUDIO candidate remains:

```text
func_switch <integer>
 -> a_atoi(argv[1])
 -> d_ifcon_set_target_function(integer)

AUDIO target = 9
```

The exact native HOME transition remains unresolved and must not be guessed.
