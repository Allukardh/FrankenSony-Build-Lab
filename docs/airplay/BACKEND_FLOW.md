# AirPlay backend — session flow and the teardown transit

Derived from `BACKEND_CONTRACT.md`, `B2B_TEARDOWN_MAP.md`, the 2026-12-22 operator clarification and the 0260 CLI inventory. Static design document; no code yet, no gate change.

## 1. Precondition (not the backend's job)

The user selects **AUDIO** manually with the FUNCTION key (native behaviour accepted 2026-12-22). The backend never changes the source.

## 2. Session state machine

```text
IDLE
  | AirPlay playback activation (real session, not mere discovery)
  v
ARMED ── party_set_sample_rate 1 (44.1 kHz) ──> party_listener_start ──> PARTY UI appears
  |
  v
ACTIVE ── party_data_send <count> <file>  (PCM; Gate C blocked)
  |   │
  |   ├─ pause           -> stop feeding data only; stay on AUDIO; no HOME
  |   ├─ seek/track gap  -> keep session; no HOME
  |   └─ metadata change -> party_set_title/artist/album/singer_name/ch_type/...
  v
END (clean TEARDOWN)
  |  -> native PARTY cleanup + HOME   <-- THE OPEN TRANSIT (see §4)
  v
IDLE

Abrupt loss (no TEARDOWN): Shairport session_timeout (60 s) expires -> END -> same transit.
Manual source/HOME during session: user wins; backend stops feeding; NO late HOME.
Reconnect inside the window: session continues in ACTIVE; no function press needed.
```

## 3. CLI mapping per transition (0260 inventory, static)

| Transition | CLI command | Notes |
|---|---|---|
| set or resume sample rate | `party_set_sample_rate 1` | `config_party_audio_frequency_set`; enum 1 = 44.1 kHz (Gate B1 physical) |
| start listener | `party_listener_start` | `pbk_party_listener_start`; Sony PARTY UI appears (B1 physical) |
| feed PCM | `party_data_send <count> <file>` | handler sends playback message 25 (payload 0x54); **prohibited until Gate C** |
| stop feeding | `party_data_stop` | clears a byte at global+0x15 only; does not end the session |
| metadata | `party_set_title/artist/album/singer_name/ch_type/cur_time/total_time/timer` | UI/native widgets (B1 accepted for display) |
| read state | `get_party_state` | state readback (IDLE/LISTENER/SINGER/TRANSITION) |
| **end session** | **none** | see §4 |

## 4. THE OPEN TRANSIT — how the session actually ends

What exists:

- CLI `party_stop` -> `_playback_cli_party_stop` -> playback message **22** -> `pb_party_stop_internal` -> `a_amb_pause_app("playback")` **without** PSESONY resume. This is the `NOT.USE`/HOME-blocked limbo. Rejected for product (D-021).
- Native state-0 stop (message **16** -> `pb_party_stop` -> `pb_send_msg_and_resume_home`) exists but has only these producers:
  - the on-screen stop item (`pb_osc_item_stop_select`, under `cmp r3,#0x1d` = media 29);
  - `pbk_party_stop` reached from the served `xParty` XIF method (FunctionID **0x76**) — the path used by the `xParty.rel` engine and by app 72's `ListenerStopMwIf`;
  - diagnostic CLI `audio_in test quit` (`_playback_cli_audio_in_test_quit`, calls `pb_send_msg_and_resume_home` directly with media 0x19) — a test/diagnostic command, not a product path.
- No product CLI command performs it.

## 5. Options for the backend

| option | what it means | assessment |
|---|---|---|
| A. Serve it through the existing `xParty` XIF method | backend (or a small helper inside the host context) calls `pbk_party_stop` the same way `xParty.rel` does | native route, no stock edit, but a standalone process cannot initialise XIF (Gate A v4 stopped at `sRM_*`); would need an X2-module context |
| B. Add a product CLI command that performs the state-0 stop | new command -> `pbk_party_stop` (or message 16) | simplest for a CLI-driven backend, but it is a stock change (0261 payload), not a free option |
| C. Reuse the diagnostic `audio_in test quit` handler | it does call `pb_send_msg_and_resume_home` | diagnostic scope, media 0x19, not PARTY; not a product path |

**Recommendation to record (not yet a decision):** the teardown transit is a **0261 integration decision** that couples with where the backend binary runs. If the backend is a plain process on the Frank driven by CLI (the decided channel), option B is the only clean CLI path and belongs in the 0261 diff; if the backend runs inside the X2 host context, option A uses the native route as the Sony UI does. This has to be settled together with the B2-B physical validation.

No route added, no gate change; B2-B OPEN; Gate C BLOCKED.

## DECIDED (2026-12-22, D-034)

The teardown transit is **option B**: the 0261 payload adds one product CLI command (`party_stop_native`) whose handler calls the existing native `pbk_party_stop(0)` -> message 16 -> `pb_party_stop` -> `pb_send_msg_and_resume_home`. Options A and C are recorded as rejected alternatives. Acceptance: minimal auditable patch, B2-B physical validation, 0260 untouched, 0261 reserved.

## Addendum — `get_party_state` output strings (and the silence caveat)

`_playback_cli_get_party_state` (0x58d2d0) prints via `c_dbg_stmt` — filtered independently, so it may be textually silent (CANONICAL_STATE §2). The strings it can print are:

```text
IDLE
LISTENER
SHY SINGER
SINGER
```

(each with CRLF; the SHY SINGER vs SINGER branch reads a byte at 0x18e385b in .bss). The backend must therefore not rely on the textual output alone as a state oracle.
