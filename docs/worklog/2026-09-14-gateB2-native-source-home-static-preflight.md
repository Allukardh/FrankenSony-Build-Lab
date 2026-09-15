# 2026-09-14 — Gate B2 native AUDIO activation and HOME return static preflight

**Status:** STATIC PASS / READY FOR PHYSICAL B2-A  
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

## 2. B2-A — correct native AUDIO request primitive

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

### 2.2 CLI hierarchy proved statically

The Application command table contains a child entry:

```text
name   misc
alias  misc
child  0x01858B80
help   misc commands
```

The `func_switch` entry resides in that `misc` child table. Operational path:

```text
root -> app -> misc -> func_switch
```

This should be physically preflighted by ordinary `cd` navigation before executing the switch.

### 2.3 Why `func_switch 9` is preferable to direct SYSCON forcing

`d_ifcon_set_target_function @ 0x007934C4` writes Resource Manager resource:

```text
resource ID 0x116
payload     4-byte requested function
```

This is a **TARGET_FUNCTION request**, not a direct overwrite of the effective function state.

Related IFCON resources distinguish the concepts:

```text
d_ifcon_get_current_function    -> resource 0x113
d_ifcon_set_target_function     -> resource 0x116
d_ifcon_set_current_function    -> resource 0x117
d_ifcon_set_function_syscon     -> resource 0x1AC
```

Therefore the desired production semantics are:

```text
request target 9
 -> Sony IFCON/resource state machine
 -> native function-change callbacks/UI
 -> effective FUNCTION_OF_SYSCON becomes 9
```

This is preferable to directly calling `d_ifcon_set_function_syscon(9)` or writing `FUNCTION_OF_SYSCON`.

### 2.4 Independent AUDIO identity cross-check

`diagmode_audio_in_start @ 0x006B7688` contains a path that uses value `9` for AUDIO and calls both:

```text
d_ifcon_set_target_function(9)
d_ifcon_set_function_syscon(9)
```

The second call is diagnostic/direct state forcing and is **not** the preferred product route. The first call independently confirms `9` as the intended AUDIO target.

PSESONY also registers IFCON/function-change callbacks, including:

```text
a_psesony_function_switch_cb
event_cbk_function_changed_reg
event_cbk_function_of_ifcon_changed_reg
a_psesony_function_ifcon_changed_cb
```

This supports the interpretation that normal target-function changes flow through Sony callback/state machinery.

## 3. B2-A physical discriminant

Use a known non-AUDIO function: TV, already physically identified by Gate A as `FUNCTION_OF_SYSCON = 0x04`.

Required sequence:

```text
start manually on TV
 -> verify FUNCTION_OF_SYSCON = 0x04
 -> FRANK_OMNI
 -> app / misc
 -> func_switch 9
 -> wait for Sony state machine
 -> visible source/UI becomes AUDIO
 -> verify FUNCTION_OF_SYSCON = 0x09
```

PASS requires **both** the visible Sony transition and the effective registry state.

Forbidden in B2-A:

```text
setreg_rw w ...
d_ifcon_set_function_syscon(...)
synthetic remote input
PARTY start
PCM
```

If `func_switch 9` only changes an internal target and the product visibly remains on TV / effective state remains 4, B2-A does not pass; do not add a second direct-force call in the same run.

## 4. B2-B — native HOME return primitive resolved

The earlier uncertainty about HOME being a function number is closed. HOME is reached through the Sony application/playback return path, not by inventing a `FUNCTION_OF_SYSCON` value.

Relevant native routines:

```text
pb_send_msg_and_resume_home @ 0x00592B64
pb_resume_home_with_param   @ 0x00592BC4
pb_resume_home              @ 0x0059F884
pbk_home_start              @ 0x0061B514
```

Sony HOME application string:

```text
PSESONY
```

Playback application string:

```text
playback
```

`pb_resume_home()` ultimately resumes Sony HOME through:

```text
a_amb_resume_app("PSESONY")
```

## 5. Decisive PARTY HOME-key path

`pb_party_normal_key_proc @ 0x0058213C` has a dedicated native HOME-event branch.

The branch calls:

```text
pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
```

Disassembly at the call site:

```text
0x005822E8  mov  r3,#1
0x005822EC  str  r3,[sp]      ; fifth argument = 1
0x005822F0  mov  r1,#0
0x005822F4  mov  r2,#8        ; HOME-return reason
0x005822F8  mov  r3,#0
0x005822FC  mov  r0,#29       ; PB_MEDIA_AUDIO_PARTY
0x00582300  bl   pb_send_msg_and_resume_home
```

This is the exact Sony behavior invoked by the real HOME control while PARTY owns playback. It is not a synthetic CLI key path.

## 6. `pb_send_msg_and_resume_home` / `pbk_home_start` semantics

`pb_send_msg_and_resume_home()`:

```text
sets home-resume flag
 -> pbk_home_start(media, ..., reason, ..., flags)
 -> updates Sony VFD/application state
```

For the PARTY HOME path:

```text
pbk_home_start(29, 0, 8, 0, 1, 0)
```

Inside `pbk_home_start`, reason 8 with media type 29 reaches a PARTY-specific branch that performs the native PARTY stop/cleanup path before resuming HOME. The routine later resumes:

```text
a_amb_resume_app_with_para("PSESONY", ...)
```

and restores Sony UI state/fade/plane ownership.

Product-level meaning:

```text
active PARTY
 -> native PARTY internal stop/cleanup
 -> playback application relinquishes ownership
 -> PSESONY HOME resumes
```

This matches the accepted AirPlay disconnect policy without needing a HOME function number and without remote-key injection in the production implementation.

## 7. Important distinction: HOME is not necessarily a function change

The visible Sony HOME/XMB application may resume while the underlying selected function remains AUDIO(9).

Therefore B2-B must **not** require `FUNCTION_OF_SYSCON` to change away from 9.

Expected acceptable result:

```text
PARTY UI disappears
Sony HOME/XMB visibly returns
FUNCTION_OF_SYSCON may remain 0x09
```

This is consistent with HOME being an application/UI state layered on the selected source.

## 8. B2-B physical proof strategy — no firmware patch needed

There is no accepted direct CLI hook for `pb_send_msg_and_resume_home`, and none is required merely for proof.

The safest discriminant is to use the Frank's **real physical/remote HOME button** while a zero-PCM PARTY listener is active, because static reverse proves that this exact PARTY key handler calls the desired native routine.

Planned B2-B sequence after B2-A passes:

```text
AUDIO(9)
 -> party_set_sample_rate 1
 -> party_listener_start
 -> native PARTY UI visible, zero PCM
 -> press real HOME button once
 -> PARTY UI disappears
 -> Sony HOME/XMB appears
 -> no crash/reboot/hang
```

Optionally read `FUNCTION_OF_SYSCON` afterward for evidence, but remaining at `0x09` is not failure.

Production implementation will call the native HOME-return primitive/state path directly; the physical HOME button is only a way to validate that primitive on current 0260 without adding a debug firmware hook.

Do not use `send_key` or other synthetic key injection for product behavior.

## 9. Gate B2 split and acceptance discipline

```text
B2-A  native target-function request to AUDIO(9)     STATIC PASS / PHYSICAL NEXT
B2-B  native PARTY cleanup + PSESONY HOME return     STATIC PASS / PHYSICAL AFTER B2-A
```

No PCM belongs in either subgate.

Do not proceed to Gate C until both B2-A and B2-B physically pass.

## 10. Next physical action

Execute **B2-A only**.

If it passes, document the capture and visible transition before executing B2-B.
