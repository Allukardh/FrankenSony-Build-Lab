# B2-B — native teardown map (working reference)

**Status: OFFLINE EVIDENCE MAP / B2-B OPEN.** Static evidence from the accepted M16.R.0260 binaries. Not a procedure, not an authorization, not a gate closure. Gate C stays BLOCKED until B2-B closes.

## STATUS (consolidated, 2026-12-22)

**The native teardown path is identified end to end.** The state-0 stop that cleans up and resumes HOME exists as playback message 16 -> `pb_party_stop` -> `pb_send_msg_and_resume_home`; it is served by the `xParty` XIF service method `pbk_party_stop` (FunctionID 0x76) and driven by the native PARTY engine module `xParty.rel`, which app 72 (`PartyStartStop`) reaches through the `xPartyRel` interface struct (slots +0x10 ListenerStopMwIf / +0x18 SingerStartMwIf / +0x20 SingerStopMwIf). The CLI path that produced the `NOT.USE` limbo is the message-22 `pb_party_stop_internal` variant and must not be used.

**Not established (outside static reach):** whether an AirPlay-side client may legitimately use that served path (no permission check in the handler, but the client contract is a design question), and the empirical behaviour at a real session end on the device.

## The requirement

After an AirPlay session ends (clean TEARDOWN, or abrupt loss after `session_timeout`), the Frank must be left in a normal state: PARTY stopped, controls/HOME working, no `NOT.USE` limbo. Per the operator's 2026-12-22 clarification the device is on AUDIO selected manually; the source is not changed by AirPlay.

## What exists natively

```text
playback message 16
  -> dispatcher 0x58c114 (registered by a_playback_init at [r4+0x2c])
  -> pb_party_stop 0x5815c4
  -> pb_send_msg_and_resume_home 0x592b64          (stop + resume HOME / PSESONY)
```

`pb_send_msg_and_resume_home` is the common native "stop + HOME" helper: ~50 direct callers across BD/CD/DVD/JPEG/MOV/VCD/radio/DLNA/BT/iPod/system-key/OSC/PARTY/AUDIO.

### Emitters of message 16

`pbk_party_stop` 0x5831b4 (92) builds message 16 (`mov r1,#1` then `add r1,r1,#0xf`) and sends it on the playback handle global 0x18e3a38. Direct callers, exactly two:

```text
0x005c520c  pb_osc_item_stop_select+0x27c     ; on-screen "stop" item
0x0082649c  CParty::pbk_party_stop+0x144      ; xParty service handler
```

### The served path (xParty XIF service)

```text
sXIF_SStubParty::__CallServerHandler 0x81fbc4
   FunctionID 0x76  (bl at 0x81ffa8)
   -> Party::pbk_party_stop        0x82210c (92)   log via sLogger, tail-call
   -> CParty::pbk_party_stop       0x826358 (608)  log/snprintf only
   -> pbk_party_stop               0x5831b4        -> message 16
```

No permission or identity check appears in this handler chain — only logging and forwarding.

### The limbo path (must not be used)

```text
_playback_cli_party_stop 0x58d328
 -> pb_party_send_stop_internal_msg 0x5814c0   (sends message 0x16 = 22 via c_app_send_msg)
 -> pb_party_stop_internal 0x5814ec
 -> ... a_amb_pause_app("playback")   ; no PSESONY resume -> NOT.USE / HOME blocked
```

Message 22 is the dispatcher index whose branch is `pb_party_stop_internal`. That is what the CLI uses; it is exactly why the laboratory `party_stop` left the abnormal state.

### Dispatcher table (0x58c194, 46 entries, `cmp r6,#0x2d; ldrls pc,[pc,r6,lsl #2]`)

```text
index 14 (0x0e) -> 0x58c5d4  _ipod_start
index 15 (0x0f) -> 0x58c5dc  pb_party_singer_start
index 16 (0x10) -> 0x58c5e4  pb_party_stop            <- stop + HOME
index 20 (0x14) -> 0x58c5f8  pb_normal_update_party_singer_name
index 22 (0x16) -> 0x58c5f0  pb_party_stop_internal   <- limbo
index 37 (0x25) -> 0x58c5c8  pb_function_xmb_control_msg_proc
```

The message id travels inside the message struct; `c_app_send_msg(handle, flag, struct, len, …)` takes a flag (0/1/5), not the id.

