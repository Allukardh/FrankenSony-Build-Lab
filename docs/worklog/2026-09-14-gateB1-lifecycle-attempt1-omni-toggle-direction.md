# 2026-09-14 — Gate B1 lifecycle attempt 1: OMNI toggle direction

**Status:** PHYSICAL ATTEMPT / PARTY NOT EXECUTED  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI firmware  
**Gate:** B1 — native PARTY lifecycle/source stability, zero PCM

## 1. Capture

```text
file    saida(20260915-004219)
size    2693 bytes
MD5     9914d778bc5f133c65551aa077572119
SHA256  0c7d4fcc3c3fbff85b6eec422d91dfd2e8e33b9c5835d0e003fc5b6fa0504230
```

## 2. Relevant physical output

The capture begins with the full right0-visible root table (`app`, `mw`, `mmw`, `drv`, etc.), consistent with the CLI session already being in FRANK_OMNI from the prior preflight.

Then:

```text
Command>omni
Access right change successful!

Command>whoami
boot
```

This physically proves that this `omni` invocation toggled **down**:

```text
right0 / FRANK_OMNI --omni--> right5 / boot
```

The source guard still passed:

```text
Command>setreg_rw r FUNCTION_OF_SYSCON
FUNCTION_OF_SYSCON: 0x09
```

After the downgrade, the expected right0 tree was no longer available:

```text
Command>cd app
Invalid directory

Command>cd playback
Invalid directory

Command>cd party
Invalid directory

Command>get_party_state
Invalid command

Command>party_set_sample_rate 1
Invalid command

Command>party_listener_start
Invalid command
```

The operator stopped at the invalid commands and did not continue.

## 3. Classification

```text
Frank source AUDIO(9)                 PHYSICAL PASS
OMNI toggle command                   PHYSICAL PASS
resulting right                       boot / right5
PARTY directory reached               NO
PARTY sample rate changed             NO
PARTY listener started                NO
PARTY lifecycle executed              NO
PCM sent                              NO
unexpected PARTY side effect          NONE OBSERVED
Gate B1 lifecycle result              NOT EXECUTED
```

This is **not** a PARTY failure and **not** an OMNI firmware defect. It is an operator-state ambiguity caused by `omni` being a symmetric toggle: the previous plan assumed a fresh right5 login, while the live CLI session was already right0.

## 4. Corrected invariant for all future OMNI-assisted tests

Never issue `omni` blindly.

Always establish current right first:

```text
whoami
```

Then:

```text
if whoami == FRANK_OMNI:
    DO NOT run omni

if whoami == boot:
    run omni
    run whoami again
    require FRANK_OMNI before proceeding
```

If an immediate first `whoami` after authentication hits the known settling quirk, wait a few seconds and repeat `whoami`; do not infer the current right from a failed first read.

## 5. Corrected Gate B1 entry sequence

With Frank manually on AUDIO:

```text
whoami
```

Proceed only after the prompt physically reports:

```text
FRANK_OMNI
```

If it reports `boot`, elevate once with `omni`, then verify `whoami -> FRANK_OMNI`.

Only then:

```text
log_stop
setreg_rw r FUNCTION_OF_SYSCON
cd app
cd playback
cd party
get_party_state
party_set_sample_rate 1
party_listener_start
```

No PARTY/data command is authorized while `whoami` reports `boot`.

## 6. Gate status

```text
Gate B1 CLI-tree preflight   PHYSICAL PASS / CLOSED
Gate B1 lifecycle            ACTIVE / NOT YET EXECUTED
Gate B2                      PENDING
Gate C                       BLOCKED
```
