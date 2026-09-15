# 2026-09-14 — Gate B1 native PARTY lifecycle physical plan

**Status:** READY FOR PHYSICAL EXECUTION — OMNI ENTRY CORRECTED AFTER ATTEMPT 1  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI firmware  
**Gate:** B1 — native PARTY lifecycle/source stability, zero PCM

## 1. Purpose

Close the first real PARTY runtime discriminant after the OMNI/tree preflight passed.

Target state sequence:

```text
IDLE -> LISTENER -> IDLE
```

The test must also prove that Frank remains on the manually selected AUDIO function throughout:

```text
FUNCTION_OF_SYSCON = 0x09
```

No PCM or data-send command belongs in this gate.

## 2. Preconditions

```text
Frank firmware   M16.R.0260 accepted corrected FRANK_OMNI
TV connected     YES, to observe Sony UI
selected source  AUDIO manually before test
AirPlay/Shairport not involved
PCM payload      NONE
```

Do not use:

```text
party_data_send
party_data_stop
file-backed PCM
Shairport PCM
EffectSound/AudMix injection
```

## 3. CLI navigation facts

Physical preflight proved:

```text
root -> app -> playback -> party
```

Static reverse of the native `cd` handler also proves:

```text
cd /   -> return to root
cd ..  -> parent traversal
```

This allows source checks from the root without ending the PARTY lifecycle.

## 4. OMNI entry rule — mandatory

`omni` is a symmetric toggle:

```text
right5 / boot       --omni--> right0 / FRANK_OMNI
right0 / FRANK_OMNI --omni--> right5 / boot
```

Therefore **never issue `omni` blindly**. Physical attempt 1 proved that a session already in FRANK_OMNI can be accidentally downgraded to boot.

At the CLI root, first run:

```text
whoami
```

Then:

```text
if result == FRANK_OMNI:
    do NOT run omni

if result == boot:
    omni
    whoami
    require FRANK_OMNI
```

If the first `whoami` immediately after authentication hits the known settling quirk, wait a few seconds and retry `whoami`; do not infer the current right from a transient `Invalid command`.

Do not enter the PARTY tree unless `whoami` has physically reported:

```text
FRANK_OMNI
```

## 5. Physical sequence

Start with Frank manually on AUDIO.

At the Sony CLI root, establish/verify FRANK_OMNI using section 4. Then enable temporary diagnostic visibility only for the native registry reads:

```text
log_stop
setreg_rw r FUNCTION_OF_SYSCON
```

Required result:

```text
FUNCTION_OF_SYSCON: 0x09
```

Enter PARTY:

```text
cd app
cd playback
cd party
get_party_state
party_set_sample_rate 1
party_listener_start
```

Do **not** send PCM.

Wait a few seconds for the native asynchronous start path to settle, while observing the TV/UI. Then:

```text
get_party_state
```

Expected:

```text
LISTENER
```

Check source while listener remains active:

```text
cd /
setreg_rw r FUNCTION_OF_SYSCON
```

Required:

```text
FUNCTION_OF_SYSCON: 0x09
```

Return to PARTY and stop:

```text
cd app
cd playback
cd party
party_stop
```

Wait a few seconds for asynchronous stop/cleanup. Then:

```text
get_party_state
```

Expected:

```text
IDLE
```

Final source guard and diagnostic cleanup:

```text
cd /
setreg_rw r FUNCTION_OF_SYSCON
log_stop_fn
```

Required:

```text
FUNCTION_OF_SYSCON: 0x09
```

## 6. UI observation to record

The test remains zero-PCM, but must record physical TV/UI behavior because static reverse proves media type 29 owns a normal Sony PARTY display path.

Record three states:

```text
BEFORE listener start
  normal AUDIO screen / wallpaper / labels

WHILE LISTENER active
  any source/page transition
  PARTY mode identity
  basebar
  empty metadata widgets
  play/pause/icon state
  timebar or other PARTY elements

AFTER party_stop
  whether PARTY widgets disappear cleanly
  whether screen returns to the expected AUDIO presentation
  any stale text/icon/widget
```

If the screen visibly changes, capture a photo if practical.

## 7. PASS criteria

Gate B1 lifecycle passes only if all of the following hold:

```text
current right before PARTY      FRANK_OMNI
initial PARTY state             IDLE
sample-rate config 1            accepted without fault
listener start                  executes without crash/reboot
listener state after settle     LISTENER
source during listener          AUDIO / 0x09
party_stop                      executes cleanly
state after stop/settle         IDLE
source after stop               AUDIO / 0x09
PCM sent                        NO
unexpected source switch        NO
crash/reboot/hang               NO
```

UI behavior is recorded as evidence but is not allowed to hide a lifecycle failure. UI physical acceptance will be classified from the same run.

## 8. Failure rule

If any command causes a crash, reboot, source switch, persistent hang, unexpected lifecycle state, or loss of FRANK_OMNI before PARTY entry:

```text
STOP the sequence
DO NOT send any additional PARTY/data command
preserve the raw serial capture
report the exact TV/UI state
```

Do not improvise recovery commands beyond normal CLI/Frank recovery.

## 9. Physical attempt 1 note

Capture:

```text
saida(20260915-004219)
size    2693
MD5     9914d778bc5f133c65551aa077572119
SHA256  0c7d4fcc3c3fbff85b6eec422d91dfd2e8e33b9c5835d0e003fc5b6fa0504230
```

The live session was already right0/FRANK_OMNI. Running `omni` toggled it down to `boot`; all subsequent PARTY navigation/commands were rejected before handlers were reached. PARTY lifecycle was **NOT EXECUTED**.

Detailed record:

```text
docs/worklog/2026-09-14-gateB1-lifecycle-attempt1-omni-toggle-direction.md
```

## 10. Next step after PASS

Only after this zero-PCM lifecycle closes may Gate B2 proceed to native automatic AUDIO(9) activation / HOME return. First controlled PARTY PCM remains Gate C.