### Client stub (libX2)

`_ZTV15xXIF_CStubParty` (address point 0x4813c0): `pbk_party_singer_start` +0x68, `pbk_party_stop` +0x6c, `pbk_party_prepare` +0x70.

## Open questions (next discriminants)

1. **Who natively calls FunctionID 0x76?** `CPartyMWIF` in PartyStartStop.rel (app 72) calls slots +0x10 (`StopListener`), +0x18 (`StartSinger`), +0x20 (`StopSinger`) on its `xParty` member — those are **not** the xXIF_CStubParty slots, so app 72's `xParty` is some other interface pointer (the REL imports `xXIF::getSrvInfos`, `getServiceIndex`, `xXIF_CStub::GetInterface`, `xXIF_ReleaseIF`, `xXIF_CStubEvent`). Identity open.
2. **Is calling a served XIF method from an AirPlay-side client legitimate** under the project rules (no fabricated events, no borrowed identity)? The handler chain shows no permission check; the client-side contract has not been examined.
3. **What payload does message 16 carry** (`ldr r0,[r4]` at 0x58c5e4)?
4. Does the AUDIO notify-default path (`pb_aud_pb_notify_default_proc`, two `pb_send_msg_and_resume_home` call sites) also reach this chain for media 29? It has no comparison against 29 and no `party` reference; the branch depends on traced caller paths (`a_pb_get_play_media_type` at 0x760828; `r2 = r4` at 0x760da4 untraced).

## What is already known NOT to work

- CLI `party_stop` (message 22) leaves the limbo.
- `pb_party_stop_send_data` (0x581b64) is not a sender (clears a byte at a global +0x15).
- `playback_send_msg` has only five callers (two in `_playback_show_function_switch20_pre_proc`, one literal self-reference, `pb_one_touch_play_proc`, `pb_jpeg_normal_next_key_proc`) — the party-stop emitter is not among them.
- `pb_resume_home_with_param` / `pb_resume_home` have no direct caller found; the shared entry is `pb_send_msg_and_resume_home`.

## Reference

Worklog chain: `../worklog/2026-12-22-frank15-b2b-native-teardown-common-helper-map.md` and `../worklog/2026-12-22-frank15-b2b-message16-emitter-found-xparty-service.md`.

## Addendum — message 16 payload and pb_party_stop state dispatch

`pbk_party_stop(r0)` stores the incoming argument as the 4-byte message-16 payload (`str r0,[r2,#-4]!` at 0x5831dc). The two callers pass:

```text
pb_osc_item_stop_select+0x27c : mov r0,#0                     (state 0)
CParty::pbk_party_stop+0x144  : ldr r0,[sp,#0x10]             (state from the request)
```

And the OSC call site is guarded by `cmp r3,#0x1d` (media type **29 = PARTY**) at 0x5c5200 — the on-screen stop item routes PARTY to `pbk_party_stop(0)`.

`pb_party_stop(state)` (0x5815c4) branches on the state:

```text
state 0 : pb_stop_timer_msg -> pb_stop_media_playback -> pb_normal_show_party_wgt(0)
          -> pb_normal_hide_party_id3_info -> a_cfg_set_aud_hdmi_mute / d_aud_analog_mute
          -> a_cfg_set_aud_spdif_mute -> d_ifcon_set_amp_mute_req -> pb_send_msg_and_resume_home
state 1 : pb_party_uninit -> pb_send_msg_and_resume_home
state 2 : log only (no resume-home)
other   : pb_party_stop_internal  (the limbo path)
```

So message 16 with payload 0 is the full "stop + mute + resume HOME" state; anything outside 0/1 falls to the internal limbo path.

## Addendum 2 — the native party engine module (xParty.rel) calls the service

Among the 170 `.rel` modules, three reference the `xParty` client stub: `PseudoMusicPlayer.rel`, `xMraPlugin.rel` and **`xParty.rel`**. Only `xParty.rel` actually uses the stop method: it declares `xPartyStubMgr::pbk_party_stop(XIF_ConfigPartyStopState)` and calls it from three places:

```text
0x4304   xPartyRel::SingerStopEngine+0x24
0x4958   xPartyRel::ListenerStartFromApp+0x178
0x4e3c   xPartyRel::ListenerStopTransport+0x84
```

