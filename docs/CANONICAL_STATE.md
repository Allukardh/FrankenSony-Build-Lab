# Frank — canonical current state

**Date:** 2026-09-14  
**Device:** Sony BDV-E2100 “Frank”  
**Accepted physical firmware:** **M16.R.0260 corrected replacement — PHYSICAL PASS / CLOSED**  
**Historical accepted predecessor:** M16.R.0259 reset-proof baseline  
**Gate A v5:** **PHYSICAL PASS / CLOSED**  
**Gate B1 CLI-tree preflight:** **PHYSICAL PASS / CLOSED**  
**Gate B1 lifecycle:** **ACTIVE — first listener start/UI proof passed; full IDLE→LISTENER→IDLE capture still pending**  
**PARTY UI architecture:** **STATIC PASS + PHYSICAL UI PASS (partial) — native media-29 screen appeared with zero PCM**  
**Gate B2:** **PENDING — automatic AUDIO(9) activation + HOME return, zero PCM**  
**Gate C:** **BLOCKED until source/lifecycle policy gates pass**

> Restart from `docs/worklog/2026-09-14-m16r0260-physical-acceptance.md`, then `docs/worklog/2026-09-14-airplay-auto-audio-source-policy.md`, then `docs/worklog/2026-09-14-gateB1-omni-cli-tree-preflight.md`, then `docs/worklog/2026-09-14-airplay-product-behavior-research.md`, then `docs/worklog/2026-09-14-party-native-ui-product-capability-proof.md`, then `docs/worklog/2026-09-14-gateB1-party-lifecycle-attempt1-ui-physical-proof.md`. Do not reopen the 0260 CLI/OMNI workstream or Auto-Standby architecture without contradictory physical evidence.

## 1. Accepted physical baseline — M16.R.0260

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Accepted components:

```text
bdpprog size    25946932
bdpprog SHA256  2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
rootfs size     77791232
rootfs SHA256   5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
4.bin size      80972848
4.bin SHA256    bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
kernel SHA256   1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Updater members:

```text
8fc4375c398046eec2cb5fb686e8c9f7f90259dd89770450102e9c264d7cdb13  UPDATE/MSB16-FW.BIN     82810144
2eb61dcb26e730db58b1510a6aed4de471d416e80c258774065d8b76ce699984  UPDATE/MSB16-FW.ID      160
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN  26424128
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID   160
main XOR-u64 0xe933d723a7e10b7f
MB XOR-u64   0xfbe68d5997ae0de3
```

All decoded updater versions are `M16.R.0260`.

## 2. Accepted CLI architecture

Normal login:

```text
Ctrl+C
Password: bp2012somt80
right5 / boot
```

Selective output remains:

```text
cli_boot_print_str -> SerPrintStr
usb_print fd>=0    -> original write(fd,buffer,len)
usb_print fd<0     -> SerPrintStr(buffer)
d_diag_printf      -> normally quiet
```

`log_stop` / `log_stop_fn` remain temporary diagnostic-output controls. Global kernel/UI/playback flood remains disabled.

OMNI toggle:

```text
right5 / boot --omni--> right0 / FRANK_OMNI
right0 / FRANK_OMNI --omni--> right5 / boot
```

No second password, no timestamp challenge, no host helper, no NAND/fast-init state. FRANK_OMNI is RAM/session-only.

Physical acceptance sequence:

```text
Command>omni
Access right change successful!
Command>whoami
FRANK_OMNI
Command>omni
Access right change successful!
Command>whoami
boot
```

Result: **PHYSICAL PASS**.

## 3. Post-login timing quirk

One immediate `whoami` issued directly after the first `Command>` produced a one-time `Invalid command`. This is a short post-authentication settling/timing quirk, not an ACL/OMNI defect. Operationally, allow a few seconds after the initial `Command>` before an initial `whoami` if deterministic output is desired. No patch is justified.

## 4. Corrective history

The first 0260 artifact:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
```

is **PHYSICAL FAIL / SUPERSEDED / DO NOT USE**. It patched only the late `_search_tbl()` ACL filter. Accepted corrected 0260 added the right0-universal exception to the early block at:

```text
VA   0x00F7EA08..0x00F7EA27
file 0x00F76A08..0x00F76A27
```

The late block at file `0x00F76CB8..0x00F76CD7` remains the approved right0-universal implementation. Offline A/B rebuild and independent audit covered both ACL paths.

Older superseded candidate:

```text
SHA256 36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
DO NOT USE
```

## 5. Historical predecessor — M16.R.0259

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

0259 remains the historical accepted reset-proof baseline that established persistent root telnet, quiet UART, persistent Sony CLI, AC cold boot and Factory Init survival. Its kernel policy and direct CLI-TX architecture are preserved in accepted 0260.

