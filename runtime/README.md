# Runtime artifacts

This directory contains executable/test-era runtime helpers preserved from AirPlay development.

They are **not automatically the current product architecture**.

## Current classification

- `frank-airplay-test5.sh` — historical accepted Classic protocol/runtime stage; useful evidence for TEST5 transport success.
- `frank-airplay-test4.sh` — historical predecessor; preserved for comparison only.
- `frank_airplay_feeder_v4b.c` — EffectSound-era feeder source; **SUPERSEDED for product use**, retained as laboratory/reverse evidence.

For the current product architecture and exact next gate, read:

- `../docs/CANONICAL_STATE.md`
- `../docs/airplay/README.md`
- `../docs/airplay/DECISIONS.md`

New runtime code should not be added here as an unlabeled experiment. A new probe/backend must have a narrow purpose, an evidence note and a corresponding canonical-state update when validated or rejected.

## Retrospective correctness audit (2026-12-03)

Exact TEST5 artifact verified; historical runtime config and EffectSound feeder are not production approved. The archived stdout backend lacks native delay/flush/stop feedback; no measured PCM integrity acceptance. Preserve evidence only. See [audit](../docs/worklog/2026-12-03-audit-omni-and-airplay-signal-integrity.md). Engineering AUDIT HOLD remains active.
