# Frank 15 — the native xParty service does not touch the source transaction

2026-12-22 (third bounded batch of this continuation session). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. Accepted inputs already restored and hashed this session (bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186, rootfs 5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755). `pyelftools` + `capstone`. No execution, no CI, no target action, no PCM.

## Question

The previous batch left one discriminant open: is native PARTY activation through `PartyStartStop.rel` (app 72) and its `CPartyMWIF` wrapper a candidate A01 source-acquisition origin, or is it downstream of source selection like BT playback?

## Result — downstream, not an acquisition origin

`CPartyMWIF` is a thin vtable wrapper (`StartSinger` loads the global instance and calls `vtable+0x18` with `r0=1`; the `Register/UnRegister` helpers call other slots). The real surface is the XIF **server** `sXIF_SStubParty` (0x81fbc4 `__CallServerHandler`, 0x81ef8c `__DfcCallServerHandler`, 0x7a39d8 `GetServerIF<...>`) and the `Party` class in `bdpprog` (instance at 0x192a0c8, `Party::GetInterface` 0x8219f8), for example:

```text
Party::pbk_party_singer_start    0x8220b8      Party::pbk_party_stop        0x82210c
Party::pbk_party_prepare         0x822168      Party::config_party_*        0x821c0c..0x821f48
Party::req_mute_set 0x822558      Party::req_volume_set 0x8224a0
Party::info_party_decoded_samples_get 0x822344  Party::req_party_output_samples_directly 0x82227c
Party::req_party_fl_segment 0x822444  Party::info_party_write_buffer_is_full 0x822218
```

Bounded scan of the 372 `Party`/`party`-named functions against 416 source/transition-named symbols yields **12 direct call edges**, all of them already-known power/standby/mute operations — **none** into `pb_funcSwitch_*`, `info_function_of_syscon_set`, `d_ifcon_set_function_syscon`, `info_function_cmd_reply_set` or `ExecuteFunctionChangeRequest`:

```text
pb_party_init                     -> d_ifcon_set_bdv_host_status
pb_party_uninit                   -> d_ifcon_set_playing_music, d_ifcon_set_bdv_host_status, d_ifcon_set_amp_mute_req
pb_party_stop                     -> d_ifcon_set_amp_mute_req
pbk_party_prepare                 -> d_ifcon_set_amp_mute_req
req_party_output_samples_directly -> d_ifcon_set_amp_mute_req
req_party_fl_segment              -> d_ifcon_set_party_status
pb_party_pb_notify_default_proc   -> a_amb_resume_app
pbk_party_listener_start          -> a_amb_resume_app
pb_osc_item_party_volume_control  -> a_psesony_app_cb
pb_osc_item_party_guest_select    -> a_psesony_app_cb
```

The power/standby edges corroborate D-020 exactly (`pb_party_init`/`pb_party_uninit` participate in Auto Standby through `d_ifcon_set_bdv_host_status` / `set_playing_music`). The two `a_psesony_app_cb` edges are the XMB menu item handlers, not a request. `pbk_party_listener_start` → `a_amb_resume_app` is an application **resume**, not a source selection.

Entry shape: `Party::pbk_party_singer_start` and `Party::pbk_party_stop` have exactly two direct callers each, and both are the XIF server dispatcher (`__CallServerHandler` and `__DfcCallServerHandler`). They are **service-side** entries served to X2 clients; there is no internal caller that would make them a host-side source producer.

## Disposition

```text
PartyStartStop.rel (app 72) + CPartyMWIF + xParty service   DOWNSTREAM of source selection
```

Native PARTY start/stop is a service operated **after** the source already is AUDIO, not a way to acquire it. It is therefore **not** an A01 acquisition origin, and `pbk_party_singer_start` must not be used as a source-switch primitive. This closes the candidate family opened in the previous batch as a negative result within the scanned scope (direct BL edges from Party-named functions, .text of the accepted bdpprog).

Consequence for the architecture: the accepted native ingress `PB_MEDIA_AUDIO_PARTY(29)` and its lifecycle are confirmed to be the audio path only — the source layer stays entirely with the transition funnel already mapped (`CAppTransitionController::CheckPermission` → `TransactionCreate`/`ExecuteFunctionChangeRequest` → `PostFunctionChangeRequest`). No route added, no gate changed; all 16 routes, D-001–033, B2-A/B2-B OPEN, Gate C BLOCKED, 0260 intact, 0261 reserved.

## Next discriminant

With the PARTY family now closed as an acquisition origin, the remaining question in scope is whether any **non-XMB, non-DLNA** software path in the accepted image drives the transition funnel at all — i.e. a caller of the funnel that is neither an application-start request made by a UI nor the already-exhausted 21 host app-change producers. The bounded next screen is the callers of `CAppTransitionController::CheckPermission` through the vtable/interface the controller installs (the directed scan found none), which requires resolving the installed interface table rather than a direct `BL`.
