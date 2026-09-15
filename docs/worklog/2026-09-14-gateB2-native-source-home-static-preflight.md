# 2026-09-14 — Gate B2 native AUDIO activation and HOME return static preflight

**Status:** STATIC PASS / READY FOR PHYSICAL B2-A RETRY  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI  
**Gate:** B2 — product source control, zero PCM

## 1. Scope

Gate B2 remains intentionally independent from PCM. It proves two Sony-native control-plane primitives required by the accepted AirPlay product behavior:

```text
B2-A  non-AUDIO source -> native target-function request -> AUDIO(9)
B2-B  active PARTY/AirPlay ownership -> native playback cleanup -> Sony HOME/PSESONY
```

Do not combine either primitive with PCM, Shairport playback or synthetic metadata.

The static reverse below uses the exact official M16.R.0257 `bdpprog` already used for application/playback reverse:

```text
size    25,946,932
SHA256  4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
MD5     d8be7d03760d3fdf8b85c08fb50ad163
```

Accepted 0260 modifies CLI/output/access-control areas but preserves these Sony application/source/playback routines. Runtime acceptance belongs to the physically installed corrected M16.R.0260.

## 2. B2-A — native AUDIO request primitive

### 2.1 CLI command

The native command-table entry is:

```text
name     func_switch
alias    func
handler  0x006CAEB8
help     function_switch [type]
access   2
```

Handler semantics:

```text
argc check
argv[1]
 -> a_atoi()
 -> d_ifcon_set_target_function(value)
 -> return 0
```

Relevant handler tail:

```text
0x006CAEE4  load argv[1]
0x006CAEE8  a_atoi
0x006CAEEC  d_ifcon_set_target_function
0x006CAEF0  return 0
```

### 2.2 Correct CLI hierarchy

The first static read incorrectly attributed `func_switch` to `app -> misc`. Physical attempt 1 disproved that hierarchy: `app -> misc` exists, but `func_switch 9` returns `Invalid command` there.

Re-reading the exact command-table entry layout resolves the real parent:

```text
root entry:
  name   psesony
  alias  psesony
  child  0x0185CDA0
  help   psesony commands
  access 2

child table 0x0185CDA0 contains:
  func_switch
  alias   func
  handler 0x006CAEB8
  help    function_switch [type]
  access  2
```

Correct operational path:

```text
root -> psesony -> func_switch
```

Superseded path:

```text
root -> app -> misc -> func_switch   WRONG / DO NOT REUSE
```

### 2.3 Why `func_switch 9` is preferable to direct SYSCON forcing

`d_ifcon_set_target_function @ 0x007934C4` writes Resource Manager resource:

```text
resource ID 0x116
payload     4-byte requested function
```

This is a TARGET_FUNCTION request, not a direct overwrite of effective function state.

Related IFCON resources distinguish the concepts:

```text
d_ifcon_get_current_function    -> resource 0x113
d_ifcon_set_target_function     -> resource 0x116
d_ifcon_set_current_function    -> resource 0x117
d_ifcon_set_function_syscon     -> resource 0x1AC
```

Desired product semantics:

```text
request target 9
 -> Sony IFCON/resource state machine
 -> native function-change callbacks/UI
 -> effective FUNCTION_OF_SYSCON becomes 9
```

Do not use direct `d_ifcon_set_function_syscon(9)` or write `FUNCTION_OF_SYSCON` in product logic.

### 2.4 Independent AUDIO identity cross-check

`diagmode_audio_in_start @ 0x006B7688` contains a path using value `9` for AUDIO and calls both:

```text
d_ifcon_set_target_function(9)
d_ifcon_set_function_syscon(9)
```

The first confirms target identity. The second is diagnostic/direct-state forcing and is not the preferred production route.

PSESONY also registers function-change callbacks including:

```text
a_psesony_function_switch_cb
event_cbk_function_changed_reg
event_cbk_function_of_ifcon_changed_reg
a_psesony_function_ifcon_changed_cb
```

## 3. B2-A physical attempt 1 — invalid hierarchy, mechanism NOT executed

Operator capture:

```text
file    saida(20260915-022725)
size    2091 bytes
MD5     70ce56771f57e96f5174f7528fd69fee
SHA256  38eea32302065c28ee309f8acaf3204459d9e00513a657f0ad9b3ad362d6a7d5
```

