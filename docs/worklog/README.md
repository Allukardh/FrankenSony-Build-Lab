# Frank engineering worklog

Purpose: incremental continuity checkpoints so project state is never dependent on reaching the end of a ChatGPT conversation.

## Rules

- Update during work, not only at chat rollover.
- Record meaningful gates, contradictions, architecture changes, physical tests, important build artifacts/hashes, and the exact next action.
- Keep entries concise; detailed reverse belongs beside the relevant source/probe.
- `docs/CANONICAL_STATE.md` remains the compact restart point and should reference the current worklog entry when useful.
- A worklog entry is not automatically canonical truth; its classifications still follow `docs/GOVERNANCE.md`.

## Naming

Use dated files such as:

```text
YYYY-MM-DD.md
```

If one date becomes very large, split by a descriptive suffix, e.g. `2026-09-12-airplay-xif.md`.
