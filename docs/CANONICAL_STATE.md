# Frank — canonical current state

**Date:** 2026-09-14  
**Device:** Sony BDV-E2100 “Frank”  
**Accepted physical firmware:** **M16.R.0260 corrected replacement — PHYSICAL PASS / CLOSED**  
**Historical accepted predecessor:** M16.R.0259 reset-proof baseline  
**Gate A v5:** **PHYSICAL PASS / CLOSED**  
**Gate B1 CLI-tree preflight:** **PHYSICAL PASS / CLOSED**  
**Gate B1 lifecycle:** **ACTIVE / NEXT — PARTY 44.1 start/state/stop, zero PCM**  
**Gate B2:** **PENDING — automatic AUDIO(9) activation + HOME return, zero PCM**  
**Gate C:** **BLOCKED until source/lifecycle policy gates pass**

> Restart from `docs/worklog/2026-09-14-m16r0260-physical-acceptance.md`, then `docs/worklog/2026-09-14-airplay-auto-audio-source-policy.md`, then `docs/worklog/2026-09-14-gateB1-omni-cli-tree-preflight.md`, then `docs/worklog/2026-09-14-airplay-product-behavior-research.md`, then `docs/worklog/2026-09-14-airplay-auto-standby-native-party-ui.md`. Do not reopen the 0260 CLI/OMNI workstream unless contradictory physical evidence appears.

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

One immediate `whoami` issued directly after the first `Command>` produced a one-time:

```text
Invalid command
```

This is classified as a short post-authentication settling/timing quirk, not an ACL or OMNI defect, because:

```text
second whoami before any omni -> boot
omni as first command          -> immediate success
wait >5 s, then first whoami   -> boot
```

Operational guidance: allow a few seconds after the initial `Command>` before an initial `whoami` if deterministic output is desired. No patch is justified.

## 4. Corrective history

The first 0260 artifact:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
```

is **PHYSICAL FAIL / SUPERSEDED / DO NOT USE**. It patched only the late `_search_tbl()` ACL filter. After right5->right0 elevation, the still-stock early filter rejected class5 `whoami`/`omni`.

Accepted corrected 0260 added the right0-universal exception to the early block at:

```text
VA   0x00F7EA08..0x00F7EA27
file 0x00F76A08..0x00F76A27
```

Relative to the physically failed 0260 `bdpprog`, the accepted corrected `bdpprog` differs only in that 32-byte block. The late block at file `0x00F76CB8..0x00F76CD7` remains the approved right0-universal implementation.

Corrective offline audit covered both ACL paths and passed clean-room A/B reproduction.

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

Accepted native audio target remains:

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

Manual source selection remains authoritative. If the user deliberately leaves AUDIO while AirPlay is active, the backend must not force AUDIO back. The accepted direction is also to terminate/drop the current AirPlay playback session when practical so the sender does not misleadingly remain “playing to Frank” behind another source.

The previous proposal to restore the pre-AirPlay function is superseded. The automatic AUDIO switch and HOME return should use Sony-native control-plane paths rather than synthetic key/UI injection when possible. The exact HOME control path remains under reverse; no HOME function number is assumed.

Pause/seek/track gaps are not disconnects and must not cause source bouncing or HOME return.

Primary policy/research records:

```text
docs/worklog/2026-09-14-airplay-auto-audio-source-policy.md
docs/worklog/2026-09-14-airplay-product-behavior-research.md
docs/worklog/2026-09-14-airplay-auto-standby-native-party-ui.md
```

## 7. Gate B1 — PARTY lifecycle/source stability, zero PCM

The CLI-tree preflight is now **PHYSICAL PASS / CLOSED**.

Physical proof:

```text
root -> app             PASS
app -> playback         PASS
playback -> party       PASS
```

Visible PARTY controls include:

```text
party_listener_start
party_stop
get_party_state
party_set_sample_rate
```

`party_data_send` is also visible but remains prohibited in Gate B1.

Primary preflight record:

```text
docs/worklog/2026-09-14-gateB1-omni-cli-tree-preflight.md
```

Next B1 discriminant, with Frank manually on AUDIO and zero PCM:

```text
FUNCTION_OF_SYSCON = 0x09
get_party_state
party_set_sample_rate 1
party_listener_start
get_party_state
FUNCTION_OF_SYSCON = 0x09
party_stop
get_party_state
FUNCTION_OF_SYSCON = 0x09
```

Expected PARTY state:

```text
IDLE -> LISTENER -> IDLE
```

During this B1 run, also observe the TV/UI before listener start, while LISTENER is active and after stop. Static reverse now proves Sony PARTY owns native title/artist/album/icon/timebar widgets; B1 may reveal whether the native PARTY view appears automatically on AUDIO even before PCM.

## 8. Gate B2 — automatic source-control and HOME return, zero PCM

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

## 9. Accepted receiver behavior freeze before 0261

The operator reviewed and accepted the cross-device behavior direction before M16.R.0261 product integration.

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

### Auto Standby

Wake-on-AirPlay is **not required** for M16.R.0261. The operator will power Frank on normally before listening.

The required power behavior is instead:

```text
continuous genuine AirPlay playback
 -> must inhibit/reset Frank Auto Standby semantics
 -> Frank must remain powered and playing beyond the 30-minute Auto Standby interval
```

Static reverse identifies native Sony timer controls:

```text
appchg_autopoweroff_stoptimer  @ 0x00625058
appchg_autopoweroff_resettimer @ 0x0062508C
```

and native firmware logic explicitly avoids standby during some network/browser playback. First test whether native PARTY playback already satisfies the requirement; only add explicit native timer/activity management if required. Do not fake periodic remote-key presses unless native routes are disproved.

### Native PARTY UI / metadata

Static reverse proves PARTY metadata feeds real Sony GUI widgets through functions including:

```text
pb_normal_update_party_title
pb_normal_update_party_artist
pb_normal_update_party_album
pb_party_listener_timer_msg_proc
pb_normal_update_party_listener_play_icon
```

These paths call native widget operations (`c_wgl_do_cmd`, `c_wgl_show`, repaint/timebar logic).

UI priority is therefore:

```text
1. observe/reuse native PARTY playback UI
2. reuse/expose native PARTY widgets on AUDIO if needed
3. only then consider a custom FrankenSony AirPlay screen
```

Bluetooth UI is a UX reference, not the default implementation target.

## 10. Gate C — blocked

Only after PARTY lifecycle, source-control behavior and the required product-policy gates are closed may the project feed the first short controlled native PCM stream:

```text
LPCM stereo
16 bit
44.1 kHz
```

Gate C must verify native source isolation, correct speed/pitch, clean stop/flush, no stale audio, Sony `SOUND EFFECT` behavior, automatic AUDIO activation and HOME return semantics.

Later sustained playback acceptance must include a >30-minute no-button AirPlay run proving that Auto Standby does not interrupt active playback.

## 11. Version policy

```text
M16.R.0259 -> historical accepted reset-proof baseline
M16.R.0260 -> accepted physical CLI/FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration after behavior/source/audio gates close
```
