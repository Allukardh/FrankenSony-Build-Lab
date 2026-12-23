# AirPlay backend — contract (derived from the repository decisions)

This document does not invent policy: it consolidates what the project already decided, so the backend binary is written against the recorded architecture. Where a decision is still open it is marked OPEN.

## Role

A process on the Frank that (a) receives decoded PCM from Shairport Sync Classic and (b) drives the **already-running Sony playback owner** through the native interfaces. It is not a second MPC owner (D-008) and it does not own the audio chain (D-006).

```text
iPhone -> Shairport Sync 5.6.3 (ALAC -> PCM 44.1 kHz / S16_LE / stereo)
       -> backend (this process)
       -> native PARTY ingress  PB_MEDIA_AUDIO_PARTY = 29 -> AudioIn/MPC -> DSP/SOUND EFFECT
```

## Control channel — decided

`docs/airplay/HOST_CONTEXT_BRIDGE.md` §4/§7: the standalone XIF probe was physically closed at Gate A v4 (RC=90, stopped at `sRM_GetGlobalUniqueMsgGrpName`); the **native in-process CLI** is the preferred lifecycle-control candidate because its handlers execute inside the already-initialised `bdpprog`.

The accepted 0260 CLI subtree (physically listed at Gate B1):

```text
root -> app -> playback -> party
  party_listener_start     -> pbk_party_listener_start
  party_singer_start       -> _playback_cli_party_singer
  party_stop               -> _playback_cli_party_stop -> pb_party_send_stop_internal_msg
  get_party_state          -> _playback_cli_get_party_state
  party_set_sample_rate    -> config_party_audio_frequency_set
```

`party_data_send` exists in the CLI surface but is **prohibited until Gate C**.

## Teardown — decided, and the CLI stop is not it

- D-014 / D-021: product teardown is the **native PARTY cleanup + PSESONY HOME** path, not CLI `party_stop`.
- 2026-12-22 static finding: CLI `party_stop` sends playback message **22** -> `pb_party_stop_internal` -> `a_amb_pause_app("playback")` without PSESONY resume (the `NOT.USE`/HOME-blocked limbo).
- The stop that cleans up and resumes HOME is message **16** -> `pb_party_stop` -> `pb_send_msg_and_resume_home`; it is served by the `xParty` XIF method `pbk_party_stop` (FunctionID 0x76) and by the on-screen stop item (`pb_osc_item_stop_select`, guarded by `cmp r3,#0x1d` = media 29).
- **OPEN**: which of these two is the backend's transit — the project's channel decision (CLI) does not yet have a CLI command that performs the state-0 native stop; the served xParty method is the identified native route, but the standalone-XIF client boundary was closed at Gate A v4. Resolving this needs a design decision together with the physical validation (B2-B).

## Session and ownership rules — decided

From D-016 / D-025 / D-027 and the operator clarification of 2026-12-22:

```text
source                          AUDIO(9) only; AirPlay never changes the source (manual FUNCTION selection)
pause                           stay on AUDIO; active_state_timeout (10 s) never triggers HOME
clean TEARDOWN                  native cleanup + HOME (PSESONY) immediately
abrupt loss                     HOME only after Shairport session_timeout (60 s) expires
manual source/HOME during session   user wins; no late HOME
reconnect inside the window     new session takes over the AUDIO already active
volume/mute                     Sony master volume/mute (D-026); no second gain stage
SOUND EFFECT                    never changed by AirPlay
metadata                        native PARTY UI (D-019); album art optional/deferred
```

## PCM contract

- Native target: `PB_MEDIA_AUDIO_PARTY = 29`, AudioIn PARTY, 44.1 kHz, 16-bit stereo, **4-byte frames** (16-bit L + 16-bit R).
- SOUND EFFECT and the global processing chain act downstream of the ingress (D-006).
- Byte/channel order, acoustic delay and flush semantics remain **Gate C** acceptance debt; Gate C is BLOCKED until B2 closes.

## Gates

```text
Gate A   CLOSED (TV=4, AUDIO=9)
Gate B1  PASS (observable PARTY lifecycle/UI, zero PCM)
Gate B2-A  CLOSED BY POLICY (2026-12-22: manual source selection is native)
Gate B2-B  OPEN  — native teardown; static map in airplay/B2B_TEARDOWN_MAP.md
Gate C     BLOCKED (first controlled PCM)
```

## References

`docs/airplay/HOST_CONTEXT_BRIDGE.md`, `docs/airplay/README.md`, `docs/airplay/DECISIONS.md` (D-004, D-006, D-007, D-008, D-014, D-016, D-019, D-021, D-025, D-026, D-027), `docs/airplay/HISTORY.md` phases 7–9, `docs/airplay/B2B_TEARDOWN_MAP.md`, worklog `2026-09-14-gateB1-omni-cli-tree-preflight.md`.

## Addendum — CLI command inventory for PARTY in 0260 (static)

Command strings present in the accepted bdpprog:

```text
party_listener_start      party_singer_start        party_set_sample_rate [rate]
party_data_send [count] [file_name_in_us...]        party_data_stop
party_stop                get_party_state            get_party_option_item
set_party_option_item     party_set_title            party_set_artist
party_set_album           party_set_singer_name      party_set_ch_type
party_set_cur_time        party_set_total_time       party_set_timer
party_icon_show           party_del_timebar          party_pbc_set
party_set_homeshare       party_get_homeshare        party_set_skb_active
party_get_skb_active
```

`party_data_send` handler (`_party_send_data_start` 0x58d224) parses the count, shifts it left 10, copies the file name and sends playback message **0x19 = 25** (`c_app_send_msg`, payload 0x54 bytes). `party_data_stop` (`_party_send_data_stop`) just calls `pb_party_stop_send_data` (clears a byte at global+0x15).

**No CLI command performs the state-0 native stop** (message 16 -> `pb_party_stop`): the only `party_stop` maps to `_playback_cli_party_stop` -> message 22 -> `pb_party_stop_internal` (limbo). The OPEN item in this contract therefore stands: the backend teardown transit cannot be a plain CLI command today.
## DECIDED (2026-12-22, D-034)

The teardown transit is **option B**: the 0261 payload adds one product CLI command (`party_stop_native`) whose handler calls the existing native `pbk_party_stop(0)` -> message 16 -> `pb_party_stop` -> `pb_send_msg_and_resume_home`. Options A and C are recorded as rejected alternatives. Acceptance: minimal auditable patch, B2-B physical validation, 0260 untouched, 0261 reserved.
