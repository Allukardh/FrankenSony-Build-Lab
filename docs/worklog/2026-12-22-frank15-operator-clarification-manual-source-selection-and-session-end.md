# Frank 15 — operator clarification: manual source selection is native; session-end rule

2026-12-22 (operator clarification, recorded by the continuation agent). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. This block records an operator product decision; it changes no firmware, no CI and authorizes no physical action.

## Operator statement (verbatim, translated)

On the Frank, the native way to change output is always pressing the FUNCTION key on the remote to choose the desired output manually. The only output that is selected automatically is **TV**, through **HDMI-CEC**: any change on the LG makes the Frank switch to TV. Therefore AirPlay would never select AUDIO natively — natively that does not exist. The operator considers the search concluded: no such native automatic path exists, and the operator does not want to interfere with or modify the Frank's behaviour. AirPlay is to be activated after selecting AUDIO manually. The project goal remains to add technology while keeping the Frank's originality.

## What it establishes

1. **Device-level corroboration of the static exhaustion.** The only external driver of the function/source transaction is the IFCON (syscon) command path — the same conclusion the static work reached (single funnel; `DetectFunctionCommandWithFactor` the only externally driven writer; host HDMI status forwarder statically dead under the model-H predicate). The absence found in the binaries is a design property, not a failed search.
2. **Product policy change.** Automatic AUDIO acquisition is withdrawn as a requirement. `D-013` is superseded; the corresponding row of the `D-016` matrix no longer applies; the user selects AUDIO manually exactly as for any other source.
3. **Gate B2-A** (automatic real AUDIO source activation) is **closed by policy, not by test**. Its investigation record (A01–A10 routes, all 16 routes, the funnel) is retained as historical evidence under D-030; no acquisition route is required by the product, and the constructive alternative (editing a stock service) is moot because no source change is to be made at all.
4. **What remains for AirPlay Classic** is unchanged in substance except that the acquisition dependency is gone:
   - **B2-B** — native teardown so the device stays normal after a session (CLI `party_stop` is known to leave the `playback` app paused with the `NOT.USE`/HOME-blocked limbo);
   - **Gate C** — first controlled PARTY LPCM 44.1 kHz / 16-bit stereo, SOUND EFFECT, master volume, flush, no stale audio;
   - integration with Shairport 5.6.3 plus native PARTY UI/metadata (B1 already physically accepted) and volume mapping (D-026);
   - M16.R.0261.

## Session-end rule (operator confirmed 2026-12-22)

Accepted behaviour matrix, consistent with D-016/D-025/D-027:

| Event | Behaviour |
|---|---|
| iPhone sends TEARDOWN (clean disconnect) | native PARTY cleanup + HOME (PSESONY) immediately |
| iPhone pauses | session stays alive, remains on AUDIO, **no HOME** — `active_state_timeout` (10 s) never triggers HOME |
| iPhone loses the network / powers off (abrupt loss) | the session expires by Shairport `session_timeout` (60 s); **only then** cleanup + HOME |
| user changes source/HOME during a session | user wins; no late HOME afterwards |
| iPhone reconnects within the 60 s window | the new session takes over the AUDIO already active — no HOME, no FUNCTION press |

Notes that keep the rule honest:
- The "grace" is not a FrankenSony timer: it is Shairport's own `session_timeout` (accepted default, D-027). `active_state_timeout` must never be read as session end (D-025).
- After a HOME caused by a real session end, the next AirPlay use requires a manual `FUNCTION → AUDIO` selection — the native behaviour accepted today.
- `session_timeout=60` / `active_state_timeout=10` remain the accepted defaults; any change requires measured ordinary-use evidence, not before.

## Status

Operator clarification accepted; recorded here and in `airplay/DECISIONS.md`, `CANONICAL_STATE.md`, `ROADMAP.md`, the live cursor and the permanent log. No firmware, CI, physical action or PCM; 0260 intact, 0261 reserved; B2-B OPEN, Gate C BLOCKED.
