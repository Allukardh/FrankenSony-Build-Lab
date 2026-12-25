# B2-B physical test card — native stop via the on-screen stop item (0260, no new firmware)

**Status: PROPOSED — needs operator authorization. Nothing below has been executed.**

This is the one B2-B test possible with the installed accepted M16.R.0260, without
building the 0261 payload. It exercises the native state-0 stop that D-034 will
call (`pbk_party_stop(0)` → playback message 16 → `pb_party_stop` →
`pb_send_msg_and_resume_home` → cleanup + HOME), reached through the on-screen
stop item (`pb_osc_item_stop_select`, guarded by `cmp r3,#0x1d` = media 29).

## Preflight — read-only (B03 P0 style)

| check | command | expected |
|---|---|---|
| firmware identity | `md5sum /usr/local/bin/bdpprog` | `4bfd85b7f649baa80e530af4610bac76` (accepted 0260 running file) |
| boot token | `cat /proc/sys/kernel/random/boot_id` | valid UUID |
| uptime | `cat /proc/uptime` | coherent |
| proc visibility | `ls /proc \| head`; `cat /proc/<bdpprog pid>/stat` | numeric entries readable |
| source state | `setreg_rw r FUNCTION_OF_SYSCON` | `0x09` (AUDIO chosen manually) |

Stop if identity mismatches or the baseline is not AUDIO.

## Test sequence (zero PCM)

1. Operator: FUNCTION → **AUDIO** (manual, native).
2. `setreg_rw r FUNCTION_OF_SYSCON` → record (expect `0x09`).
3. `cd app` ; `cd playback` ; `cd party`
4. `party_set_sample_rate 1`
5. `party_listener_start` → Sony PARTY UI appears (B1 behaviour).
6. `get_party_state` → record (may be silent — `c_dbg_stmt` is filtered).
7. **Native stop via the screen**: open the on-screen menu in AUDIO during
   playback and select the stop item (the same item the UI offers for the
   running media; for media 29 it calls `pbk_party_stop(0)`).
8. Record, after the stop:
   - screen/UI: HOME/XMB returned? PARTY UI gone?
   - front-panel VFD
   - `setreg_rw r FUNCTION_OF_SYSCON` (expect still `0x09`)
   - HOME and FUNCTION keys behave normally? any `NOT.USE`?
   - `get_party_state`

## PASS / FAIL

PASS (scoped, B2-B evidence): PARTY UI gone **and** HOME/controls normal, no
`NOT.USE`, source still 0x09 — i.e. the native state-0 stop cleaned up and
resumed HOME natively.

INCONCLUSIVE: the on-screen stop item is not reachable in this UI state (record
it; do not substitute the CLI).

Do **not** use CLI `party_stop` as a substitute (that is message 22 →
`pb_party_stop_internal` → the known `NOT.USE`/HOME-blocked limbo).

## Emergency exit if an abnormal state appears

Stop, record, and leave the device to the operator. Do not repeat `party_stop`.
The previously observed recovery from the limbo was `func_sw20_input_switch 5`
(closed as a source-switch route; recovery use only, do not repeat as a test).

## What is NOT tested today

- `party_stop_native` — the D-034 command; needs the 0261 payload (not built).
- Pause/teardown timing matrix (needs the backend running).
- PCM (Gate C, blocked).
