# 2026-09-14 — AirPlay automatic AUDIO source policy

**Status:** PRODUCT REQUIREMENT UPDATED / CONTROL-PLANE VALIDATION PENDING  
**Physical baseline:** accepted M16.R.0260 corrected FRANK_OMNI firmware  
**AirPlay data-plane:** Gate A CLOSED/PASS; Gate B1 ACTIVE; zero PCM until Gate B closes

## 1. Requirement change

The previous product rule that AirPlay must never switch Frank's function automatically is **superseded by explicit operator decision**.

New product behavior:

```text
AirPlay playback/session activation
 -> Frank automatically selects AUDIO
 -> native PARTY backend becomes the AirPlay audio source
 -> Sony DSP / SOUND EFFECT remains authoritative
```

The intended user experience is analogous to a native AirPlay television: selecting Frank as the AirPlay target should bring Frank to the AirPlay-associated function without requiring a separate manual source change.

AUDIO remains the dedicated Frank function for AirPlay:

```text
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
```

No automatic switch to TV or another arbitrary function is part of activation.

## 2. Final source/lifecycle product policy

Accepted operator policy:

```text
on AirPlay activation:
  request AUDIO(9) through a Sony-native source-control path
  wait for native FunctionStatus == 9
  only then enable/start PARTY audio

while AirPlay is active:
  do not repeatedly fight a deliberate manual user source change
  if the user leaves AUDIO, stop/mute PARTY delivery rather than forcing AUDIO again in a loop

on AirPlay disconnect/end while AirPlay still owns AUDIO:
  leave PARTY cleanly
  return Frank to HOME
```

The previous recommendation to remember and restore the pre-AirPlay function is **superseded**. The desired normal end-state is HOME, matching the operator's preferred native-TV-like experience.

Manual override remains authoritative. If the user deliberately leaves AUDIO during an active AirPlay session, automation should not later tear the user away from that manually selected function merely because the background AirPlay session disconnects. In that case, disconnect cleanup should leave the user's current function alone.

The exact Sony-native HOME transition mechanism still requires reverse/physical validation; no HOME numeric function value is assumed here.

Wake-from-standby remains separate future scope.

## 3. Gate discipline is preserved

This requirement change does **not** merge control-plane switching into the first PARTY lifecycle test.

The physical sequence remains split deliberately:

```text
Gate B1 — PARTY lifecycle, zero PCM
  manually place Frank on AUDIO
  prove native PARTY 44.1/start/state/stop
  prove source remains stable

Gate B2 — native AirPlay source-control plane, zero PCM
  start from a non-AUDIO function
  invoke the chosen native Sony function-switch path
  require FunctionStatus transition -> AUDIO(9)
  validate manual-override behavior
  validate accepted disconnect cleanup -> HOME when AirPlay still owns AUDIO

Gate C — first controlled PARTY PCM
  combine accepted PARTY lifecycle with accepted source-control semantics
```

This preserves one discriminant per physical gate as far as practical; B2 may be internally split into activation-to-AUDIO and disconnect-to-HOME subtests if the reverse identifies independent Sony control paths.

## 4. M16.R.0260 removes the previous CLI blocker

Accepted 0260 provides:

```text
bp2012somt80 -> right5 / boot
omni         -> right0 / FRANK_OMNI
```

FRANK_OMNI right0 is deliberately universal for command classes 0..7. Therefore the prior Gate B access-0 blocker is closed by the accepted firmware.

## 5. Correct Sony CLI hierarchy for PARTY

The first 0260 physical tree preflight proved OMNI but disproved `playback` as a root directory.

Static reverse of `playback_cli_attach_cmd_tbl()` and `cli_parser_attach_cmd_tbl()` resolves the attachment group:

```text
playback_cli_attach_cmd_tbl()
 -> c_cli_attach_cmd_tbl(playback_table, 2, 2, 0)

attachment group 2 = app / Application
```

Therefore the exact hierarchy is:

```text
root
 -> app
 -> playback
 -> party
```

Correct navigation:

```text
cd app
cd playback
cd party
```

See:

```text
docs/worklog/2026-09-14-gateB1-omni-cli-tree-preflight.md
```

## 6. Native source-switch candidate — static reverse

Fresh reverse of the unchanged Sony source-control code identified a native CLI setter:

```text
command  func_switch
alias    func
help     function_switch [type]
access   2
handler  0x006CAEB8
```

The handler requires exactly one argument and performs:

```text
argv[1]
 -> a_atoi()
 -> d_ifcon_set_target_function(value)
```

Relevant target setter:

```text
d_ifcon_set_target_function @ 0x007934C4
```

Independent Sony diagnostic code statically cross-validates AUDIO value 9 by invoking:

```text
d_ifcon_set_target_function(9)
d_ifcon_set_function_syscon(9)
```

This is strong static evidence that Sony already exposes an original control-plane mechanism suitable for automatic AUDIO transition. It is **not yet physical proof** that `func_switch 9` alone completes the full user-visible function transition; that behavior must be tested in Gate B2 before production use.

The HOME return path remains under reverse and must not be guessed from an unvalidated function number.

## 7. Immediate physical continuation

The first OMNI/root-list preflight physically passed, but `playback` was attempted at the wrong hierarchy level. Continue from FRANK_OMNI with the corrected read-only path:

```text
cd app
ls
cd playback
ls
cd party
ls
```

For a fresh CLI session:

```text
Ctrl+C
Password: bp2012somt80
omni
whoami
cd app
ls
cd playback
ls
cd party
ls
```

Expected final listing includes:

```text
get_party_state
party_set_sample_rate
party_listener_start
party_stop
```

No PARTY handler, source switch or PCM is executed by this listing-only preflight.

## 8. Safety boundary

```text
persistent writes          NONE
firmware/NAND writes       NONE
PCM in Gate B1/B2          NONE
auto-switch physical test  NOT YET EXECUTED
HOME return physical test  NOT YET EXECUTED
standby/wake integration   OUT OF SCOPE FOR NOW
```
