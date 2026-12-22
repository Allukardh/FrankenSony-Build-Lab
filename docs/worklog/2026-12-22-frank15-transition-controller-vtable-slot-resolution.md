# Frank 15 — CheckPermission/StartNewRequest are vtable slots (no second entry)

2026-12-22 (fourth bounded batch of this continuation session). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. Accepted libX2.so a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b. `pyelftools` + `capstone`. No execution, no CI, no target action, no PCM.

## Question carried from the previous batch

The previous scan found no directed or PLT caller of `CAppTransitionController::CheckPermission` or `StartNewRequest` inside libX2 `.text`. Was that an artefact of the scan, or is there genuinely no second entry point into the transition funnel?

## Answer — vtable slots, not free functions

`_ZTV24CAppTransitionController` @ 0x47b028 (size 132; Itanium ABI: offset-to-top and typeinfo at +0/+4, **address point 0x47b030**). The vtable is zero in the file and populated by `.rel.dyn` entries (R_ARM type 2) — which is why a raw word scan found only the `.dynsym` occurrence. Resolving the relocations gives the full slot map:

```text
+0x00  D1 (deleting dtor)                      +0x04  D0
+0x08  SetxWallpaperIF                         +0x0c  SetCautionServiceIF
+0x10  SetxTimeIF                              +0x14  SetxFwIF
+0x18  SetOrderInterface                       +0x1c  SetxMBIF
+0x20  SetAppEntryGuide                        +0x24  SetFamilyTreeGuide
+0x28  SetRequestorEntry                       +0x2c  RequestStartUpApp
+0x30  RequestTerminateApp                     +0x34  CompleteAppStateChange
+0x38  WallpaperEventListenerFunc              +0x3c  StartNewRequest
+0x40  CheckPermission                         +0x44  InactivateApplication
+0x48  FadeOutApplication                      +0x4c  ExitForceTerminatedApplications
+0x50  ChangeEnvironment                       +0x54  InitApplication
+0x58  FadeInApplication                       +0x5c  ActivateApplication
+0x60  NotifyComplete                          +0x64  CleanupSomeInactiveApp
+0x68  EndCurrentRequest                       +0x6c  EnqueueTerminateOneApp
+0x70  ExecuteNextTerminateOneApp              +0x74  TerminateOneAppComplete
+0x78  CheckTerminateAppAllComplete
```

Offsets are relative to the address point 0x47b030 (same convention as the 2026-12-07 ledger for SystemManager, symbol 0x47b208 / address point 0x47b210).

Self-consistency check inside the disassembled `CheckPermission`: at 0x2d9414 it loads `[r4]` then `[r3,#0x44]` and calls it — that slot is `InactivateApplication`, exactly what the map says. At 0x2d9468/0x2d9470 it uses `[r3,#0x68]` (`EndCurrentRequest`) on the failure branch. The map is therefore not just resolved, it is corroborated by the code that uses it.

## Disposition

`CheckPermission` and `StartNewRequest` are *virtual members* of the controller. They are reached only through the object's vtable (the controller instance held by SystemManager), which is exactly why no directed or PLT caller exists in `.text` and why no literal points at them. There is **no second, independent entry point** into the transition funnel: the eight-check permission gate at slot +0x40 is the only way in, preceded by `StartNewRequest` at +0x3c.

This closes the question left open by the funnel batch. It confirms (does not newly open) that any A01 acquisition must arrive at `CheckPermission` through a legitimate controller request — i.e. through `RequestStartUpApp`/`RequestTerminateApp` (slots +0x2c/+0x30) reached from a registered application's own interface, which is the already-mapped A02/A03 shape.

No route added, no gate changed; D-030 HELD, all 16 routes retained, B2-A/B2-B OPEN, Gate C BLOCKED, 0260 intact, 0261 reserved.
