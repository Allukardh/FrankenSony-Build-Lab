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

### Parallel offline receiver qualification — INITIAL CONTROL LAB PASS / product qualification pending

D-026/027/029, introduced by the completed retrospective audit: Shairport Sync 5.6.3 Classic with pinned modern dependencies is the preferred candidate. Integrated static ARMv6 build/version probe and separate FFmpeg 9.1 byte-exact reference decode passed (run 47238240957); full audio streaming and actual Sony-device Linux 2.6.35 compatibility remain unproved. Representative libc fallback on generic Linux 2.6.32 passed only within its separate probe scope. Isolated D-Bus/Avahi/receiver startup, local RAOP resolution and RTSP OPTIONS without PCM passed (#10 47247983671); same receiver survives Avahi outage and republishes (#11 47248820018, fresh NULL-group deferral exercised). See [verified recovery evidence](worklog/2026-12-03-runtime-avahi-recovery-pass-peer-prepared.md). Independent IPv4 wire peer discovery and RTSP OPTIONS passed (#12 47251183534); see [peer evidence](worklog/2026-12-03-runtime-peer-pass-control-prepared.md). Zero-PCM Classic ANNOUNCE/SETUP/TEARDOWN, exclusive ownership and UDP release passed (#13 47252032182); effective D-027 parameters/statistics verified. [Control evidence](worklog/2026-12-04-runtime-control-pass-disconnect-prepared.md). FIN/RST disconnect recovery passed (#14 47329602373), five control cycles with UDP release and zero PCM. See [recovery evidence](worklog/2026-12-04-runtime-fin-rst-pass.md). Classic RSA challenge and encrypted key negotiation passed (#15 47330753243), including negative key-length case and zero PCM. [Evidence](worklog/2026-12-04-runtime-rsa-pass-linux2635-guest-prepared.md). Linux 2.6.35 ARMv6 reference boot/ABI and controlled emulator exit passed (guest #7 CI SUCCESS). [Evidence](worklog/2026-12-04-linux2635-guest-pass-receiver-version-prepared.md). Identical integrated receiver native version-only probe passed (CI #16 47342230728). [Evidence](worklog/2026-12-04-linux2635-native-receiver-version-pass.md). Native legacy D-Bus/Avahi/Shairport startup/local RAOP/OPTIONS zero-PCM qualification PASS (CI #17). Native local session lifecycle including FIN/RST PASS (CI #18). Native Avahi outage recovery PASS (#19 and #23). Parallel CI #23 all five jobs PASS (5m39s log span, no gate changes). Native legacy RSA challenge and encrypted control PASS (#26). Independent native legacy Ethernet discovery and RTSP PASS (#28). Bounded resources and restricted receiver PASS (#30); initial zero-PCM receiver control lab qualification complete within scope. [Evidence](worklog/2026-12-04-linux2635-native-resources-privilege-pass.md). CI #31 exact promoted receiver technical commit all five jobs PASS. Next critical path: native B2-A/B2-B. [Evidence](worklog/2026-12-04-linux2635-native-wire-pass.md). [Evidence](worklog/2026-12-04-linux2635-native-rsa-pass.md). [CI evidence](worklog/2026-12-04-parallel-ci-promotion.md). [Evidence](worklog/2026-12-04-linux2635-native-sessions-pass-avahi-recovery-prepared.md). [Evidence](worklog/2026-12-04-linux2635-native-services-pass-session-prepared.md). [Scope](worklog/2026-12-04-linux2635-native-service-runtime-prepared.md). The native B2-A/B2-B work remains the independent product-integration critical path. No PCM on Frank until B2 and required ownership/cleanup readiness. No deployment approval follows from CI alone. See [integrated qualification evidence](worklog/2026-12-03-integrated-shairport-pass-isolated-startup-prepared.md) and the [audit closure ledger](worklog/2026-12-03-audit-closure-and-corrective-acceptance.md).

### Gate B2-A — automatic real AUDIO source activation — OPEN / ACTIVE OFFLINE

2026-12-11 operator update to D-030: pursue both A01 and A02 as distinct qualification tracks where feasible, A01 primary. Separate offline readiness, physical authorization and comparable observations; select one product ownership route, no automatic fallback. B03 observation preparation in parallel. No change to functional gate criteria. [Qualification and exit guard](worklog/2026-12-11-dual-native-acquisition-qualification-and-b03-exit-guard.md).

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

Do not issue another source-switch probe yet. The following historical transaction sketch is retained; latest mapped paths and remaining discriminants are in the live cursor:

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

Host-origin native app requests and IFCON-origin FunctionService transactions are distinct; legitimate AirPlay admission and effective source completion remain unproved. Network renderer startup and dynamic ASM registration are references, not authorized AirPlay seams.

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

### Gate B2-B — native HOME/product teardown — EXTENSIVE STATIC PATH / COMPLETION PENDING

Accepted native route:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

Do not replace this architecture with CLI `party_stop` plus a guessed/synthetic HOME action.

2026-12-07: normal PBMG UOP8/2/56, MPC52/58/1, AIH/CM, registered RM callback and OSAI exit mapped; AMB pause/resume and conditional same-handle FIFO order established statically. HOME/command acknowledgments not independent driver-exit/restart proof. Physical B2-B validation pending; B2-A legitimate real source acquisition critical. See [migration receipt](worklog/2026-12-07-frank13-migration-checkpoint.md) and [native routes](airplay/NATIVE_ROUTES.md).

### Gate C — first native PCM — BLOCKED

Only after B2 closes, feed the first controlled PARTY LPCM 16-bit stereo / 44.1 kHz stream and validate SOUND EFFECT, speaker distribution, source isolation, stop/flush and stale-audio behavior.

Expected version sequence:

```text
0259 -> historical accepted reset-proof baseline
0260 -> accepted physical selective usb_print + FRANK_OMNI baseline
0261 -> AirPlay integration after Gate B2/C
```

## Later priorities

D-031/032/033 (2026-12-11): finish fully functional AirPlay Classic M16.R.0261 and obtain explicit operator everyday-use acceptance after technical gates. Then consolidate reusable native Core/API and selectively qualify helpful runtimes/toolchains before the next protocol. AirPlay 2 remains next protocol preference; Spotify Connect, legacy and other justified features independently evaluated later. Defer deeper kernel research to a later/end-of-program stage, offline-first with no physical soldering assumed. No new dependencies in 0261; no version assigned to later work. [Post-0261 architecture](architecture/POST_0261_EXTENSIBILITY.md). Do not import old Cherry/DeepSeek builds wholesale.

## Receiver-policy acceptance retained (Reversa Frank 09 reconciliation)

D-015/016/025: verify manual source/HOME override, stale session end, failed acquisition and eligible reconnect/handover without source bounce; include zero-PCM ownership checks before PCM admission where feasible and complete integrated product-policy acceptance before final 0261. No standalone wake gate, no change to B2-A/B2-B/C order. Future Spotify/DLNA not current scope. [Historical review](worklog/2026-12-03-reversa-frank-09-reconciliation.md).

## 2026-12-04 — Frank 12 close / Frank 13 resume readiness

Receiver control laboratory qualification: CI #31 run 47401051647, exact technical commit f8e002333b3d92c3fa274363e4dc2024e8ab9f3b, five jobs SUCCESS (rechecked at migration). Scope: ARMv6 static Shairport 5.6.3, Linux 2.6.35 reference QEMU guest, native services, RSA control, session isolation/UDP cleanup, independent Ethernet discovery, bounded resources and restricted receiver; zero PCM. Not production or physical acceptance. Subsequent host-only oracle revision 5fdbd1a56b580e5c19d5f3320ce20ad46df4e194 has no push workflow run; recorded local 10/10 PASS, including 4096 abstract event sequences. Exact committed blob c9298cdc5a6f150664d09cd4ee8a2a8a0cb9a997 rechecked. See [latest oracle and registration evidence](worklog/2026-12-04-b2-native-app-registration-and-oracle-hardening.md).

B2-A remains open: native framework queue, ASM admission, FunctionService active-input branch, XIF/RM/IFCON paths mapped; original network renderer shows genuine software-origin startup, but legitimate AirPlay-to-AUDIO requester and effective physical completion are unproved. Dynamic ASC registration is not a grant of system-managed requester identity. Target-only route normal IFCON dispatcher no-op in stock code; playback-only route still closed. Direct IFCON GET reads driver buffer, not fresh physical query. B2-B remains open: PARTY app-change worker and native HOME path mapped, but same-app source changes cannot rely on app-ID notification and lower resource release/actual HOME completion unproved. No synthetic keys, fabricated IDs, raw setters, direct state writes or competing playback owner. Manual source/HOME wins; stale sessions may not reclaim source or issue HOME. Gate C blocked; 0261 reserved. See [live cursor](CHAT_HANDOFF.md) for exact next discriminants and linked worklogs.

Canonical corrected firmware backup: [Drive file](https://drive.google.com/file/d/1MRGZrLiqkbAWzZVL_GGIs9IDCWhUyMHr/view), named UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip in Drive (operator's recovered original _2.zip). Size 107024599, SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb confirmed in [previous full-download verification](worklog/2026-12-03-0260-drive-backup-confirmed-and-runtime-option-fix.md); folder metadata rechecked at migration, no new full download/hash. Hash, not filename, distinguishes failed unsuffixed package. Exact accepted comparison of newly traced stock modules remains pending, not a missing-backup blocker. Historical refs rechecked unchanged. No device action or firmware changes. Previous live cursor preserved immutably at [Frank 12 final engineering checkpoint](https://github.com/Allukardh/FrankenSony-Build-Lab/blob/8ef3ca478cbcc13611ee5cadf3334560b126c60d/docs/CHAT_HANDOFF.md).

## 2026-12-04 — Frank 13 exact accepted extraction and descriptor boundary

[Detailed evidence](worklog/2026-12-04-frank13-accepted-image-and-native-descriptor-boundary.md). Fresh full Drive backup download locally rehashed (SHA256/MD5/CRC and decoded 4.bin/rootfs/kernel all canonical); eight X2 modules exactly match recorded hashes, including xParty, xRendererActivator, xMediaRendererAdaptor and xMraPlugin. Exact accepted hsinchuReg.xdb linked records corroborate packaged default MINT-X/xMRA/PluginName -> xMINT/xMraPlugin (not live runtime selection). Exact libX2 shows system-manager dynamic registration copies 348-byte xAppEntry; GetAppEntry includes dynamic records, GetAppEntryData scans only static 368-byte descriptors. GetRequestorID uses the latter and immediately reads policy field +0x164. Registration is not full descriptor admission. No legitimate AirPlay source seam yet; B2-A/B2-B open, C blocked. CI #31 exact technical SHA five jobs rechecked; no new code/CI or hardware action.

## 2026-12-07 — Native route registry and permission discriminator

Operator directs preservation and comparative selection of native alternatives (D-030). [Living registry](airplay/NATIVE_ROUTES.md) indexes acquisition/observation/teardown with stable IDs, evidence, scope, selection rationale and discriminants; closed failed scopes preserved, not runtime failover. [Static evidence](worklog/2026-12-07-b2-native-route-catalog-and-permission-discriminant.md): accepted libX2 re-extracted; parsed requester +0x64 distinct from previous context +0x68 and target; target14 not specially denied by inspected CheckPrev/Target branches but native player/closed-gate/shutdown checks remain; TransactionCreate uses RequestorEntry and static previous descriptor; transaction reload is deferred replay, not proven fresh init. Investigative priority A01 with A02/A03 complementary; no product seam chosen. B2-A/B2-B OPEN, C BLOCKED. No code, CI, firmware or device changes.

## 2026-12-07 — Frank 13 close / Frank 14 resume readiness

[Migration receipt](worklog/2026-12-07-frank13-migration-checkpoint.md). Prior cursor preserved immutably; live cursor compacted. B2-A legitimate software-origin acquisition critical; B2-B extensive static chain and conditional HOME order mapped, independent resource retirement/restart and physical acceptance pending. All 16 routes retained, no gate closure; C blocked, 0261 reserved, corrected 0260 intact. No new technical source, tests, CI or device action. Resume [single cursor](CHAT_HANDOFF.md).

## 2026-12-22 — operator clarification: manual source selection is native

The operator confirmed that output selection on the Frank is always manual (FUNCTION key) and that the only automatic selection is TV via HDMI-CEC. Automatic AUDIO acquisition is withdrawn: D-013 superseded, Gate B2-A closed by policy, all acquisition routes kept as historical evidence. AirPlay is used after a manual AUDIO selection. Remaining milestone path: **B2-B native teardown -> Gate C (PCM) -> Shairport 5.6.3 integration + native PARTY UI/metadata + D-026 volume -> M16.R.0261**. See [evidence](worklog/2026-12-22-frank15-operator-clarification-manual-source-selection-and-session-end.md).
