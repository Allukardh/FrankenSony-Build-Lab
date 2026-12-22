# Frank 15 — transition request funnel, plSMgrSTAR XIF service, and the PartyStartStop module

2026-12-22 (second bounded batch of the same continuation session). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. Local accepted inputs restored and hash-verified earlier in this session (libX2.so a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b, bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186, rootfs 5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755). Analysis: `pyelftools` + `capstone`, ARM PLT resolution (`.rel.plt` → GOT slot → stub → BL scan). No execution, no CI, no target action, no stock change, no PCM.

## 1. Method and its limits

- Direct `B`/`BL` aligned scans inside one ELF plus PLT-mediated calls: `.rel.plt` gives the GOT slot for a named import, the ARM EABI PLT entry is parsed from the raw words (`add ip,pc,#hi; add ip,ip,#lo; ldr pc,[ip,#off]!`), and `.text` is scanned for `BL` to that stub. Immediates are decoded from the instruction word rather than from disassembler text.
- **Indirect calls, Thumb, vtables and function-pointer tables are not covered.** Where no caller appears below, that means "no direct or PLT caller found", not "uncalled". This is the same evidence class as the prior bounded direct-call inventories.

## 2. The native transition request is a single funnel (libX2.so)

New structural result. In `libX2.so` (`.text` base 0x169e68):

```text
CAppTransitionController::CheckPermission()                      -> TransactionCreate   call @ 0x2d9398  (CheckPermission+0x70)
                                                                -> ExecuteFunctionChangeRequest  call @ 0x2d9410 (+0xe8)
CAppTransitionController::TransactionCreate(ES_ENGAGE_RESULT&)   -> TransactionCommit   call @ 0x2d911c  (TransactionCreate+0x114)
CAppTransitionController::CheckPrevApplication(ES_ENGAGE_RESULT&) -> TransactionCommit   call @ 0x2d92e4  (CheckPrevApplication+0x14c)
CAppTransitionController::ExecuteFunctionChangeRequest(ST_RequestType const*)  -> PostFunctionChangeRequest  call @ 0x2d8434 (+0x6c)
```

Addresses of the named functions themselves: `ExecuteFunctionChangeRequest` 0x2d83c8 (size 700), `TransactionCreate` 0x2d8ff8-range via PLT slot, `PostFunctionChangeRequest` 0x2dd480 (size 64). `PostFunctionChangeRequest` has exactly one directed/PLT caller — `ExecuteFunctionChangeRequest+0x6c`. `ExecuteFunctionChangeRequest` has exactly one — `CheckPermission+0xe8`.

`CheckPermission` and `StartNewRequest` have **no** directed or PLT caller inside libX2 `.text`, which is consistent with dispatch through the class vtable (`_ZTV24CAppTransitionController`) or the installed interface pointer; this scan does not resolve that.

Interpretation (not a discovery of a seam): every software-origin application/function transition that goes through `CAppTransitionController` passes through a single permission entry and a single transition request. That constrains where a legitimate requester must attach — there is no second parallel transition entry to look for in this class — and it explains why a raw setter call has no legitimate position: it enters below the funnel, not through it. It does not identify a requester and does not change any route status.

## 3. `plSMgrSTAR` — an XIF server with no attested client (bdpprog)

`bdpprog` exports a XIF server stub `sXIF_SStubplSMgrSTAR` (0xfa1e7c `__CallServerHandler`, `GetSrvName` 0xfa1e70) whose handler dispatches to a STAR/ASM request surface:

```text
RequestStartUpApp   0xfa2790 (296)   called from __CallServerHandler+0x160 @ 0xfa1fdc
RequestTerminateApp 0xfa2598 (504)   called from __CallServerHandler+0x17c @ 0xfa1ff8, and from RequestStartUpApp+0xa8 @ 0xfa2838
NotifyOperation 0xfa2298, CompleteAppStateChange 0xfa23e0, IsAppStateChangePossible 0xfa239c,
HasChildApp 0xfa24ac, HasParentApp 0xfa24f0, IsAncestorApp 0xfa2534,
GetActiveAppEntryId 0xfa2578, SetActiveAppEntryId 0xfa2588, GetParent/ChildAppEntryId 0xfa2468/0xfa2424
GetServerIF<sXIF_SStubplSMgrSTAR> 0x7a3300
```

