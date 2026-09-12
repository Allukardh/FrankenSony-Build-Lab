# Frank raw archive index

This file maps the canonical GitHub project to the preserved raw historical material stored in Google Drive.

## Rule

GitHub `main` is the operational/canonical state. Raw chats, Cherry/DeepSeek material and archived workspaces stay in Drive as historical evidence and continuity backup. They are consulted when a canonical summary is insufficient, when methodology/context matters, or when a future audit needs the original wording/commands.

Do not promote a raw historical conclusion directly. Re-read, verify against the current repository state, and then document the resulting validated conclusion in GitHub.

## ChatGPT conversation archives

Google Drive folder: `Frank AI Bridge/01_ARCHIVE/CONVERSATIONS/ChatGPT/`

Preserved conversation exports:

- `Reversa Frank 03.md` — Drive file ID `1X2o7Qqc7udOQXO9qaRsF3B7fd9v5v6jg`
- `Reversa Frank 04.md` — Drive file ID `1zKITkLPNCJWNkjCTlN8gMvlrakXzOdhf`
- `Reversa Frank 05.md` — Drive file ID `1BlrnPPHUT-Jx4RlWxHAl-lDqHytZpPS0`

Future full-chat exports may be added here as immutable historical snapshots if the platform forces a conversation rollover. Normal continuation should not require them because `docs/CANONICAL_STATE.md` and `docs/worklog/` are updated incrementally.

## Cherry / DeepSeek raw archive

Preserve under `Frank AI Bridge/01_ARCHIVE/CONVERSATIONS/Cherry_DeepSeek/` and `01_ARCHIVE/CHERRY_DATABASE/`.

Important database snapshots:

- `cherrystudio.sqlite` — Drive file ID `1T0PlmsyoZzUljl6qfRV05bHrnEUfdbyE`
- `cherrystudio_snapshot_2026-09-11.sqlite` — Drive file ID `1z0SGG90gCZIXgY5DexgzuP6K5H6t7aCo`

The Frank-related Cherry session recovered from that database has session ID:

```text
ba450eaf-bb63-4878-b41b-eec736737d98
```

Cherry/DeepSeek material is historical evidence, not an active engineering authority.

## Continuity policy

The platform may end a chat before a final handoff can be prepared. To prevent dependence on a last-minute export:

1. `docs/CANONICAL_STATE.md` always records the exact restart point.
2. `docs/worklog/` is updated during the work at meaningful checkpoints, especially before/after physical tests and architecture changes.
3. Detailed reverse evidence is committed beside the relevant code/probe.
4. Full chat exports remain a secondary raw source for nuance and forensic reconstruction.

A new session should first use GitHub. Retrieve a raw chat/SQLite only when the canonical repository points to a missing detail or the user explicitly wants the original historical context.
