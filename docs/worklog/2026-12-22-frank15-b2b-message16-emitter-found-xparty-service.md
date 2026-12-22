# Frank 15 — B2-B: message 16 emitter found (pbk_party_stop) and it is reachable through the xParty XIF service

2026-12-22 (continuing the B2-B batch). Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b; work branch `agent/deepseek-frank-continuation-2026-12-22`. Accepted bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186. Static only.

## Result — the emitter of message 16 is `pbk_party_stop`

`pbk_party_stop` @ 0x5831b4 (92 bytes) is the sender of playback message **16** (the index whose dispatcher branch is `pb_party_stop` → `pb_send_msg_and_resume_home`):

```text
0x5831c8  mov  r1, #1
...
0x5831e8  ldr  r0, [r3]        ; playback app handle (global 0x18e3a38)
0x5831ec  add  r1, r1, #0xf    ; r1 = 0x10  (message 16)
0x5831f0  mov  r3, #4
0x5831f4  bl   c_app_send_msg
0x5831f8  mov  r0, r4          ; 0
```

(Note the id is computed as `1 + 0xf`, not written as a literal — which is why the earlier immediate scan missed it.)

Callers of `pbk_party_stop` (direct/PLT scan of bdpprog `.text`), exactly two:

```text
0x005c520c  pb_osc_item_stop_select+0x27c          ; on-screen "stop" item
0x0082649c  CParty::pbk_party_stop+0x144           ; the xParty service handler
```

`pbk_party_singer_start` (0x58313c) has two callers as well: `_playback_cli_party_singer+0x4` (CLI) and `CParty::pbk_party_singer_start+0x54` (service).

## Why this matters for B2-B

- The **native stop-with-HOME** (message 16 → `pb_party_stop` → `pb_send_msg_and_resume_home`) is reached from two software origins: the on-screen stop item, and the **xParty XIF service method** `pbk_party_stop` (`sXIF_SStubParty` / `Party`, handler path `CParty::pbk_party_stop`).
- The **limbo** path is the CLI's: `pb_party_send_stop_internal_msg` sends 0x16 = **22** → `pb_party_stop_internal` (no resume-home).
- So the native system already offers a service-level way to end PARTY that cleans up **and** resumes HOME — the same one the native PARTY UI (app 72, `CPartyMWIF`) uses. That is the B2-B seam candidate: the XIF service call, not a new mechanism.

Open next: confirm the xParty service method mapping and whether calling it from an AirPlay-side client is legitimate under the project rules (it is a served XIF method, not a fabricated event, but the caller identity/permission and the exact method for the native UI's "stop listener" are not yet bound in this scan).

No physical action, no PCM, no CI, no gate change; 0260 intact, 0261 reserved, Gate C blocked pending B2-B.

## Addendum — the service handler chain carries no permission check

```text
Party::pbk_party_stop        0x82210c (92)   log via sLogger -> CParty::GetInstance -> tail-call
CParty::pbk_party_stop       0x826358 (608)  log/snprintf only -> bl pbk_party_stop at 0x82649c
pbk_party_stop               0x5831b4 (92)   builds message 16 -> c_app_send_msg
```

No permission or identity check appears in this chain — only logging and forwarding. The remaining question is therefore not authorization inside the handler but whether a client that is not an X2 application can legitimately attach to the served `xParty` XIF interface, and which service method the native PARTY UI (app 72, `CPartyMWIF::{StartSinger,StopSinger,StopListener}`) actually calls.
