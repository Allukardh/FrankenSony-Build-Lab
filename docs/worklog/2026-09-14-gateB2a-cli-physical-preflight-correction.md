# 2026-09-14 — Gate B2-A CLI physical preflight correction

**Status:** PHYSICAL CLI PREFLIGHT PASS / SOURCE SWITCH NOT YET EXECUTED  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI  
**Gate:** B2-A — native Sony target-function request to AUDIO(9), zero PCM

## 1. Why this correction exists

The prior static preflight incorrectly placed `func_switch` under:

```text
root -> app -> misc
```

Physical attempt `saida(20260915-022725)` disproved that hierarchy because `Command.app.misc>func_switch 9` returned `Invalid command`.

That result did **not** test or fail the source-switch primitive; the handler was never reached.

The operator also clarified the apparent initial source transition in that capture:

```text
first read  0x09  = CLI session initially entered while Frank was still on AUDIO
second read 0x04  = operator then manually selected TV as requested
```

Thus the valid B2-A starting state was TV / `FUNCTION_OF_SYSCON = 0x04`.

## 2. Final physical CLI hierarchy

New capture:

```text
file    saida(20260915-023433)
size    12654 bytes
MD5     3b5f431c2d6fd8beb8a739f567fe3a8a
SHA256  bf6ce82cec99168bef6320edeced98e57390bf34f358bcca528056a894ce2744
```

Physical sequence:

```text
Command.app.misc>cd /
Command>setreg_rw r FUNCTION_OF_SYSCON
FUNCTION_OF_SYSCON: 0x04
Command>cd psesony
```

The real `psesony` table then displayed:

```text
func_switch(func):      function_switch [type]
```

Therefore the physically proved CLI path is:

```text
root -> psesony -> func_switch
```

with:

```text
primary name  func_switch
alias         func
help          function_switch [type]
```

This corrects and supersedes the earlier `app -> misc` placement.

## 3. Static handler semantics remain unchanged

The command entry still maps to the audited handler:

```text
func_switch
alias    func
handler  0x006CAEB8
```

Handler semantics:

```text
argv[1]
 -> a_atoi()
 -> d_ifcon_set_target_function(value)
 -> return 0
```

Thus `func_switch 9` remains the intended B2-A discriminant. Only the CLI parent table was previously misclassified.

## 4. Current physical state

At the end of `saida(20260915-023433)`:

```text
FUNCTION_OF_SYSCON = 0x04 / TV
Command.psesony>
```

`func_switch 9` has **not yet been executed** in the correct table.

Classification:

```text
TV initial state                         PHYSICAL PASS / 0x04
root -> psesony navigation              PHYSICAL PASS
func_switch entry visible               PHYSICAL PASS
func_switch alias func visible          PHYSICAL PASS
source switch handler executed          NO
B2-A source-transition result           PENDING
PCM                                     NONE
```

## 5. Next discriminant

From the existing `Command.psesony>` prompt:

```text
func_switch 9
```

Then wait for the native Sony state machine and observe the display/TV.

PASS requires both:

```text
visible Sony transition TV -> AUDIO
FUNCTION_OF_SYSCON -> 0x09
```

After waiting:

```text
cd /
setreg_rw r FUNCTION_OF_SYSCON
```

Do not start PARTY, send PCM, write registries, call direct SYSCON forcing or add a second source-change primitive in this run.
