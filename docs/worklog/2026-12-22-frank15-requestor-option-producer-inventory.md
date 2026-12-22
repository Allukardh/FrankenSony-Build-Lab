# Frank 15 — who supplies `--requestor`: bounded producer inventory

2026-12-22 (fifth bounded batch of this continuation session). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. Accepted rootfs 5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755, libX2.so a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b. Static only; no execution, no CI, no target action, no PCM.

## Why this screen

The 2026-12-07 ledger mapped the **consumer** side of the requestor category: `GetRequestorID` parses `--requestor` out of the request buffer, and `sRequestorEntryDataArray` (10 records, keys 0..6, 8, 9) gates whether `TransactionCreate` runs. That ledger named the A01 and A03 producers it had inspected. What had not been asked is the **producer** side globally: which modules in the accepted image write a `--requestor` option into a request at all.

## Result — 9 files carry the literal

Scanned every `.rel`, `.so` and `bdpprog` in the accepted rootfs for the byte string `requestor`:

```text
/res/X2/__system/bin/FunctionService.rel      --requestor %d
                                              --radio_func %d --radio_index %d --requestor %d
                                              --input_func_status %d --requestor %d
/res/X2/__system/bin/PseudoWebBrowser.rel     %s --requestor 0 --app_type %d --base_url %s
                                              ... --requestor 0 --app_type 5 --base_url      (hardcoded 0)
/res/X2/__system/bin/xLfxBivlBridging.rel     --requestor %d
                                              --requestor %d --app_type %d --base_url %s ...
                                              --requestor %d --app_type %d --base_url %s --service_name %s
                                              --requestor %d --url_type %d --base_url %s ...
                                              --requestor %d --boot_type %d --data %s
                                              --requestor %d --app_type %d --base_url %s
/res/X2/__system/bin/xLfxDial.rel             --requestor %d
                                              --requestor %d --media_pos %d --titleNumber %d
                                              --requestor %d --%s %d --%s %d
/res/X2/__system/bin/xMB_Plugin_Input.rel     --requestor %d
/res/X2/__system/bin/xMB_Plugin_Music.rel     --requestor %d
/res/X2/__system/bin/xMB_Plugin_Video.rel     --discLockBD_requestWnd %d --requestor %d
/res/X2/__system/bin/xPlayerService.rel       --requestor %d --media_pos %d --trackNumber %d --device_type %d --isFromIpod %d
/usr/local/lib/libX2.so                       --requestor %d --C4TargetApp %d
                                              --%s %d --device_type %d --requestor %d
                                              --%s %d --requestor %d
                                              --vup_type  %d --requestor %d
                                              (plus the parser literals --requestor / requestor)
```

## What this does and does not establish

- The requestor category is an **option formatted into the request string by the requesting component** (`--requestor %d`, or literally `0` in `PseudoWebBrowser`). It is a policy input, not an identity: `GetRequestorID` only reads it after the target descriptor passes its own `+0x164` policy gate, and the resulting number only selects a row of the static table.
- The producers are **many and heterogeneous** (FunctionService, the XMB plugins, the LFx/BIVL/Dial bridges, the player service, and libX2 itself). None of the formats shown is a generic "select source" API: they are app-start arguments carrying per-producer context (`app_type`, `base_url`, `media_pos`, `trackNumber`, `boot_type`, `device_type`, `url_type`, `C4TargetApp`, `vup_type`, …).
- `PseudoWebBrowser` hardcodes `--requestor 0` (a category whose table row is value 0 — no transaction creation), which corroborates the ledger note that the category is not equivalent to authority.
- The runtime value supplied by the `%d` producers was **not resolved here**; it is computed at call time and would need per-producer disassembly. This batch is an inventory of the surface, not a value analysis.

## Disposition

Producer-side corroboration of the 2026-12-07 requestor-policy ledger. No new admission surface, no new origin, no route added and no gate changed. It sharpens the conclusion that the requestor number is a formatted argument under the requester's own control and under the target descriptor's policy gate — not a capability that a third party could borrow.

```text
B2-A/B2-B OPEN   C BLOCKED   0260 intact   0261 reserved
D-030 HELD   all 16 routes retained   D-001–033 unchanged
```

## Next discriminant

Of the nine producers, the only ones whose requestor value could matter for A01 are those that can supply a category whose table row permits transaction creation **and** whose target is app 14. Determine, by disassembly, whether any of the `%d` producers passes a constant category (in particular 4) rather than a value derived from its own request context — and, if so, whether that producer is reachable without user selection.
