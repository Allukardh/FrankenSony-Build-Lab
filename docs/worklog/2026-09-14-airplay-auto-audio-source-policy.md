# 2026-09-14 — AirPlay automatic AUDIO source policy

**Status:** PRODUCT REQUIREMENT UPDATED / CONTROL-PLANE VALIDATION PENDING  
**Physical baseline:** accepted M16.R.0260 corrected FRANK_OMNI firmware  
**AirPlay data-plane:** Gate A CLOSED/PASS; Gate B READY/NEXT; zero PCM until Gate B closes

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

No automatic switch to TV or another arbitrary function is part of the design.

## 2. Gate discipline is preserved

This requirement change does **not** merge control-plane switching into the first PARTY lifecycle test.

The next physical sequence remains split deliberately:

```text
Gate B1 — PARTY lifecycle, zero PCM
  manually place Frank on AUDIO
  prove native PARTY 44.1/start/state/stop
  prove source remains stable

Gate B2 — native AirPlay source-control plane, zero PCM
  start from a non-AUDIO function
  invoke the chosen native Sony function-switch path
  require FunctionStatus transition -> AUDIO(9)
  validate deterministic/manual-override behavior

Gate C — first controlled PARTY PCM
  combine accepted PARTY lifecycle with accepted source-control semantics
```

This preserves one new discriminant per physical gate.

## 3. M16.R.0260 removes the previous CLI blocker

Accepted 0260 provides:

```text
bp2012somt80 -> right5 / boot
omni         -> right0 / FRANK_OMNI
```

FRANK_OMNI right0 is deliberately universal for command classes 0..7. Therefore the prior Gate B access-0 blocker is closed by the accepted firmware.

The Sony CLI remains hierarchical; PARTY commands are reached by directory navigation rather than shell-like multiword paths:

```text
cd playback
cd party
```

## 4. Native source-switch candidate — static reverse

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

for its AUDIO-input path.

This is strong static evidence that Sony already exposes an original control-plane mechanism suitable for an automatic AUDIO transition. It is **not yet physical proof** that `func_switch 9` alone completes the full user-visible function transition; that behavior must be tested in Gate B2 before production use.

## 5. Proposed production semantics

Accepted requirement:

```text
session/playback activation -> request AUDIO automatically
```

Recommended policy, pending final operator acceptance and physical validation:

```text
on AirPlay activation:
  remember the function active before AirPlay
  request AUDIO(9)
  wait for native FunctionStatus == 9
  only then start/enable PARTY audio

while AirPlay is active:
  do not repeatedly fight a deliberate manual user source change
  if the user leaves AUDIO, stop/mute PARTY delivery rather than forcing AUDIO again in a loop

on normal AirPlay end:
  optionally restore the pre-AirPlay function only if
    - Frank is still on AUDIO, and
    - no manual source override occurred during the session
```

The automatic return behavior is a recommendation, not yet an accepted requirement. Wake-from-standby is also out of scope until separately validated.

## 6. Immediate physical continuation

Before starting PARTY lifecycle on the new 0260 baseline, perform one read-only CLI-tree visibility preflight:

```text
Ctrl+C
Password: bp2012somt80
(wait a few seconds if desired)
omni
whoami
ls
cd playback
ls
cd party
ls
```

Expected:

```text
whoami -> FRANK_OMNI
playback directory visible
party directory visible
get_party_state / party_set_sample_rate / party_listener_start / party_stop visible
```

No PARTY handler, source switch or PCM is executed by this listing-only preflight.

## 7. Safety boundary

```text
persistent writes          NONE
firmware/NAND writes       NONE
PCM in Gate B1/B2          NONE
auto-switch physical test  NOT YET EXECUTED
standby/wake integration   OUT OF SCOPE FOR NOW
```