## 6. AirPlay accepted architecture and source policy

Gate A remains CLOSED/PASS:

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = 4
AUDIO = 9
```

Accepted native audio target:

```text
AirPlay/Shairport PCM
 -> PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

Accepted activation behavior:

```text
real AirPlay playback activation
 -> automatically select Sony AUDIO
 -> require FunctionStatus = 9
 -> enable/start PARTY audio path
```

Mere discovery/pre-connection must not steal the current source.

Accepted disconnect behavior:

```text
if AirPlay still owns AUDIO when session really ends
 -> stop/flush PARTY cleanly
 -> return Frank to HOME
```

Manual source selection remains authoritative. If the user deliberately leaves AUDIO while AirPlay is active, the backend must not force AUDIO back; stop/flush PARTY and end/drop the AirPlay playback session when practical. A later teardown of that revoked session must not send Frank HOME.

Pause/seek/track gaps are not disconnects and must not cause source bouncing or HOME return.

## 7. Gate B1 — PARTY lifecycle/source stability, zero PCM

The CLI-tree preflight is **PHYSICAL PASS / CLOSED**.

Physical proof:

```text
root -> app             PASS
app -> playback         PASS
playback -> party       PASS
```

Visible controls include:

```text
party_listener_start
party_stop
get_party_state
party_set_sample_rate
```

`party_data_send` is visible but remains prohibited in Gate B1.

### First lifecycle attempt / first physical UI proof

Accepted evidence capture:

```text
file    saida(20260915-005815)
size    6652
MD5     b1a0e27069d2ea93ec495c45661649a2
SHA256  971bdefd36ae7a1e8524bdd0950fe7f8e48e8a1caf882c025acae27be4203c92
```

The earlier `saida(20260915-004219)` was explicitly withdrawn by the operator and must be ignored.

Attempt 1 physically proved:

```text
initial source AUDIO / 0x09              PASS
party_set_sample_rate 1                  returned without visible fault
party_listener_start                     returned without crash/reboot
PCM/data send                             NONE
native Sony PARTY UI                      PHYSICAL PASS
```

Immediately after `party_listener_start`, the TV left the plain AUDIO screen and displayed Sony PARTY elements with no PCM payload:

```text
upper-left:  musical-note icon + "PARTY Host"
upper-right: musical-note icon + "Main" + "S24.6Mbps" (operator transcription)
```

This is the first physical proof that native `PB_MEDIA_AUDIO_PARTY=29` owns a Sony playback presentation on Frank.

The lifecycle itself is not yet closed because the capture ended after listener start. The attempt did not visibly capture:

```text
initial IDLE
post-start LISTENER
source 0x09 during listener
party_stop
final IDLE
source 0x09 after stop
UI cleanup after stop
```

`get_party_state` uses `c_dbg_stmt`; attempt 1 omitted `log_stop`, so its textual state output was hidden. Static mapping remains:

```text
pb_party_mode() == 0 -> LISTENER
pb_party_mode() == 1 -> SINGER / SHY SINGER
otherwise            -> IDLE
```

Next clean B1 run must keep diagnostic visibility enabled and physically capture:

```text
IDLE -> LISTENER -> IDLE
```

with `FUNCTION_OF_SYSCON = 0x09` before/during/after and zero PCM.

Primary record:

```text
docs/worklog/2026-09-14-gateB1-party-lifecycle-attempt1-ui-physical-proof.md
```

## 8. Native Sony PARTY presentation — static architecture + physical partial PASS

Fresh reverse proved that both normal display entry points have explicit `PB_MEDIA_AUDIO_PARTY=29` branches:

```text
pb_normal_display @ 0x005BF65C
pb_normal_first_display @ 0x005BFEF4
```

The media-29 branch calls:

```text
pb_normal_basebar_display(...)
pb_normal_show_party_mode_id()
pb_normal_show_party_wgt(1)
pb_party_mode()
```

Attempt 1 now physically confirms this path becomes visible on the real Frank before PCM.

The observed `PARTY Host` header is not proof that the wrong singer/host role was entered. `pb_normal_show_party_mode_id @ 0x005B74A0` has no listener/singer role parameter and no role branch before loading its fixed localized mode resource (`0x0ABC`). On this firmware/locale that resource renders as `PARTY Host`.

The executed CLI path remains:

```text
party_listener_start
 -> _playback_cli_party_listener @ 0x0058D348
 -> pbk_party_listener_start @ 0x00583058
 -> native media type 29 request
```

Native PARTY UI/data functions include:

```text
pb_normal_update_party_singer_name
pb_normal_update_party_ch_type
pb_normal_update_party_title
pb_normal_update_party_artist
pb_normal_update_party_album
pb_normal_update_party_bitrate
pb_party_listener_timer_msg_proc
pb_normal_update_party_listener_current_time
pb_normal_update_party_listener_total_time
pb_normal_update_party_listener_play_icon
pb_normal_update_party_listener_play_state
```

