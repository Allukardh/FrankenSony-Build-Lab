# A01 — passive ordinary-use source-trigger observation (plan)

**Status: OFFLINE PLAN / NOT AUTHORIZED / NOT EXECUTED.** Proposed evidence collection only. It is not a command to run now, not a new gate, not a firmware artifact and not a reopening of any closed route. B2-A/B2-B remain OPEN; Gate C remains BLOCKED; accepted M16.R.0260 unchanged; 0261 reserved. Every phase below is ordinary operator use; separate explicit authorization and the read-only preflight are required before any observation.

## 1. Question and why it is now the discriminant

A01 asks whether a **legitimate software-origin admission path** exists that could carry a real AirPlay activation into the native source change. Every bounded software-origin family inspected so far without finding one is already recorded: 21 direct host app-change producers (eight groups), the 10 parameterized and the six source-adjacent plain resume producers, the parameterized resume tag writer/accessor, factor/command/state/NFC receive predicates, the CEC callback family, the BT/A2DP callback and playback consumer, NFC type91 and its original producer, the Gracenote device-origin startup, XMB-close reconciliation, special-data/audio configuration, the 67-entry common admission dispatch and the loader/PRML/scripting surface.

One concrete anomaly remains unexplained by any mapped host path: the operator observed Frank **automatically selecting TV** when an LG OLED C2 is powered on (suspected HDMI-CEC). The obvious host forwarder for that is statically bypassed in the accepted image — HDMI connection event67 → ACFG audio group17 → the model-H predicate `sys_cus_is_bdv_ifcon_model_H` returns a constant zero, so the `a_psesony_hdmi_cb` call on that scoped path is never reached. Either another host path exists, or the transition is not host-originated at all.

That gives a clean two-way discriminant for ordinary use:

```text
(a) host software-origin request   -> an origin exists that A01 might legitimately reuse
(b) IFCON/syscon-originated command acknowledged by host -> supports the "host only acknowledges" model
```

Case (b) is evidence toward, not proof of, the D-030 constructive threshold (a suitable existing interface absent). Case (a) is a new lead to reverse. The same comparison is run for authentic BT and for manual AUDIO so the three are not conflated; manual AUDIO is the control that must reproduce the known complete transition.

## 2. What this observation can and cannot establish

Can: the externally visible pairing of source trigger, screen/UI presentation, front-panel/VFD presentation and the read-only `FUNCTION_OF_SYSCON` value, in ordinary use, with ordering and timing recorded.

Cannot: internal notification order; whether a FunctionFactor or FunctionCommand arrived; whether a specific callback ran; absence of a trigger unless observation capability is itself qualified; anything about which lower resource or application completed. A visible transition is not evidence of internal ordering, and a missing visible transition is not evidence that no internal event occurred.

## 3. Hard constraints

- No experimental setter of any kind: no `func_switch`, no `func_sw20_input_switch 5`, no `d_ifcon_set_function_syscon`, no diagnosis-mode entry. A07/A08 are closed and stay closed.
- No synthetic key, no remote-code injection, no raw RM/IOCTL call, no direct state write, no borrowed identity.
- No PARTY start, no PCM, no sample-rate change, no Gate C preparation.
- No `log_stop` / `log_stop_fn` / `d_diag_printf` enablement in these phases; enabling diagnostic output is a separate, separately authorized decision.
- No new daemon, no installation, no upload, no boot-config change, no `/proc/PID/mem`, `/dev/mem`, `/proc/kcore` or ptrace. Closed Gate A proc-mem evidence stays closed.
- Only the already-established maintenance access, read-only, plus the established registry read syntax `setreg_rw r FUNCTION_OF_SYSCON`.
- Start from a known normal source/UI, never from PARTY; if `NOT.USE` or blocked HOME appears, stop and leave recovery to the operator.

## 4. Preflight (read-only, before any phase)

