# 2026-09-14 — Gate B2 AUDIO activation: target-only physical fail, SW20 next

**Status:** `func_switch 9` TARGET-ONLY = PHYSICAL FAIL / ROUTE CLOSED; `func_sw20_input_switch 5` = STATIC PASS / PHYSICAL NEXT  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI  
**Gate:** B2-A — native automatic transition to AUDIO(9), zero PCM

## 1. Physical evidence and correction history

Two captures are relevant:

```text
saida(20260915-022725)
size    2091
MD5     70ce56771f57e96f5174f7528fd69fee
SHA256  38eea32302065c28ee309f8acaf3204459d9e00513a657f0ad9b3ad362d6a7d5

saida(20260915-023433)
size    12654
MD5     3b5f431c2d6fd8beb8a739f567fe3a8a
SHA256  bf6ce82cec99168bef6320edeced98e57390bf34f358bcca528056a894ce2744
```

The first `0x09` observed in `022725` was operator context only: the CLI session was opened while Frank was still on AUDIO. The operator then manually switched to TV and re-read:

```text
FUNCTION_OF_SYSCON = 0x04
```

That is the valid B2-A starting state.

The first attempted path `app -> misc -> func_switch 9` returned `Invalid command`. This did **not** test the source-switch handler; `func_switch` is not in `app.misc`.

Capture `023433` physically proved the correct command tree:

```text
root -> psesony
```

and the real Frank help table contains both:

```text
func_switch(func):      function_switch [type]
func_sw20_input_switch: func_sw20_input_switch [InputFunction]
```

## 2. `func_switch 9` physical result

After reaching the correct `Command.psesony>` table, the operator executed:

```text
func_switch 9
```

Observed result:

```text
command returned silently
TV UI/source did not change to AUDIO
subsequent read:
FUNCTION_OF_SYSCON: 0x04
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

Do not repeat it and do not supplement it with direct `FUNCTION_OF_SYSCON` writes or `d_ifcon_set_function_syscon(9)`.

## 3. Why the target-only hypothesis failed cleanly

Static reverse of the CLI handler remains correct:

```text
func_switch
 -> a_atoi(argv[1])
 -> d_ifcon_set_target_function(value)
```

`d_ifcon_set_target_function()` writes IFCON Resource Manager target resource `0x116`; it does not itself perform the playback/input transition.

The physical result proves that on this platform the target request alone is insufficient to advance the effective function from TV(4) to AUDIO(9).

## 4. Native Function Switch 2.0 path

A stronger Sony-native path is present in the same `psesony` CLI table:

```text
func_sw20_input_switch [InputFunction]
handler: _playback_cli_func_sw20_input_switch @ 0x0058F2F8
access: 2
```

The handler performs model/input validation and then calls:

```text
func_sw20_input_start(InputFunction)
    @ 0x0061FEE8
```

`func_sw20_input_start()` does substantially more than the target-only setter:

```text
pb_set_playback_status(5)
construct native input/play-target parameters
pb_sema_lock(...)
pb_hm_play_target_msg_proc(...)
pb_sema_unlock(...)
```

This is a native Sony playback/input transition path rather than a bare target-function resource write.

## 5. Decoded InputFunction -> FunctionStatus mapping

`pbk_input_switch @ 0x0057EAFC` uses the internal mapping table at:

```text
base 0x010AC2CC
mapping words at base + 0xA4
```

Decoded values:

```text
InputFunction 0 -> FunctionStatus 4  = TV
InputFunction 1 -> FunctionStatus 0  = invalid/reserved
InputFunction 2 -> FunctionStatus 6  = HDMI1
InputFunction 3 -> FunctionStatus 7  = HDMI2
InputFunction 4 -> FunctionStatus 0  = invalid/reserved
InputFunction 5 -> FunctionStatus 9  = AUDIO
```

Thus the correct AUDIO argument for the SW20 input-switch path is:

```text
func_sw20_input_switch 5
```

not `func_sw20_input_switch 9`.

The model-validation branches accept `InputFunction 5` on both relevant BDV6G model families checked by this handler.

## 6. Physical CLI path already proved

Capture `023433` physically shows:

```text
Command>cd psesony
...
func_sw20_input_switch: func_sw20_input_switch [InputFunction]
Command.psesony>
```

Therefore no further CLI-tree preflight is needed.

## 7. Next B2-A physical discriminant

Start from TV and confirm:

```text
FUNCTION_OF_SYSCON = 0x04
```

Then, from:

```text
Command.psesony>
```

execute exactly once:

```text
func_sw20_input_switch 5
```

PASS requires both:

```text
visible Sony source/UI transition TV -> AUDIO
FUNCTION_OF_SYSCON -> 0x09
```

If either is absent, stop. Do not chain a second switch primitive in the same run.

Forbidden remains:

```text
setreg_rw w ...
d_ifcon_set_function_syscon(...)
synthetic key injection
PARTY start
PCM
```

## 8. Gate B2-B remains separate

The HOME side remains independently resolved statically through Sony playback return:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

B2-B is not executed until B2-A closes.
