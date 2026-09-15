# 2026-09-14 — Gate B2 AUDIO activation: target-only and SW20 source-switch routes closed

**Status:** `func_switch 9` = PHYSICAL FAIL / CLOSED; `func_sw20_input_switch 5` = PHYSICAL FAIL AS SOURCE SWITCH / CLOSED  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI  
**Gate:** B2-A — native automatic transition to AUDIO(9), zero PCM

## 1. Evidence set

```text
saida(20260915-022725)
size    2091
MD5     70ce56771f57e96f5174f7528fd69fee
SHA256  38eea32302065c28ee309f8acaf3204459d9e00513a657f0ad9b3ad362d6a7d5

saida(20260915-023433)
size    12654
MD5     3b5f431c2d6fd8beb8a739f567fe3a8a
SHA256  bf6ce82cec99168bef6320edeced98e57390bf34f358bcca528056a894ce2744

saida(20260915-025056)
size    679
MD5     cc9ead8776d785dc3f9e4c6db100f895
SHA256  5ac7b079ec4da7e5eed8c2568891bae2008293819f7b1929c8f093393ba3913d
```

The first `0x09` observed in `022725` was operator context only: the CLI session was opened while Frank was still on AUDIO. The operator then manually switched to TV and re-read:

```text
FUNCTION_OF_SYSCON = 0x04
```

That is the valid B2-A starting state.

## 2. CLI hierarchy correction

The first attempted path:

```text
app -> misc -> func_switch 9
```

returned `Invalid command`; this did not test the handler.

Capture `023433` physically proved the correct table:

```text
root -> psesony
```

with:

```text
func_switch(func):      function_switch [type]
func_sw20_input_switch: func_sw20_input_switch [InputFunction]
```

## 3. Route 1 — `func_switch 9`

Static handler semantics:

```text
func_switch
 -> a_atoi(argv[1])
 -> d_ifcon_set_target_function(value)
```

Physical result from TV:

```text
FUNCTION_OF_SYSCON before     0x04 / TV
func_switch 9                 accepted silently
visible source/UI             remained TV
FUNCTION_OF_SYSCON after      0x04 / TV
```

Therefore:

```text
d_ifcon_set_target_function(9) alone
    != complete Sony source transition on Frank
```

Classification:

```text
func_switch 9 / TARGET_FUNCTION-only route    PHYSICAL FAIL / CLOSED
```

Do not retry it and do not supplement it with direct `FUNCTION_OF_SYSCON` writes or `d_ifcon_set_function_syscon(9)`.

## 4. Route 2 — Function Switch 2.0

The stronger Sony playback/input path is:

```text
func_sw20_input_switch [InputFunction]
handler: _playback_cli_func_sw20_input_switch @ 0x0058F2F8
```

It validates the input and calls:

```text
func_sw20_input_start(InputFunction) @ 0x0061FEE8
```

Static path:

```text
pb_set_playback_status(5)
construct native input/play-target parameters
pb_sema_lock(...)
pb_hm_play_target_msg_proc(...)
pb_sema_unlock(...)
```

Decoded mapping from the Sony input table:

```text
InputFunction 0 -> FunctionStatus 4 = TV
InputFunction 1 -> invalid/reserved
InputFunction 2 -> FunctionStatus 6 = HDMI1
InputFunction 3 -> FunctionStatus 7 = HDMI2
InputFunction 4 -> invalid/reserved
InputFunction 5 -> FunctionStatus 9 = AUDIO
```

Thus `5` was the correct AUDIO argument for the SW20 **playback/input** path.

## 5. SW20 physical result — playback/UI yes, real source no

The operator executed exactly:

```text
Command.psesony>func_sw20_input_switch 5
```

and then read:

```text
FUNCTION_OF_SYSCON: 0x04
```

Physical observation:

```text
TV screen changed to an AUDIO presentation
front-panel display continued to show TV
FUNCTION_OF_SYSCON remained 0x04
```

Therefore SW20 did not perform a real TV -> AUDIO system-function transition.

Classification:

```text
func_sw20_input_switch 5
  native AudioIn/playback/UI transition      PHYSICAL PASS
  system FunctionStatus TV -> AUDIO           FAIL
  VFD selected source TV -> AUDIO             FAIL
  source-switch primitive                     PHYSICAL FAIL / CLOSED
```

This route must not be promoted as the AirPlay source-switch primitive.

## 6. Important side observation — SW20 cleared an abnormal post-PARTY application state

Before the SW20 command, the operator reported:

```text
HOME did not return to HOME/XMB
FUNCTION could cycle inputs
NOT.USE appeared during the abnormal state
```

After `func_sw20_input_switch 5`:

```text
FUNCTION behavior normalized
NOT.USE disappeared
HOME worked again
```

Fresh static reverse explains the likely cause: the B1 laboratory `party_stop` path closes internal PARTY state and UI but ends with:

```text
a_amb_pause_app("playback")
```

without resuming `PSESONY`/HOME.

`func_sw20_input_start()` re-enters a normal Sony AudioIn playback path via `pb_hm_play_target_msg_proc()`, so it plausibly re-synchronized playback/UI/key ownership while leaving the actual source at TV.

This interpretation is strongly supported but should not be confused with proof of a specific hidden ownership flag.

Detailed record:

```text
docs/worklog/2026-09-14-party-stop-playback-limbo-and-b2-source-control.md
```

## 7. Consequence for B1 and product teardown

B1 remains CLOSED for the internal PARTY lifecycle:

```text
IDLE -> LISTENER -> IDLE
```

However, CLI `party_stop` is **not** accepted as a complete product disconnect/HOME-return primitive.

The production path remains the native PARTY HOME sequence:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

## 8. Next B2-A reverse target

No further physical B2-A command should be issued yet.

The next task is to resolve the real Sony IFCON function-change transaction, including:

```text
pb_funcSwitch_init
pb_funcSwitch_cmd_ifcon_cb
pb_funcSwitch_type_ifcon_cb
pb_func_trans_refresh_proc
info_function_of_syscon_set
info_function_of_syscon_with_factor_set
info_function_cmd_reply_set

a_psesony_function_switch_cb
a_psesony_function_ifcon_changed_cb
a_psesony_function_cmd_changed_cb

d_ifcon_get_function_cmd_directly
d_ifcon_reply_function_cmd
d_ifcon_set_function_syscon
```

Relevant CLI/protocol concepts include:

```text
func_type
func_menu
func_menu_status
funcCmdReply
```

Working hypothesis: a normal FUNCTION change is an IFCON command/reply/state-machine transaction, not a single numeric setter.

Do not issue a new physical source-switch probe until static reverse produces a new, independent discriminant.

## 9. B2-B remains separate

The HOME side remains statically resolved through Sony's native playback return:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

B2-B physical validation remains pending.