| Check | Read-only record | Stop / inconclusive if |
|---|---|---|
| F.1 Firmware identity | accepted package provenance and running `bdpprog` identity (size 25946932, sha256 `2ce4ba87…`; practical md5 `4bfd85b7…` as accidental-mismatch discriminator) | identity not established or mismatched |
| F.2 Boot token | `/proc/sys/kernel/random/boot_id`, `/proc/uptime` | unavailable or unstable — do not invent an alternative token |
| F.3 Baseline state | current screen/UI text, VFD text, `FUNCTION_OF_SYSCON` value, whether any PARTY/listener is active | abnormal baseline, PARTY active, or unknown source |
| F.4 Capture channel | one existing maintenance shell, raw transcript with command/output boundaries, monotonic host timestamps per observation | mixed shell/CLI sessions or lossy capture |

F.3 must be repeated immediately before each phase and immediately after it. The value of `FUNCTION_OF_SYSCON` is a read of the native registry, not a fresh hardware query; it is an observation of committed state, not of an in-flight transaction.

## 5. Phases — ordinary operator use, read-only observation

Each phase: operator performs the ordinary action; the collector only records. Nothing in this plan changes a source.

| Phase | Ordinary action (operator) | Recorded at each observation point |
|---|---|---|
| O0 | none — baseline | UI, VFD, `FUNCTION_OF_SYSCON`, normal controls, boot token |
| O1 | power on the LG C2 as usual (suspected CEC) | UI, VFD, `FUNCTION_OF_SYSCON` before, during and after; whether the change was observed with no host-originated action |
| O2 | manual AUDIO selection using the ordinary control the operator already uses | same four fields — this is the control case and must reproduce the known complete transition |
| O3 | ordinary BT action, only if feasible without changing configuration (e.g. connecting the phone as usual) | same four fields; if BT is not in daily use, record "not performed" rather than preparing the device |
| O4 | return to the ordinary baseline state | same four fields, controls normal |

Observations are recorded per event with host monotonic timestamps, not assigned afterwards from memory. No timer, no automatic retry, no polling loop.

## 6. Interpretation matrix

| Observation | Scoped disposition |
|---|---|
| O2 (manual AUDIO) fails to reproduce the known transition | observation capability not qualified — suspensive; no conclusion about O1/O3 |
| O1 produces a complete TV transition with no corresponding host-originated action in the qualified observation | consistent with IFCON/syscon-originated command acknowledged by the host; corroborates the "host acknowledges" model; does **not** by itself prove absence of a host path |
| O1 with new evidence of a host action, or a repeatable software-origin candidate elsewhere | new A01 lead — reverse that specific path before any further observation |
| O3 shows a host-side preparation/request clearly preceding source change | new A01 lead; static follow-up, not a route promotion |
| O3 not performed or BT not in daily use | recorded as not performed; no negative claim |
| Abnormal controls, `NOT.USE`, blocked HOME, crash, hang, or any unexpected source change | stop; preserve transcript; operator decides recovery; no retry |
| Any phase deviates from ordinary use, or a tool is used as a setter | invalid for this plan; discard and report |

## 7. Record keeping

Record: exact capture order, host monotonic intervals, device boot identifier, raw transcripts with statuses, independently observed UI/VFD/source context, every error or omitted field. Keep original artifacts locally and publish only the sanitized minimal evidence — no proprietary binaries, no credential data, no unnecessary full process/network lists, no raw private identifiers. Raw captures are evidence, never executable input.

## 8. Limits and non-goals

This plan does not establish an A01/A02 acquisition interface, an automatic HOME, current-generation ownership, callback drain, independent all-resource release, or PCM safety. It resolves one narrow question about the origin of an authentic source trigger. B03 staged holds (P0/P1) are unchanged and independent. All 16 routes, D-001–033, manual precedence and Gate C blocking remain exactly as recorded; no stock edit is authorized by this plan.
