# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** GitHub `main` is the authoritative live state. Google Drive is archive/delivery for large binaries, firmware images, dumps and raw history.

## Start here

For a new chat/session, read in this exact order:

1. `docs/CANONICAL_STATE.md` — exact current truth.
2. `docs/FRANK_CONTINUITY_LOG.md` — permanent engineering continuity: how the project reached the current state, including successful/failed routes and next discriminants.
3. `docs/worklog/2026-09-15-chat-handoff-gateB2-ifcon-function-command.md` — **current exact continuation checkpoint / read before resuming Gate B2**.
4. `docs/worklog/2026-09-14-party-stop-playback-limbo-and-b2-source-control.md` — latest detailed physical/source-control interpretation before the handoff.
5. `docs/worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md` — accepted native PARTY lifecycle physical proof.
6. `docs/worklog/2026-09-14-m16r0260-physical-acceptance.md` — accepted 0260 physical baseline and timing note.
7. `patches/cli-omni/README.md` — reproducible 0259 -> accepted corrected 0260 build chain.
8. `docs/ROADMAP.md`, `docs/EVIDENCE_INDEX.md` and `docs/airplay/DECISIONS.md`.

Do **not** reconstruct state from old chats before reading the canonical/continuity/handoff chain above.

## Documentation continuity rule

`docs/FRANK_CONTINUITY_LOG.md` is a single permanent incremental history. It does not replace canonical state, decisions, worklogs or handoffs.

Whenever a meaningful physical experiment, static-reverse finding, route closure/supersession, architecture decision or next discriminant changes:

```text
1. update the detailed worklog/evidence;
2. update CANONICAL_STATE when current truth changed;
3. update FRANK_CONTINUITY_LOG;
4. update DECISIONS when a durable decision changed;
5. update the active handoff when the continuation checkpoint changed;
6. align README / ROADMAP / EVIDENCE_INDEX when navigation/status changed.
```

## Accepted physical baseline — M16.R.0260

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Accepted behavior:

```text
Ctrl+C -> bp2012somt80 -> right5 / boot
omni                    -> right0 / FRANK_OMNI immediately
omni                    -> right5 / boot immediately
```

Physical sequence passed:

```text
Command>omni
Access right change successful!
Command>whoami
FRANK_OMNI
Command>omni
Access right change successful!
Command>whoami
boot
```

The corrected firmware universalizes right0 in both `_search_tbl()` ACL paths while preserving Sony semantics for rights1..7. Selective `usb_print`, quiet global UART, persistent root telnet architecture and direct CLI TX remain inherited from the accepted 0259 baseline.

## Post-login timing note

A single immediate `whoami` issued right after the first `Command>` may race the post-authentication settling window and return `Invalid command`. This is not an ACL/OMNI defect:

- a second `whoami` before any `omni` returns `boot`;
- `omni` works as the very first command after reboot/login;
- after waiting >5 seconds, the first `whoami` returns `boot`.

For a deterministic identity check, allow a few seconds after the first `Command>` before `whoami`.

## Superseded 0260 artifacts

```text
0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
PHYSICAL FAIL / DO NOT USE

36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
OLDER SUPERSEDED CANDIDATE / DO NOT USE
```

## Current AirPlay gate state

```text
Gate A   -> PHYSICAL PASS / CLOSED
Gate B1  -> PHYSICAL PASS / CLOSED (internal PARTY lifecycle)
Gate B2  -> ACTIVE
Gate C   -> BLOCKED
```

Gate B1 physically proved native `PB_MEDIA_AUDIO_PARTY=29` lifecycle and UI, but the laboratory CLI `party_stop` is **not** a product-level HOME teardown; it ends PARTY internally and leaves application ownership incomplete unless the native HOME path is used.

Gate B2-A has already closed two incomplete source-switch routes:

```text
func_switch 9
 -> TARGET_FUNCTION only
 -> TV remained TV / FUNCTION_OF_SYSCON 0x04
 -> PHYSICAL FAIL / CLOSED

func_sw20_input_switch 5
 -> AUDIO playback/UI presentation appeared
 -> VFD remained TV
 -> FUNCTION_OF_SYSCON remained 0x04
 -> PHYSICAL FAIL / CLOSED as a real source switch
```

The exact next task is **static reverse only**:

```text
FunctionCommand
 -> host processing
 -> FunctionCommand reply
 -> effective FunctionStatus commit
 -> VFD + UI synchronization
```

Do **not** issue another physical source-switch command until that IFCON transaction is understood well enough to define a new single discriminant. A future B2-A PASS requires all three to agree:

```text
screen/UI            -> AUDIO
front-panel VFD      -> AUDIO
FUNCTION_OF_SYSCON   -> 0x09
```

Gate B2-B HOME/product teardown is already statically resolved through Sony's native PARTY cleanup + `PSESONY` resume path; physical validation remains pending.

## Version policy / next work

```text
M16.R.0259 -> historical accepted reset-proof baseline
M16.R.0260 -> accepted physical CLI/FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration after B2/C close
```

**Permanent context history:** `docs/FRANK_CONTINUITY_LOG.md`.  
**Exact current restart checkpoint:** `docs/worklog/2026-09-15-chat-handoff-gateB2-ifcon-function-command.md`.
