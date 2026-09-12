# Frank raw archive index

This file maps the canonical GitHub project to the preserved raw historical material stored in Google Drive.

## Rule

GitHub `main` is the operational/canonical state. Raw chats, Cherry/DeepSeek material and archived workspaces stay in Drive as historical evidence and continuity backup. They are consulted when a canonical summary is insufficient, when methodology/context matters, or when a future audit needs the original wording/commands.

Do not promote a raw historical conclusion directly. Re-read, verify against the current repository state, and then document the resulting validated conclusion in GitHub.

## Drive root / exchange

Frank root folder ID:

```text
1hFz4gZWiFizj-qoQZITY3H0sZVI5k-4P
```

Current exchange folders:

```text
00_TRANSFER   1d2cpjjBvKBvQcR6ujuwWVc5paUTMW5Zn
TO_CHATGPT    1eYxW3UJw7FXqqxL9wudVYClDtoOY3QVt
FROM_CHATGPT  1ZzvscXnPJH7--n28bs9WgkJgTrj164-x
```

Use `TO_CHATGPT` for user/device material handed to ChatGPT and `FROM_CHATGPT` for temporary built packages handed back to the operator. Once a temporary artifact becomes historical rather than operational, move/classify it under archive/bench rather than treating Transfer as permanent storage.

## ChatGPT conversation archives

Google Drive folder: `Frank AI Bridge/01_ARCHIVE/CONVERSATIONS/ChatGPT/`

Preserved conversation exports:

- `Reversa Frank 03.md` — Drive file ID `1X2o7Qqc7udOQXO9qaRsF3B7fd9v5v6jg`
- `Reversa Frank 04.md` — Drive file ID `1zKITkLPNCJWNkjCTlN8gMvlrakXzOdhf`
- `Reversa Frank 05.md` — Drive file ID `1BlrnPPHUT-Jx4RlWxHAl-lDqHytZpPS0`
- `Reversa Frank 06.md` — Drive file ID `1fwjJ3Oya2gFsPw-Sq-fmfz279NI07LuS`

`Reversa Frank 06.md` ends with the reviewed pivot from the legacy-unaudited M16.R.0260 runtime to a clean official-M16.R.0257-derived baseline carrying only persistent direct-root telnet. That pivot has been promoted into `docs/worklog/2026-09-12-clean-baseline-pivot.md`; the raw chat remains secondary evidence, not authority.

Future full-chat exports may be added here as immutable historical snapshots if the platform forces a conversation rollover. Normal continuation should not require them because `docs/CANONICAL_STATE.md` and `docs/worklog/` are updated incrementally.

## Cherry / DeepSeek raw archive

The original Cherry workspace is preserved intact under:

```text
Frank AI Bridge/01_ARCHIVE/LEGACY_WORKSPACE/CHERRY_LIVE/
```

This keeps its historical session folders, `Data/`, `Agents/` and other internal layout available for forensic reconstruction without pretending it remains an active workspace.

Important database copies:

- live historical `CHERRY_LIVE/Data/cherrystudio.sqlite` — Drive file ID `1T0PlmsyoZzUljl6qfRV05bHrnEUfdbyE`
- immutable snapshot `01_ARCHIVE/CHERRY_DATABASE/SNAPSHOTS/cherrystudio_snapshot_2026-09-11.sqlite` — Drive file ID `1z0SGG90gCZIXgY5DexgzuP6K5H6t7aCo`

The Frank-related Cherry session recovered from that database has session ID:

```text
ba450eaf-bb63-4878-b41b-eec736737d98
```

`01_ARCHIVE/CONVERSATIONS/Cherry_DeepSeek/` is reserved for any future human-readable exports extracted from that raw database. Cherry/DeepSeek material is historical evidence, not an active engineering authority.

## Continuity policy

The platform may end a chat before a final handoff can be prepared. To prevent dependence on a last-minute export:

1. `docs/CANONICAL_STATE.md` always records the exact restart point.
2. `docs/worklog/` is updated during the work at meaningful checkpoints, especially before/after physical tests and architecture changes.
3. Detailed reverse evidence is committed beside the relevant code/probe.
4. Full chat exports remain a secondary raw source for nuance and forensic reconstruction.

A new session should first use GitHub. Retrieve a raw chat/SQLite only when the canonical repository points to a missing detail, when historical methodology/context matters, or when the user explicitly wants the original source.
