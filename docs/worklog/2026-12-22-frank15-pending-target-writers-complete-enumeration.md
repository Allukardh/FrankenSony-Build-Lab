# Frank 15 — every writer of the FunctionServiceSM pending target, enumerated

2026-12-22 (seventh bounded batch of this continuation session). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. Accepted FunctionService.rel 1d3f49a537c5da99d7f5c140f65b0ca7dba4b0963b3584bcab7d3b8d00205c4a. `pyelftools` + `capstone` (with skipdata so the scan does not stop at data in `.text`). Static only.

## Question

The previous batch closed the producer end: `ReqStartDefaultApp` emits the AUDIO request with constant requestor 4 and is called only from `UpdateMainState`. The remaining question was whether anything other than the IFCON callback can write the state machine's pending target (`this+0x14/+0x18/+0x1c` — pending target / type / factor) — that would be a software-origin path into the same chain.

## Result — all writers enumerated; only one is externally driven

Every store to offsets 0x14/0x18/0x1c inside a `FunctionServiceSM` symbol in the accepted FunctionService.rel `.text` (53 hits overall; those belonging to other structures — `std::deque<ST_FunctionCommandWithFactor>` internals, `FunctionServiceStubIF` ctors/dtor, `special_ph_mode_handler` — excluded):

| Writer | Site | Origin |
|---|---|---|
| `FunctionServiceSM::Init` | 0x17e4–0x17ec | initialisation |
| `FunctionServiceSM::FunctionServiceSM()` (ctor) | 0x2d88–0x2d90 | construction |
| `FunctionServiceSM::DetectDisc` | 0x1b84–0x1b94 | disc detection (no direct caller found in `.text`) |
| `FunctionServiceSM::UpdateMainState` | 0x1efc–0x1f04 and 0x21dc–0x21e4 | state machine itself (clear/update) |
| `FunctionServiceSM::InitAppLaunch(unsigned)` | 0x23e0–0x2400 | called from `FunctionServiceRel::SystemManagerReadyStateMessageHandler+0x1c` (0x701c); branches on state 1/2 and on codes 0xf8 / 8 |
| `FunctionServiceSM::Exec_exec_menu` | 0x26fc–0x270c | called from `UpdateMenuState+0x174` (0x2ccc) — menu command path (commands 64–67) |
| `FunctionServiceSM::DetectFunctionCommandWithFactor` | 0x3144–0x3150 | **the only one fed by an external command (IFCON function command)** |

## Disposition

- Every writer of the pending triple is accounted for. Apart from `DetectFunctionCommandWithFactor`, the writers are initialisation, the state machine clearing/updating itself, disc detection, the SystemManager ready-state reaction, and the menu path — none of which carries a "desired source" request.
- `InitAppLaunch` is the one that looks like it could carry a launch parameter, but its caller is the SystemManager **ready-state** handler reacting to an already-reported state (state 1/2, codes 0xf8/8), not a caller-supplied target; and its parameter is the state, not a source.
- No new software-origin candidate, no new admission surface. The IFCON function command remains the only external driver into the state machine.

This closes the last unwritten link of the chain mapped in the previous batch.

```text
B2-A/B2-B OPEN   C BLOCKED   0260 intact   0261 reserved
D-030 HELD   all 16 routes retained   D-001–033 unchanged
no CI, no target action, no PCM
```

## Next discriminant

With the producer chain (IFCON → state machine → request) and the funnel (CheckPermission → TransactionCreate → ExecuteFunctionChangeRequest) both closed and the requestor value constant, the remaining in-scope question is no longer "is there a hidden writer" but the empirical one: does an authentic ordinary-use trigger (TV/CEC, BT) actually reach this chain from the syscon side only? That is the passive observation already specified in `airplay/A01_PASSIVE_SOURCE_TRIGGER_PLAN.md` and remains separately authorized.

## Addendum — how `DetectDisc` is reached

`FunctionServiceSM::DetectDisc` is a local symbol (`.symtab` only, not exported). Bounded checks found **no** caller: no direct/aligned `BL` in `.text`, no PLT entry, no data/literal reference to 0x1b48 or 0x1b49, and no `.rel.dyn` relocation naming it (so it is not in a function-pointer table either). Within this scoped scan it is therefore unreachable in the accepted build — legacy or dispatched in a way not covered by the scan. It is not treated as an origin.