The operator clarified the two initial source reads:

```text
first read  0x09 / AUDIO  -> CLI session was started while Frank was still on AUDIO
manual source change     -> operator then switched Frank to TV as requested
second read 0x04 / TV     -> valid B2-A starting state
```

Therefore the initial `0x09` is expected operator chronology, not a source-state anomaly.

Physical result:

```text
FRANK_OMNI                              PASS
log_stop                               active
valid B2-A starting state              0x04 / TV
root -> app -> misc                    PASS
func_switch 9 in app.misc              Invalid command
native target-function handler reached NO
source-switch mechanism tested         NO
PCM                                    NONE
```

Classification:

```text
B2-A attempt 1 = INVALID CLI PATH / PRE-HANDLER REFUTATION
```

Do not classify this as failure of `d_ifcon_set_target_function(9)`: the handler never executed.

## 4. Corrected B2-A physical discriminant

Start from TV:

```text
FUNCTION_OF_SYSCON = 0x04
```

Then:

```text
cd /
cd psesony
```

Before execution, verify the PSESONY help table visibly contains:

```text
func_switch(func): function_switch [type]
```

Then execute once:

```text
func_switch 9
```

Wait a few seconds for the normal Sony state machine.

PASS requires both:

```text
visible product transition TV -> AUDIO
FUNCTION_OF_SYSCON = 0x09
```

Forbidden:

```text
setreg_rw w ...
d_ifcon_set_function_syscon(...)
synthetic remote input
PARTY start
PCM
```

If the correctly located `func_switch 9` executes but effective state stays 0x04 or the visible UI stays TV, stop and preserve the capture. Do not add a direct-force call.

## 5. B2-B — native HOME return primitive resolved

HOME is reached through Sony application/playback return, not through an invented function number.

Relevant routines:

```text
pb_send_msg_and_resume_home @ 0x00592B64
pb_resume_home_with_param   @ 0x00592BC4
pb_resume_home              @ 0x0059F884
pbk_home_start              @ 0x0061B514
```

Sony HOME application:

```text
PSESONY
```

`pb_resume_home()` ultimately resumes:

```text
a_amb_resume_app("PSESONY")
```

## 6. Decisive PARTY HOME-key path

`pb_party_normal_key_proc @ 0x0058213C` contains a native HOME-event branch:

```text
pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
```

At the call site:

```text
r0 = 29  ; PB_MEDIA_AUDIO_PARTY
r2 = 8   ; HOME-return reason
fifth arg = 1
```

This is the exact native behavior used when the real HOME control is pressed while PARTY owns playback.

## 7. HOME semantics

For PARTY, `pbk_home_start` reaches the PARTY-specific stop/cleanup path before resuming:

```text
a_amb_resume_app_with_para("PSESONY", ...)
```

Product meaning:

```text
active PARTY
 -> native PARTY cleanup
 -> playback relinquishes ownership
 -> PSESONY HOME resumes
```

HOME is an application/UI return and does not necessarily change the underlying selected function. Therefore B2-B must not require `FUNCTION_OF_SYSCON` to leave `0x09`.

Expected acceptable result:

```text
PARTY UI disappears
Sony HOME/XMB visibly returns
FUNCTION_OF_SYSCON may remain 0x09
```

## 8. B2-B physical strategy

Only after B2-A passes:

```text
AUDIO(9)
 -> party_set_sample_rate 1
 -> party_listener_start
 -> PARTY UI visible, zero PCM
 -> press real HOME button once
 -> PARTY UI disappears
 -> Sony HOME/XMB appears
 -> no crash/reboot/hang
```

The real HOME button is a proof mechanism for the native PARTY HOME branch; production integration should invoke the native HOME-return primitive/state path directly, not synthesize a key.

## 9. Gate B2 split

```text
B2-A  target-function request to AUDIO(9)     STATIC PASS / PHYSICAL RETRY NEXT
B2-B  PARTY cleanup + PSESONY HOME return     STATIC PASS / PHYSICAL AFTER B2-A
```

No PCM belongs in either subgate. Gate C remains blocked until B2 closes.