`xParty.rel` (xPartyRel) is the native PARTY engine: it exposes `xPartyRel_GetInterface`, `xPartyRelInterface` (vtable `_ZTV18xPartyRelInterface` @0x214a8, mostly `__cxa_pure_virtual`), and a large PXPORT command surface (`stop_party`, `transport_listener_stop`, `party_mwif_singer_stop`, `PXPORT_api_stop`, `SingerStop*`, `ListenerStop*`, `PartyMwIfCmd::SingerStop/ListenerStop`).

So the party middleware module itself calls the bdpprog `xParty` service method; the earlier observation that `CPartyMWIF::xParty` slots (+0x10/+0x18/+0x20) do not match `xXIF_CStubParty` is consistent with `CPartyMWIF` pointing at a different interface (possibly this module interface), which is still to be confirmed.

## Addendum 3 — the AUDIO notify-default resume-home path consults pb_party_mode() and passes a result code

In `pb_aud_pb_notify_default_proc` the value later passed as r2 at the resume-home call site 0x760da4 is **not** a media type: it is a small result/reason code chosen by conditions that include `pb_party_mode()` (0x581398):

```text
0x760d00  bl pb_party_mode   -> moveq r4,#0x25  / movne r4,#0x1f
0x760d4c  bl pb_party_mode   -> moveq r4,#0x24  / movne r4,#0x1f
other branches: r4 = 2, 8, 0x20 (32)
```

And `pb_send_msg_and_resume_home(r0,r1,r2,r3,st5)` (0x592b64) does: `pb_set_home_already_resume_flag(1)`, then `pbk_home_start(r0,r1,r2,r3,st5,0)`, then `_pb_vfdmg_status_update` and `_pb_vfdmg_app_state_update`.

Consequence: the AUDIO-function notify-default path *is* party-aware through `pb_party_mode()` and does route through the shared resume-home helper with the home flag set. Whether that path is the one taken when a PARTY (29) session ends is still an empirical question — but the branch is no longer "media-agnostic": it reads party mode explicitly.

## Addendum 4 — app 72 does not call the xParty XIF stub; it loads a dependency interface named xParty

- `PartyStartStop.rel` does **not** import `xXIF_CStubParty` or `xXIF::GetIF<xXIF_CStubParty>` (only PseudoMusicPlayer.rel, xMraPlugin.rel and xParty.rel do). So `CPartyMWIF::xParty` is not the XIF service stub.
- `PartyStartStop.rel` does declare static locals `_ZZ29___partystartstop_indexfunc_0E10rel_xParty` and `_ZZ29___partystartstop_indexfunc_0E6xParty`, and imports `npCoreDll_GetInterface` and `XRelBase::IndexFunction0_GetInterface`. That indicates the app loads an interface named `xParty` from a REL dependency (the `xParty.rel` module) and stores it in the global the `CPartyMWIF` methods call through.
- No relocation or literal names the global directly (0x1097c); the access is GOT-indirect, consistent with the runtime-loaded pointer.

Tentative (not proven): `CPartyMWIF::xParty` is the interface exported by `xParty.rel` (`xPartyRel_GetInterface` / `xPartyRelInterface`), which itself calls the bdpprog `xParty` service method `pbk_party_stop` (FuncID 0x76). Confirming it needs the indexfunc_0 call site and the interface slot layout.

## Addendum 5 — app 72 names the xParty service (xMINT/xParty) and uses the generic xXIF_CStub::GetInterface

`PartyStartStop.rel` `.rodata` (around 0x6e0a) carries the service-name strings `xMINT/xParty`, `xMB/xMB`, `CautionService/CautionService`, `xFw/xFw`, plus `partyMsg`, `pluginInfo`, `error`, `PartyStartStop`. The REL imports the generic `xXIF_CStub::GetInterface` (not the typed `xXIF_CStubParty` stub).

That reconciles the slot mismatch noted earlier: `CPartyMWIF::xParty` calls slots +0x10/+0x18/+0x20 on an interface obtained generically (a raw function-pointer table for the `xMINT/xParty` service), not the C++ vtable of `xXIF_CStubParty` (where pbk_party_stop sits at +0x6c).

So app 72 does address the xParty service by name — the remaining gap is only mapping its generic-interface slot indices to the service FunctionIDs (0x76 etc.).

