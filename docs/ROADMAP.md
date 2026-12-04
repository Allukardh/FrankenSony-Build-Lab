# Frank roadmap

> **AUDIT CLOSED / OFFLINE ENGINEERING RELEASED:** see [closure ledger](worklog/2026-12-03-audit-closure-and-corrective-acceptance.md) and [live cursor](CHAT_HANDOFF.md). All remaining gates retain their evidence requirements.

## Documentation continuity — permanent process

Resume via [START_HERE.md](../START_HERE.md) and the single [CHAT_HANDOFF.md](CHAT_HANDOFF.md). FRANK_CONTINUITY_LOG remains permanent causal history. This roadmap records milestones, not an alternate live cursor.

## Priority 0 — M16.R.0259 reset-proof baseline — CLOSED / PHYSICAL PASS

Historical accepted predecessor:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

Root telnet, quiet UART, persistent Sony CLI, AC cold boot and Factory Init survival remain the inherited reset-proof foundation.

## Priority 1 — M16.R.0260 selective CLI + FRANK_OMNI — CLOSED / PHYSICAL PASS

Accepted corrected same-version artifact:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI_2.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Accepted model:

```text
bp2012somt80 -> right5 / boot
omni         -> right0 / FRANK_OMNI immediately
omni         -> right5 / boot immediately
```

Physical toggle/whoami sequence passed. No second OMNI password, timestamp challenge or helper. `usb_print` remains selectively persistent; `d_diag_printf` remains normally quiet.

Post-login note: an immediate first `whoami` can race a short settling window. A second `whoami` before any `omni` returns `boot`; `omni` works as first command; waiting >5 seconds makes the first `whoami` return `boot`. Treat this as timing/settling, not an ACL defect.

The physically failed first 0260 artifact remains superseded:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
DO NOT USE
```

## Priority 2 — AirPlay Classic native integration — ACTIVE OFFLINE

Gate A is already CLOSED/PASS:

```text
FUNCTION_OF_SYSCON
TV    = 4
AUDIO = 9
```

Accepted product policy:

```text
real AirPlay activation -> automatically select AUDIO(9)
normal end while AirPlay owns AUDIO -> native PARTY cleanup + HOME/PSESONY
manual source/HOME choice -> user wins
```

### Gate B1 — observable native PARTY lifecycle, zero PCM — PHYSICAL PASS (scoped)

Physically proved:

```text
AUDIO(9)
 -> PARTY sample-rate enum 1 / 44.1 kHz
 -> listener start
 -> native Sony PARTY media-29 UI appears
 -> internal PARTY lifecycle active
 -> internal PARTY stop
 -> native PARTY UI disappears
 -> listener can start again
```

Inferred logical state (not direct state readback or lower-resource release proof):

```text
IDLE -> LISTENER -> IDLE
```

No PCM was sent.

Important scope correction: CLI `party_stop` is **not** the product-level disconnect path. It ends internal PARTY playback and pauses the `playback` app without resuming `PSESONY`. Product teardown must use the Sony native PARTY cleanup + HOME resume path.

### Native PARTY UI — ACCEPTED / STATIC + PHYSICAL PASS

`PB_MEDIA_AUDIO_PARTY=29` is the primary AirPlay presentation architecture. Physical testing proved the real Frank shows and clears Sony PARTY UI without PCM. Native metadata/state widgets remain the preferred presentation surface; custom FrankenSony UI is fallback only.

### Parallel offline receiver qualification — ACTIVE

D-026/027/029, introduced by the completed retrospective audit: Shairport Sync 5.6.3 Classic with pinned modern dependencies is the preferred candidate. Integrated static ARMv6 build/version probe and separate FFmpeg 9.1 byte-exact reference decode passed (run 47238240957); full receiver session and actual old Sony Linux 2.6.35 compatibility remain unproved. Representative libc fallback on generic Linux 2.6.32 passed only within its separate probe scope. Isolated D-Bus/Avahi/receiver startup, local RAOP resolution and RTSP OPTIONS without PCM passed (#10 47247983671); same receiver survives Avahi outage and republishes (#11 47248820018, fresh NULL-group deferral exercised). See [verified recovery evidence](worklog/2026-12-03-runtime-avahi-recovery-pass-peer-prepared.md). Independent IPv4 wire peer discovery and RTSP OPTIONS passed (#12 47251183534); see [peer evidence](worklog/2026-12-03-runtime-peer-pass-control-prepared.md). Zero-PCM Classic ANNOUNCE/SETUP/TEARDOWN, exclusive ownership and UDP release passed (#13 47252032182); effective D-027 parameters/statistics verified. [Control evidence](worklog/2026-12-04-runtime-control-pass-disconnect-prepared.md). FIN/RST disconnect recovery passed (#14 47329602373), five control cycles with UDP release and zero PCM. See [recovery evidence](worklog/2026-12-04-runtime-fin-rst-pass.md). Classic RSA challenge and encrypted key negotiation passed (#15 47330753243), including negative key-length case and zero PCM. [Evidence](worklog/2026-12-04-runtime-rsa-pass-linux2635-guest-prepared.md). Linux 2.6.35 ARMv6 reference boot/ABI and controlled emulator exit passed (guest #7 CI SUCCESS). [Evidence](worklog/2026-12-04-linux2635-guest-pass-receiver-version-prepared.md). Identical integrated receiver native version-only probe passed (CI #16 47342230728). [Evidence](worklog/2026-12-04-linux2635-native-receiver-version-pass.md). Native legacy D-Bus/Avahi/Shairport startup/local RAOP/OPTIONS zero-PCM qualification PASS (CI #17). Native local session lifecycle including FIN/RST PASS (CI #18). Native Avahi outage recovery PASS (#19 and #23). Parallel CI #23 all five jobs PASS (5m39s log span, no gate changes). Native legacy RSA challenge and encrypted control PASS (#26). Independent native legacy Ethernet discovery and RTSP PASS (#28). Bounded resources and restricted receiver PASS (#30); initial zero-PCM receiver control lab qualification complete within scope. [Evidence](worklog/2026-12-04-linux2635-native-resources-privilege-pass.md). Next critical path: native B2-A/B2-B. [Evidence](worklog/2026-12-04-linux2635-native-wire-pass.md). [Evidence](worklog/2026-12-04-linux2635-native-rsa-pass.md). [CI evidence](worklog/2026-12-04-parallel-ci-promotion.md). [Evidence](worklog/2026-12-04-linux2635-native-sessions-pass-avahi-recovery-prepared.md). [Evidence](worklog/2026-12-04-linux2635-native-services-pass-session-prepared.md). [Scope](worklog/2026-12-04-linux2635-native-service-runtime-prepared.md). The native B2-A/B2-B work remains the independent product-integration critical path. No PCM on Frank until B2 and required ownership/cleanup readiness. No deployment approval follows from CI alone. See [integrated qualification evidence](worklog/2026-12-03-integrated-shairport-pass-isolated-startup-prepared.md) and the [audit closure ledger](worklog/2026-12-03-audit-closure-and-corrective-acceptance.md).

### Gate B2-A — automatic real AUDIO source activation — OPEN / ACTIVE OFFLINE

Two partial routes have been physically closed:

```text
1. func_switch 9
   -> target-function setter only
   -> TV stayed TV / FunctionStatus stayed 0x04
   -> CLOSED

