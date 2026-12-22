# Frank 15 — the native AUDIO request has one producer, driven by the state machine

2026-12-22 (sixth bounded batch of this continuation session). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. Accepted FunctionService.rel 1d3f49a537c5da99d7f5c140f65b0ca7dba4b0963b3584bcab7d3b8d00205c4a. `pyelftools` + `capstone`; static only.

## Question

The previous batch left one concrete item: does the requestor category used for the AUDIO request come from a constant, and what drives that producer — i.e. is there any way to reach the AUDIO request without an incoming function command?

## Result — constant 4, single producer, state-machine driven

`FunctionServiceRel::ReqStartDefaultApp(XIF_FunctionStatus)` @ 0x5f10 (size 788) is the producer. It dispatches on the incoming status (`sub r3,r7,#1; cmp r3,#0xd`, jump table at 0x5f64) and, for **status 9 (AUDIO)** at 0x60cc:

```text
0x60cc  ldr r2,[pc,#0x134]   ; format string (with the requestor option)
0x60d0  mov ip,#4            ; requestor = 4  (constant)
0x60e0  mov r3,#9            ; input_func_status = 9 (AUDIO)
0x60e8  mov r7,#0xe          ; target application = 14 (PseudoInputPlayer)
0x60ec  bl  snprintf-like    ; builds "--input_func_status 9 --requestor 4"
```

Every other branch of the same function uses the same constant 4 (`mov r3,#4` at 0x5fb0, `mov ip,#4` at 0x6074/0x60a4/0x60d0); the requestor is **not** derived from the incoming command, the factor, or any user input — it is FunctionService's own category.

Caller scan inside FunctionService.rel `.text`: `ReqStartDefaultApp` has exactly **one** direct/PLT caller — `FunctionServiceSM::UpdateMainState+0x134` (call site 0x1f54). There is no other producer of that request in this module.

## The chain, now closed end to end

```text
IFCON FunctionCommand / FunctionStatus   (hardware origin, command 9 admitted by the 67-entry partition)
  -> FunctionServiceSM::DetectFunctionCommandWithFactor   (pending target/type/factor)
  -> FunctionServiceSM::UpdateMainState                   (state machine step)
  -> ReqStartDefaultApp(status 9)                         (requestor 4, target 14, constant)
  -> ASM / SystemManager request
  -> CAppTransitionController::CheckPermission            (vtable +0x40, eight ordered checks)
  -> TransactionCreate (only rows whose policy value is 1)
  -> ExecuteFunctionChangeRequest -> PostFunctionChangeRequest
```

Every link in this chain is now evidenced from the accepted binaries: the 67-entry command partition (2026-12-16), the requestor policy table and `GetRequestorID` (2026-12-07), the eight ordered checks and the single funnel (2026-12-22), and now the producer itself.

## What it means for A01

- The AUDIO request in the accepted image is emitted by **FunctionService's own state machine**, with a **hardcoded** requestor category 4, in reaction to a status that arrives through the IFCON function command path.
- There is no other producer of a `--requestor 4` + target 14 request in FunctionService.rel, and the requestor value is not influenced by anything a third party could supply.
- Therefore the software surface cannot start this chain on its own: to obtain AUDIO, something must first cause a FunctionStatus/FunctionCommand to exist — which is the IFCON/syscon path (hardware origin) or the still-unproven software-origin candidate.

This does not open a route and does not close D-030's constructive threshold; it does remove the last "maybe the requestor value is derived from something a caller could set" doubt from the producer end, and it makes the passive ordinary-use observation (see `airplay/A01_PASSIVE_SOURCE_TRIGGER_PLAN.md`) the sharper remaining question: whether an authentic TV/BT trigger produces this chain from the syscon side only.

```text
B2-A/B2-B OPEN   C BLOCKED   0260 intact   0261 reserved
D-030 HELD   all 16 routes retained   D-001–033 unchanged
no CI, no target action, no PCM
```