## Addendum 6 — the xPartyRelInterface implemented slots are unnamed

`_ZTV18xPartyRelInterface` (0x214a8, address point 0x214b0) has two implemented entries (0x6748 and 0x6a3c) and the rest `__cxa_pure_virtual`. Both addresses resolve only to `$a` mapping symbols — the functions are unnamed in xParty.rel, so their role (and whether they correspond to the +0x10/+0x18/+0x20 slots used by CPartyMWIF) is not established from symbols.

Mapping the generic interface slots to the service FunctionIDs therefore needs disassembly of those two bodies, not symbol lookup. Recorded as open.

## Addendum 7 — the two implemented entries are constructors; the interface is abstract

Disassembly of 0x6748 and 0x6a3c shows constructor-shaped bodies: load a global, `add r2,r2,#8`, `str r2,[r0]`, `bx lr` — i.e. they write a vptr (address point = vtable+8). Every other slot in `_ZTV18xPartyRelInterface` is `__cxa_pure_virtual`.

So `xPartyRelInterface` is an abstract interface class, not an implementation — the object `CPartyMWIF::xParty` points to is somewhere else (a concrete class registered against this interface, or the npCoreDll-style `interface` struct returned by `xPartyRel::GetInterface`). The identification of `CPartyMWIF::xParty` stays **open**; the earlier tentative link to xParty.rel is neither confirmed nor refuted.

## Addendum 8 — CONFIRMED: CPartyMWIF::xParty is the xParty.rel interface struct

`xPartyRel` static `interface` struct at 0x21a14 (192 bytes, 48 pointers, REL-type-23 relocations) matches the CPartyMWIF call slots exactly:

```text
+0x10 -> xPartyRel::ListenerStopMwIf(bool)   (0x34e8)
+0x18 -> xPartyRel::SingerStartMwIf(bool)    (0x3450)
+0x20 -> xPartyRel::SingerStopMwIf(bool)     (0x3410)
```

So `CPartyMWIF::xParty` **is** the interface exported by `xParty.rel`; the slot mismatch with `xXIF_CStubParty` is because app 72 uses this npCoreDll-style interface struct, not the XIF stub vtable.

## Addendum 9 — the full native UI chain to HOME

```text
CPartyMWIF::StopListener          slot +0x10
 -> xPartyRel::ListenerStopMwIf   0x34e8  (GetInstance -> vptr+0x28)
 -> 0x3d34 thunk -> xPartyRel::ListenerStop(bool)  0x3cf0
       stores the flag byte, then PartyMwCmd::SendCmd(1, 0)    (async command)
 -> xPartyRel::ListenerStopTransport  0x4db8  (command handler, no direct caller)
 -> xPartyStubMgr::pbk_party_stop     0x4e3c
 -> bdpprog xParty service FuncID 0x76 -> CParty::pbk_party_stop -> pbk_party_stop
 -> message 16 (state payload) -> dispatcher 0x58c114 index 16 -> pb_party_stop
 -> pb_send_msg_and_resume_home -> home flag + pbk_home_start + VFD updates
```

Same shape for SingerStartMwIf (+0x18) and SingerStopMwIf (+0x20) through their xPartyRel bodies; the stop path is the one that resumes HOME.

## Addendum 10 — triggers inside xParty.rel that reach pbk_party_stop

Three xParty.rel sites call `xPartyStubMgr::pbk_party_stop`:

```text
0x4e3c  ListenerStopTransport         (command handler, no direct caller — async)
0x4958  ListenerStartFromApp          (no direct caller found)
0x4304  SingerStopEngine              (via 3 callers)
```

`SingerStopEngine` (0x42e0): `pbk_party_prepare(2)` -> delay 0x1f4 -> `pbk_party_stop(state=0)` -> `PXPORT_api_stop` -> `req_party_fl_segment(0)`. Its callers: `SingerStopFromApp` (0x4340, itself called only from `xPartyRel::SystemPowerOff` +0x108), `SingerAbortFromMwIfCmd` (0x5400) and `SingerStopFromUnrFromMwIfCmd` (0x5810).

So the state-0 (full stop + HOME) service call is exercised by the power-off path, by the MWIF command abort/stop paths, and by the listener stop transport command.