2. func_sw20_input_switch 5
   -> AUDIO playback/UI presentation appeared
   -> front-panel remained TV
   -> FunctionStatus stayed 0x04
   -> CLOSED as real source switch
```

The SW20 experiment also cleared the abnormal post-laboratory HOME/`NOT.USE` ownership state, supporting the distinction between playback/UI ownership and the real SYSCON function.

#### Historical transition sketch — live cursor governs next work

Do not issue another source-switch probe yet. Reverse the normal Sony FUNCTION transaction end-to-end:

```text
FunctionCommand
 -> host processing / callback dispatch
 -> FunctionCommand-to-FunctionStatus mapping
 -> playback/UI transition
 -> command reply
 -> effective SYSCON FunctionStatus commit
 -> VFD/front-panel update
 -> final UI/function callbacks
```

Relevant surface includes:

```text
pb_funcSwitch_init
pb_funcSwitch_cmd_ifcon_cb
pb_funcSwitch_type_ifcon_cb
pb_func_trans_refresh_proc
info_function_of_syscon_set
info_function_of_syscon_with_factor_set
info_function_cmd_reply_set

a_psesony_function_switch_cb
a_psesony_function_ifcon_changed_cb
a_psesony_function_cmd_changed_cb

d_ifcon_get_function_cmd_directly
d_ifcon_reply_function_cmd
d_ifcon_set_function_syscon
```

Determine whether a host/software-initiated Sony-native request primitive drives the same full transaction as the physical FUNCTION behavior, or whether normal switching is fundamentally initiated by IFCON/SYSCON and acknowledged by the host.

A future physical PASS must make all three agree:

```text
screen/UI              AUDIO
front-panel/VFD        AUDIO
FUNCTION_OF_SYSCON     0x09
```

and must leave ordinary HOME/FUNCTION controls normal.

Permanent context:

```text
docs/FRANK_CONTINUITY_LOG.md
```

Current exact checkpoint:

```text
docs/CHAT_HANDOFF.md
```

### Gate B2-B — native HOME/product teardown — STATIC REQUEST PATH / COMPLETION PENDING

Accepted native route:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

Do not replace this architecture with CLI `party_stop` plus a guessed/synthetic HOME action.

Physical B2-B validation remains pending until B2-A real source activation is understood well enough to begin from a clean, intentional state.

### Gate C — first native PCM — BLOCKED

Only after B2 closes, feed the first controlled PARTY LPCM 16-bit stereo / 44.1 kHz stream and validate SOUND EFFECT, speaker distribution, source isolation, stop/flush and stale-audio behavior.

Expected version sequence:

```text
0259 -> historical accepted reset-proof baseline
0260 -> accepted physical selective usb_print + FRANK_OMNI baseline
0261 -> AirPlay integration after Gate B2/C
```

## Later priorities

After AirPlay Classic, independently evaluate remaining legacy features, then AirPlay 2, then other justified modern media/network features. Do not import old Cherry/DeepSeek builds wholesale.

## Receiver-policy acceptance retained (Reversa Frank 09 reconciliation)

D-015/016/025: verify manual source/HOME override, stale session end, failed acquisition and eligible reconnect/handover without source bounce; include zero-PCM ownership checks before PCM admission where feasible and complete integrated product-policy acceptance before final 0261. No standalone wake gate, no change to B2-A/B2-B/C order. Future Spotify/DLNA not current scope. [Historical review](worklog/2026-12-03-reversa-frank-09-reconciliation.md).
