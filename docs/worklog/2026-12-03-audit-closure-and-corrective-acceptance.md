# Retrospective audit closure — corrective acceptance and resumed engineering

2026-12-03. The operator explicitly accepts the audit, confirms the missing historical packages are no longer retained, and authorizes due corrections/changes/implementations followed by continuation. D-028 ends AUDIT HOLD. This is a scoped project decision, not a claim that every prior byte, raw message or runtime state was independently examined.

## Reconciled checkpoint
Before release, main 9172d2ec54b21ae0fedd2c7cb87c757692a1e7bd tree 827b6c596c9dcfe17e14bd6894741350df6d0001. Compared with frozen engineering commit 099f25e63230266be91c89046a733cf64bb3037e: 120 vs 131 blobs, 23 changed paths, all Markdown, zero non-Markdown differences. Net comparison only. Historical audit reports remain immutable. Accepted corrected 0260 SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb remains canonical; no new firmware required. 0258 r3/0259/TEST6.1 exact files and historical raw audio logs unavailable, permanent Drive copy unconfirmed, live-device readback and full independent reconstruction not established. Operator accepts historical limitations; preserve them, do not silently promote to verified. Root service is for isolated trusted network only.

## Corrective disposition and gate criteria
| Item | Action | Evidence required / gate |
|---|---|---|
| 0260 | Preserve | No firmware change without demonstrated regression or distinct feature need |
| Historical OMNI validation | Keep bounded independent result and correct claim | 384-case decision review documented; historical script is not independent whole-parser verification |
| Gate A | Retain scoped physical acceptance | Registered source is evidence, not standalone hardware acknowledgement |
| B1 | Keep observed UI/lifecycle result | Integrated stop must demonstrate lower-resource cleanup, not command return or IDLE alone |
| B2-A | Continue native source selection | Valid software-origin transaction with separate startup/already-active cases, admitted request vs effective completion, failure recovery; UI/VFD/registered source agreement and normal controls |
| B2-B | Complete native HOME teardown | Confirm cleanup and normal source/home controls; failed activation cannot produce delayed takeover |
| Session ownership | Validate before PCM as feasible | Manual choice wins; stale events cannot reclaim source or navigate HOME; no new sender interruption merely by connecting |
| 5.6.3 migration | Separate qualification, pinned source | Target compatibility and dependency security, effective configuration, deterministic decoder output, discovery/session regressions; historical 5.5.1 reference retained |
| Gate C | Controlled native PCM only after B2/ownership readiness | Frame/byte count, channel/byte order, accepted vs consumed, loss/duplication, measured clock/delay, bounded buffer and flush behavior |
| Native processing | Preserve Sony | Physical SOUND EFFECT and speaker distribution, quality against LG C2 reference, no source leakage |
| Master volume and mute | One native authority | Safe startup, no jump, no unintended unmute/double gain, feedback and manual controls |
| Standby and metadata | Preserve native behavior | Continuous playback beyond normal idle interval; normal idle after end; native UI and metadata coherence |
| Final delivery | Regression and reproducibility | Exact artifact identity, documented build, no reuse of rejected firmware, recovery and trusted network boundary |

The approved D-027 initial receiver defaults are no interruption, 60-second session timeout, 10-second activity grace, statistics on during qualification; not implemented in this checkpoint. Neither timeout owns HOME. No auxiliary feeder, fake keys, synthetic standby timer or independent audio gain. No physical test requested, no new product code or build in this closure batch.

## Live continuation
PREPARED: next safe offline dependency remains B2-A native host-origin/source transition completion and failure handling. Existing descriptor/queue and active-player findings retained. Do not repeat rejected standalone routes. No new physical switch until a specific safe discriminant is established; no PCM until B2 and required ownership/cleanup readiness. Receiver qualification can be separately reviewed without changing accepted firmware. Implement corrective requirements in their dependent gates rather than prematurely rewriting working features. Record actual tests and limits at each checkpoint. This closure record supersedes historical hold wording.
