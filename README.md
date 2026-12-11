# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** GitHub `main` is the authoritative live state. Google Drive is archive/delivery for large binaries, firmware images, dumps and raw history.

> **AUDIT CLOSED / OFFLINE ENGINEERING RELEASED — 2026-12-03:** [closure and corrective acceptance ledger](docs/worklog/2026-12-03-audit-closure-and-corrective-acceptance.md). Missing historical artifacts are accepted limitations; 0260 remains unchanged. No new physical authorization.

## Start here

Returning from another chat? Read [START_HERE.md](START_HERE.md), the [single live cursor](docs/CHAT_HANDOFF.md), [standing working agreement](docs/WORKING_AGREEMENT.md) and [continuity standard](docs/PROJECT_CONTINUITY_STANDARD.md). [CANONICAL_STATE](docs/CANONICAL_STATE.md) records accepted truth; [FRANK_CONTINUITY_LOG](docs/FRANK_CONTINUITY_LOG.md) preserves causal history. Historical September handoff is preserved in Git, not the active cursor.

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
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI_2.zip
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
Gate B1  -> PHYSICAL PASS (observable lifecycle/UI; lower cleanup unproved)
Gate B2  -> OPEN / ACTIVE OFFLINE
Gate C   -> BLOCKED
```

Gate B1 physically demonstrated native `PB_MEDIA_AUDIO_PARTY=29` UI entry/removal/restart and stable registered AUDIO with zero PCM. Logical internal teardown is inferred; lower-resource release is not proved. Laboratory `party_stop` is not product HOME teardown.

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

The active engineering dependency is described in the live cursor; this historical transaction sketch is not a universal ordering:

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

Gate B2-B has a statically identified native PARTY cleanup + `PSESONY` resume request path; completion/resource release and physical validation remain pending.

## Version policy / next work

```text
M16.R.0259 -> historical accepted reset-proof baseline
M16.R.0260 -> accepted physical CLI/FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration after B2/C close
```

**Next milestone:** fully functional 0261 plus explicit operator everyday-use acceptance (D-031). Only afterward, [shared Core/API and selective extensibility](docs/architecture/POST_0261_EXTENSIBILITY.md) before next protocols; deeper kernel research deferred, offline-first. No additional interpreter dependency in 0261.

**Permanent context history:** `docs/FRANK_CONTINUITY_LOG.md`.  
**Exact current restart checkpoint:** [docs/CHAT_HANDOFF.md](docs/CHAT_HANDOFF.md).