The implementation drives native WGL operations (`c_wgl_do_cmd`, `c_wgl_show`, visibility/repaint) and Sony's normal timebar. PARTY stop/uninit explicitly hides the widget bundle and PARTY ID3 presentation.

Accepted UI priority:

```text
1. Sony native PARTY playback UI
2. reuse/expose additional native PARTY widgets if needed
3. custom FrankenSony screen only if physical evidence proves native PARTY presentation unusable
```

### Shairport metadata mapping

Accepted Shairport Sync 5.5.1 supplies fields/events that map directly to the Sony PARTY presentation:

```text
minm -> title
asar -> artist
asal -> album
astm/prgr -> duration/current time/timebar
caps + pbeg/prsm/pend -> playback state/icon
snam -> candidate sender/device-name field
pvol -> Sony master volume/mute policy
```

Shairport can also supply cover artwork (`PICT`), but a native PARTY artwork sink is **not yet proved**. Artwork is optional/deferred and must not justify a parallel custom player before the native PARTY UI is physically evaluated.

Primary static proof:

```text
docs/worklog/2026-09-14-party-native-ui-product-capability-proof.md
```

## 9. Auto Standby — architecturally closed

Wake-on-AirPlay is **not required** for M16.R.0261.

Fresh PARTY-specific reverse proves the native PARTY lifecycle directly participates in Sony's Auto Standby/power policy:

```text
pb_party_init()
 -> d_md_get_auto_power_off_type()
 -> a_cfg_get_bdv_auto_standby()
 -> d_ifcon_set_bdv_host_status()

pb_party_uninit()
 -> d_ifcon_set_playing_music(0)
 -> a_cfg_get_bdv_auto_standby()
 -> d_md_get_auto_power_off_type()
 -> d_ifcon_set_bdv_host_status()
```

Therefore no FrankenSony keepalive, fake remote key, independent timer patch or separate Auto-Standby gate is planned. Continuous playback beyond the operator's 30-minute interval remains ordinary final validation of native behavior, not an unresolved architecture concern.

Reopen only if contradictory physical evidence appears.

## 10. Gate B2 — automatic source-control and HOME return, zero PCM

After B1 passes, validate the product control-plane independently from PARTY PCM.

Static Sony CLI candidate for AUDIO activation:

```text
func_switch
alias    func
help     function_switch [type]
access   2
handler  0x006CAEB8
```

Handler semantics:

```text
argv[1] -> a_atoi() -> d_ifcon_set_target_function(value)
```

Independent diagnostic code cross-validates target value `9` for AUDIO, but physical proof that the command performs the complete user-visible transition is still required.

B2 activation target:

```text
start from non-AUDIO function
 -> invoke audited Sony-native source switch
 -> require FUNCTION_OF_SYSCON -> 0x09
```

B2 disconnect target:

```text
while AirPlay still owns AUDIO
 -> invoke audited Sony-native HOME transition
 -> verify user-visible HOME state
```

The HOME transition mechanism is not yet accepted and must be reversed/physically proved before product use. No PCM belongs in B2.

## 11. Accepted receiver behavior freeze before 0261

Accepted receiver semantics:

```text
mere discovery/pre-connect      -> no source takeover
real playback activation        -> AUDIO(9)
already on AUDIO                -> no redundant switch
pause                           -> remain AUDIO / retain ownership
seek/flush/track gap            -> remain AUDIO / no HOME bounce
clean disconnect                -> HOME only if AirPlay still owns AUDIO
manual source or HOME selection -> user wins; stop/flush PARTY and end/drop AirPlay when practical
new sender / fast reconnect     -> avoid HOME flash between immediately replacing sessions
network/sender death            -> cleanup; HOME only if AirPlay still owns AUDIO
AirPlay volume/mute             -> Sony master volume/mute integration when practical
SOUND EFFECT                    -> untouched by AirPlay
metadata/transport hooks        -> preserved from backend architecture
```

Only a session that still owns AUDIO may return Frank HOME.

Primary behavior record:

```text
docs/worklog/2026-09-14-airplay-product-behavior-research.md
```

## 12. Gate C — blocked

Only after PARTY lifecycle, source-control behavior and required policy gates close may the project feed the first short controlled native PCM stream:

```text
LPCM stereo
16 bit
44.1 kHz
```

Gate C must verify native source isolation, correct speed/pitch, clean stop/flush, no stale audio, Sony `SOUND EFFECT` behavior, automatic AUDIO activation and HOME return semantics.

## 13. Version policy

```text
M16.R.0259 -> historical accepted reset-proof baseline
M16.R.0260 -> accepted physical CLI/FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration after behavior/source/audio gates close
```
