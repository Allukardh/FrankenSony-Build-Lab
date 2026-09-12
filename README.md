# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** this GitHub repository is the authoritative live state of the project. Google Drive is only a delivery/exchange channel for large binaries, firmware images, dumps and temporary bench packages. Old chats, Cherry/DeepSeek material and Drive documents are historical evidence, not current authority unless promoted here after review.

## Start here

1. [`docs/CANONICAL_STATE.md`](docs/CANONICAL_STATE.md) — exact current state, active hypothesis/gate and next action.
2. [`docs/ROADMAP.md`](docs/ROADMAP.md) — ordered workstream after the current gate.
3. [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md) — evidence classes, source precedence and engineering rules.
4. [`docs/airplay/README.md`](docs/airplay/README.md) — AirPlay product requirements and current architecture.
5. [`docs/airplay/HISTORY.md`](docs/airplay/HISTORY.md) — validated chronology from the AirPlay work.
6. [`docs/airplay/DECISIONS.md`](docs/airplay/DECISIONS.md) — decisions and supersessions; prevents dead routes from returning.
7. [`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md) — where code, probes, workflows and reverse notes live.
8. [`docs/legacy/README.md`](docs/legacy/README.md) — quarantine policy for the legacy 0258/0259/0260 work.

## Repository layout

```text
.github/workflows/    reproducible builds and static audit gates
diagnostics/          narrow probes and reverse notes
patches/              source/build patches used by validated AirPlay work
runtime/              historical/bench runtime helpers; not all are product architecture
docs/                 canonical state, roadmap, decisions, history and evidence index
```

## Current project boundary

The repository currently canonizes **AirPlay Classic engineering performed in the ChatGPT-led 03/04/05/current work**, plus Cherry/DeepSeek evidence that was independently useful and reviewed. The historical firmware builds **0258/0259/0260 are not accepted as trusted design work**; 0260 is merely the installed legacy starting state and will be audited/rebuilt later.

## Resume rule for a new chat/session

Do **not** reconstruct the project from old chats first. Read this README and `docs/CANONICAL_STATE.md`, then follow only the evidence links needed for the active gate. When a gate is validated or killed, update the repository before moving on.

## Operational boundary

ChatGPT may proceed autonomously with normal reversible/non-persistent engineering work: reverse engineering, code, builds, CI, documentation, hashes, read-only inspection and narrow non-persistent probes. Explicit operator authorization is required before persistent/destructive changes to the Frank such as firmware flashing, NAND/MTD/UBI writes, soldering/hardware modification, or any action without a clear rollback.
