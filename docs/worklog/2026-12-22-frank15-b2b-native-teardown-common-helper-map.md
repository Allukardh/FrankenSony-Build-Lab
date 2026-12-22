# Frank 15 — B2-B: the native "stop and resume HOME" helper and who calls it

2026-12-22 (eighth bounded batch of this continuation session; first after the operator's 2026-12-22 clarification that closed B2-A by policy). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. Accepted bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186. `pyelftools` + `capstone`; static only.

## Question

B2-B is now the next gate: after a session ends the Frank must return to a normal state. The CLI `party_stop` path is known to leave the `playback` application paused (the `NOT.USE`/HOME-blocked limbo). Which native path actually performs "stop + resume HOME", and who invokes it?

## Result

`pb_send_msg_and_resume_home` @ 0x592b64 (size 96) in bdpprog is the **common native helper** — it has about **50 direct callers** across every playback family: `pb_bd_normal_stop_key_proc`, `pb_cd_normal_stop_key_proc`, `pb_dvd_*`, `pb_jpeg_*`, `pb_mov_*`, `pb_vcd_*`, `pb_radio_normal_return_key_proc`, `pb_dlna_stop_key_proc` / `pb_dlna_return_key_proc`, `dlna_streaming_forced_terminate`, `pb_bluetooth_stop`, `pb_ipod_*`, `pb_system_key_proc` (several sites), `pb_osc_item_*`, `pb_one_touch_play_proc`, `pb_misc_pre_trayin/trayout_msg_proc`, `pb_warn_msg_proc`, `pb_parent_ctrl_*`, `pb_stop_finish_with_pause_state`, `pb_normal_parse_resume_stop`, `pb_hdm_play_target_msg_proc`, `pb_start_playback_fail_proc`, `pb_buildin_demo_pbc_stt_proc`, `pb_playback_dmr_tmout_return_xmb_proc` — and, relevant here, the **AUDIO** and **PARTY** paths below.

Two sibling helpers exist with the same signature family: `pb_resume_home_with_param` 0x592bc4 (96) and `pb_resume_home` 0x59f884 (128); no direct caller found for either in this scan, so the shared entry is the `pb_send_msg_and_resume_home` one.

### AUDIO's own notify-default chain

```text
pb_notify_proc 0x59ce08 (+0x27c)
  -> pb_aud_notify_proc 0x760f58 (212)
  -> pb_aud_notify_default_proc 0x760ed8 (128)
  -> pb_aud_pb_notify_default_proc 0x760548 (2440)
       -> pb_send_msg_and_resume_home  call @ 0x760840   (guarded: dlna status == 2; media type read via a_pb_get_play_media_type; args r2=0x1e)
       -> pb_send_msg_and_resume_home  call @ 0x760da4
```

The function contains no comparison against media type 29 and no direct reference to a `party` symbol: it is a generic AUDIO-function notify handler, so whether PARTY (media 29) reaches one of those two call sites is **not** established here.

### PARTY paths

- `pb_party_stop` @ 0x5815c4 (464) calls `pb_send_msg_and_resume_home` at 0x581750. It has a **single** direct caller, an unnamed body at 0x58c5e8 inside the `_ipod_start` region (nearest-symbol attribution only — not a verified containing symbol).
- The CLI stop path is different and is the known limbo: `_playback_cli_party_stop` 0x58d328 → `pb_party_send_stop_internal_msg` 0x5814c0 → `pb_party_stop_internal` 0x5814ec — none of them calls `pb_send_msg_and_resume_home`.
- Other PARTY entry points exist and must not be conflated: `pbk_party_stop` 0x5831b4 (92), `Party::pbk_party_stop` 0x82210c, `CParty::pbk_party_stop` 0x826358.

## What this means for B2-B

- The native "stop + resume HOME" primitive is **shared and ubiquitous**; the AUDIO function itself has a notify-default path that invokes it, and one PARTY-specific `pb_party_stop` does too.
- The CLI limbo is explained: the CLI path never calls the helper.
- Still open and concrete: **whether the end of a PARTY playback (media 29) natively reaches a `pb_send_msg_and_resume_home` call site** (the AUDIO notify-default branch, or `pb_party_stop`'s unnamed caller). That is the next discriminant and it is static: follow `a_pb_get_play_media_type` through `pb_aud_pb_notify_default_proc` and identify the unnamed caller at 0x58c5e8.

No physical action, no PCM, no CI, no route or gate change; 0260 intact, 0261 reserved, Gate C blocked pending B2-B.

## Addendum — attribution of the pb_party_stop caller

The single caller of `pb_party_stop` at 0x58c5e8 is **not** inside `_ipod_start`: that symbol is 0x58bf84 with size 400 (ends 0x58c114). A prologue scan of the 0x400 bytes before 0x58c5e8 found no `push {…, lr}` boundary, so the containing function body starts further back than that window and remains unnamed in this scan. Attribution is therefore open: it is an unnamed region after `_ipod_start`, not the ipod start body.

Also noted: `pb_aud_pb_notify_default_proc` reads `a_pb_get_play_media_type` once (0x760828) and passes a value in r2 to `pb_send_msg_and_resume_home` at 0x760840 (r2=0x1e, plus dlna-status guard) and at 0x760da4 (r2=r4, value not traced here). The function has **no** comparison against media 29, so the question "does PARTY (29) end reach this call site" cannot be answered from a constant test; it depends on the traced caller paths.

## Addendum 2 — the unnamed caller is the playback message dispatcher; there is a native party-stop message branch

Prologue scan: the caller at 0x58c5e8 lives in a function that starts at **0x58c114** (the `push {r4, r5, r6, r7, r8, lr}` immediately after `_ipod_start` ends at 0x58c114). Its calls identify it as the **playback application message dispatcher**: it calls `playback_app_process_msg_event` (0x5901b4), `pb_sema_lock`, and dispatches to `pb_acfg_msg_proc`, `pb_scom_msg_proc`, `pb_warn_msg_proc`, `pb_ipod_auth_msg_proc`, `pb_ipod_notify_msg_proc`, `pb_function_xmb_control_msg_proc`, `_ipod_start`.

Party branches inside that dispatcher:

```text
0x58c5dc  bl pb_party_singer_start
0x58c5e4  ldr r0,[r4]        ; message word 0
0x58c5e8  bl pb_party_stop                 -> pb_send_msg_and_resume_home (stop + HOME)
0x58c5f0  bl pb_party_stop_internal        -> the limbo variant (no resume-home)
0x58c5fc  bl pb_normal_update_party_singer_name
```

So the native message space has a **party stop that cleans up and resumes HOME** (`pb_party_stop`) distinct from the internal-only variant that leaves the known limbo. That is the B2-B seam candidate: a native message, not a new mechanism.

Open next: identify the exact message id selecting the 0x58c5e4 branch and which component emits it natively; then decide whether it can be produced through an existing sender API without fabricating events or borrowing identity.

## Addendum 3 — message id 16 is the party-stop-with-HOME branch; emitter not yet identified

The dispatcher at 0x58c114 switches on the incoming message id: `cmp r6,#0x2d` then `ldrls pc,[pc,r6,lsl #2]` with a **46-entry** jump table at **0x58c194** (absolute addresses baked in the file). Decoded entries relevant to PARTY:

```text
index 15 (0x0f) -> 0x58c5dc  pb_party_singer_start
index 16 (0x10) -> 0x58c5e4  pb_party_stop              (stop + resume HOME)
index 22 (0x16) -> 0x58c5f0  pb_party_stop_internal     (limbo variant, no resume-home)
index 20 (0x14) -> 0x58c5f8  pb_normal_update_party_singer_name
index 37 (0x25) -> 0x58c5c8  pb_function_xmb_control_msg_proc
index 14 (0x0e) -> 0x58c5d4  _ipod_start
```

Control: `pb_party_send_stop_internal_msg` (0x5814c0) sends message **0x16 = 22** through `c_app_send_msg` (`mov r1,#0x16` at 0x5814d8) — exactly the index whose branch is `pb_party_stop_internal`, the limbo path. The CLI uses that sender. So message **16** is the branch that gives stop + HOME, and the CLI sender is the message 22 one.

Emitter search for id 16: a scan of every `c_app_send_msg` call for an immediate `mov r1,#0x10` yields exactly **one** candidate — 0x4dfeb0 in `a_cfg_monitor_scom_nfy` — which is not confirmed to target the playback message queue. The native emitter of message 16 is therefore **not identified yet**; it likely goes through the `playback_send_msg(struct*)` path rather than a literal-id call. `pb_party_stop_send_data` (0x581b64) is not a sender (it only clears a byte at a global +0x15).

Open: locate the emitter of message 16 (and whether it is reachable from an existing legitimate API), and the payload word it passes in r0 (`ldr r0,[r4]` at 0x58c5e4).

## Addendum 4 — the id travels inside the message struct, not as a call argument

`playback_send_msg(stack*)` (0x58bcdc, 176) calls `c_app_send_msg(handle, r1, struct, len, …)` where `r1` is a flag set to 0, 1 or 5 depending on `d_is_bdp69g_model()` and on a field at `[r4+8]`, and the third argument is the caller struct (`r2 = r4`). So the message id is **a field of the struct**, not a literal call argument — which is why the immediate `mov r1,#0x10` scan found only one unrelated candidate.

Consequence for the emitter search: it has to look for the struct builders (stores of the id into the message struct) rather than for call-argument immediates. Open, no conclusion yet.

## Addendum 5 — the dispatcher is registered by a_playback_init into a handler table

The dispatcher address 0x58c114 appears once as a literal (VA 0x58bf60, in the pool after the function ending at 0x58bf44) and is loaded by `a_playback_init` at 0x58be9c (`ldr r3,[pc,#0xbc]`), stored at `[r4+0x2c]` together with sibling handlers ([r4+0x24], +0x28, +0xa0, +0xa4, +0xa8, +0xac). So 0x58c114 is installed as the playback message handler at init.

`playback_send_msg` has only five callers: two in `_playback_show_function_switch20_pre_proc`, one literal self-reference, `pb_one_touch_play_proc` and `pb_jpeg_normal_next_key_proc`. The party-stop emitter therefore still has to be found among the struct builders / the app message framework, not among the literal-id calls.