Negative result, bounded: the literal string `plSMgrSTAR` occurs in the accepted rootfs (2667 files scanned) **only** in `/usr/local/bin/bdpprog` and `/usr/local/lib/libX2.so`; **none of the 170 `.rel` modules** references it by name or by literal. So in the accepted image this XIF service has no attested X2 client — it is not a demonstrated software-origin request path and must not be treated as one. It may be legacy, or served to an interlocutor outside the rootfs; neither is established here.

## 4. Request API census across the X2 modules

- 170 `.rel` modules in the accepted rootfs; **87** reference `RequestStartUpApp`/`RequestTerminateApp` (they inherit `XAppBase`, which provides the request API). This confirms the app-start request API is ubiquitous among apps and is not by itself an admission grant.
- Only `DlnaRenderer.rel` and `PseudoInputPlayer.rel` reference `XAppBase::RequestStartUpApp` / `RequestTerminateApp` by name among the modules carrying the distinct app ids already mapped (59 and 14). The remaining 85 reference the same inherited API without a distinct mapped identity in this screen.

## 5. New candidate family: the native PARTY start/stop module (app 72)

`/res/X2/__system/bin/PartyStartStop.rel`, 64748 bytes, sha256 913a4e983a18a38cd2e8abc9620bc338dc93305f06e5d97dfdf07a100a628de4. It is the **native Sony PARTY start/stop UI application**. It carries a full `.symtab`, so its structure is readable without guesswork. This class family does not appear in any earlier ledger (`CPartyMWIF`, `StartSinger`, `StopSinger`, `StopListener`: 0 mentions in the repository; `PartyStartStop` appears once, only as app id 72 in the descriptor-profile ledger with profile (0,0,0)).

```text
CPartyStartStopApp  (XWndAppBase)
  OnActivate / OnInactivate / OnInitApp / OnInitGui / OnExitGui / OnExitApp / doAppExit
  StartTimer / StopTimer / OnNotifyTimer
  doSingerReadyExit / doSingerStopExit / doListenerStopExit
  OnSlotInTrayEvent
  members: m_pPartyMW_IFE, m_xFwIFE, m_xMBIFE, m_xCautionService, m_eState, m_xTimer

CPartyStartStopWnd
  OnOpen / OnClose / OnReturn / OnInit
  ListenerStopCallBackHandler / SingerStopCallBackHandler / SingerReadyCallBackHandler
  MakePartyTypeReqMsgData(int, _ST_REQ_MSG_DATA_DT100*)

CPartyMWIF   (the native PARTY middleware wrapper)
  StartSinger() / StopSinger(bool) / StopListener(bool)
  RegisterFunc_SingerReady / SingerStop / ListenerStop  (+ matching UnRegister)
  member xParty

CPartyStartStopXIFMgr
  OnChange_event_cbk_devicestate(XIF_DeviceType, XIF_LunNum, XIF_DeviceState, xXIF_RESULT)
```

Why this matters to A01 and not just curiosity: AirPlay's accepted native ingress is `PB_MEDIA_AUDIO_PARTY(29)` and the accepted product lifecycle is the native PARTY lifecycle. This module is the Sony-native control surface for starting and stopping PARTY itself (start singer, stop listener, stop singer, and the callbacks that report listener-stop / singer-stop / singer-ready). It is therefore the closest native analogue to what an AirPlay activation would need to do — and it has never been reversed. Nothing here is yet evidence of a source admission path: the module starts PARTY through the `xParty` middleware, not through a demonstrated AUDIO source request.

## 6. Next discriminant from this batch

- Determine how `CPartyStartStopApp` (app id 72) is requested and in which function/source context it can legally be started: read its app descriptor (profile (0,0,0) per the earlier ledger) and the incoming argument parsing (`xArgumentUtil::HasOption/GetOptionValue`, `MakePartyTypeReqMsgData` / `_ST_REQ_MSG_DATA_DT100` payload).
- Determine whether native PARTY activation through this module is bound to an AUDIO source context or whether it can be reached from another function — that distinction decides whether the native PARTY start path is a candidate A01 origin at all, or whether it is downstream-only (like BT playback, which required an existing media context).
- Reconcile with the already-mapped `xParty`/`d_ifcon` chain: `CPartyMWIF::StartSinger/StopSinger/StopListener` are middleware-level operations, not `pb_funcSwitch_*` or `d_ifcon_*` calls; if they do not touch the source transaction, the funnel in §2 stays closed to them.

No route added, no gate changed, no physical action. D-030 HELD; all 16 routes retained; B2-A/B2-B OPEN; Gate C BLOCKED; 0260 intact; 0261 reserved.
