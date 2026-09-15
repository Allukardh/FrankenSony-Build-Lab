# Frank — canonical current state

**Date:** 2026-09-14  
**Device:** Sony BDV-E2100 “Frank”  
**Accepted physical firmware:** **M16.R.0260 corrected replacement — PHYSICAL PASS / CLOSED**  
**Historical accepted predecessor:** M16.R.0259 reset-proof baseline  
**Gate A v5:** **PHYSICAL PASS / CLOSED**  
**Gate B1 CLI-tree preflight:** **PHYSICAL PASS / CLOSED**  
**Gate B1 native PARTY lifecycle:** **PHYSICAL PASS / CLOSED**  
**PARTY UI architecture:** **STATIC PASS + PHYSICAL PASS — native media-29 Sony presentation accepted**  
**Gate B2:** **ACTIVE — B2-A target-only route PHYSICAL FAIL/CLOSED; SW20 AUDIO path PHYSICAL NEXT; B2-B HOME static path resolved**  
**Gate C:** **BLOCKED until Gate B2/source-policy validation closes**

> Restart from `docs/worklog/2026-09-14-m16r0260-physical-acceptance.md`, then `docs/worklog/2026-09-14-airplay-auto-audio-source-policy.md`, `docs/worklog/2026-09-14-airplay-product-behavior-research.md`, `docs/worklog/2026-09-14-party-native-ui-product-capability-proof.md`, `docs/worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md`, `docs/worklog/2026-09-14-gateB2-native-source-home-static-preflight.md`, and finally `docs/worklog/2026-09-14-gateB2-audio-target-only-fail-sw20-next.md`. Do not reopen the 0260 CLI/OMNI workstream, Gate A, Gate B1, Auto-Standby architecture, or the closed `func_switch 9` target-only route without contradictory physical evidence.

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

Accepted updater members:

```text
8fc4375c398046eec2cb5fb686e8c9f7f90259dd89770450102e9c264d7cdb13  UPDATE/MSB16-FW.BIN     82810144
2eb61dcb26e730db58b1510a6aed4de471d416e80c258774065d8b76ce699984  UPDATE/MSB16-FW.ID      160
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN  26424128
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID   160
main XOR-u64 0xe933d723a7e10b7f
MB XOR-u64   0xfbe68d5997ae0de3
```

All decoded updater versions are `M16.R.0260`.

## 2. Accepted CLI / FRANK_OMNI architecture

Normal login:

```text
Ctrl+C
Password: bp2012somt80
right5 / boot
```

OMNI toggle:

```text
right5 / boot --omni--> right0 / FRANK_OMNI
right0 / FRANK_OMNI --omni--> right5 / boot
```

No second password, timestamp challenge, host helper or NAND/fast-init state. FRANK_OMNI is RAM/session-only.

Selective output remains:

```text
cli_boot_print_str -> SerPrintStr
usb_print fd>=0    -> original write(fd,buffer,len)
usb_print fd<0     -> SerPrintStr(buffer)
d_diag_printf      -> normally quiet
```

`log_stop` / `log_stop_fn` are temporary diagnostic-output controls. `get_party_state` uses `c_dbg_stmt`, which is filtered independently and may remain textually silent even while `log_stop` is active; do not alter firmware merely to expose that string.

## 3. Gate A — source identity CLOSED

Registry ID 95 is `FUNCTION_OF_SYSCON`.

```text
TV    = 4
AUDIO = 9
```

Read-only CLI:

```text
setreg_rw r FUNCTION_OF_SYSCON
```

Gate A is PHYSICAL PASS / CLOSED.

## 4. Accepted AirPlay product architecture

Protocol baseline remains Shairport Sync 5.5.1 Classic with the accepted mbedTLS `/dev/urandom` correction.

Native audio target:

```text
AirPlay/Shairport PCM
 -> PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

Native sample rate for AirPlay is 44.1 kHz / S16_LE / stereo.

Product source policy:

```text
mere discovery/pre-connect      -> no source takeover
real playback activation        -> request AUDIO(9)
already on AUDIO                -> no redundant switch
pause                           -> remain AUDIO / retain ownership
seek/flush/track gap            -> remain AUDIO / no HOME bounce
clean disconnect                -> HOME only if AirPlay still owns AUDIO
manual source/HOME selection    -> user wins; stop/flush PARTY and end/drop AirPlay when practical
new sender / fast reconnect     -> avoid HOME flash between immediately replacing sessions
network/sender death            -> cleanup; HOME only if AirPlay still owns AUDIO
AirPlay volume/mute             -> Sony master volume/mute when practical
Sony SOUND EFFECT               -> never changed by AirPlay
```

Only a session that still owns AUDIO may return Frank HOME.

Wake-on-AirPlay is not required. Auto Standby is architecturally closed because native PARTY lifecycle already participates in Sony power/auto-standby policy; no FrankenSony keepalive or fake keypress is planned unless contradictory physical evidence appears.

## 5. Gate B1 — native PARTY lifecycle PHYSICAL PASS / CLOSED

CLI path physically proved:

```text
root -> app -> playback -> party
```

Required controls visible:

```text
party_listener_start
party_stop
get_party_state
party_set_sample_rate
```

`party_data_send` remains prohibited until Gate C.

Final accepted B1 capture:

```text
file    saida(20260915-015218)
size    13047
MD5     d286e64d1e952ffa59e064b5fa328436
SHA256  4a2691f94f3c92229ff585a0f0f1f46b3424503818bd691b3dcd654f2ef4f2dd
```

Physical B1 result:

```text
party_set_sample_rate 1                  PASS
party_listener_start                     PASS
Sony PARTY UI appears                    PASS
FUNCTION_OF_SYSCON while active          0x09 / AUDIO
party_stop                               PASS
Sony PARTY UI disappears cleanly         PASS
FUNCTION_OF_SYSCON after stop            0x09 / AUDIO
subsequent listener restart              PASS
PCM/data send                             NONE
crash/reboot/hang                        NONE
```

Static lifecycle invariants plus the successful physical restart after a prior stop establish the effective state sequence:

```text
IDLE -> LISTENER -> IDLE
```

The filtered `get_party_state` text is not required for acceptance.

Primary closure record:

```text
docs/worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md
```

## 6. Native Sony PARTY UI — STATIC + PHYSICAL PASS

Both normal display entry points have explicit `PB_MEDIA_AUDIO_PARTY=29` branches:

```text
pb_normal_display @ 0x005BF65C
pb_normal_first_display @ 0x005BFEF4
```

Media 29 reaches:

```text
pb_normal_basebar_display(...)
pb_normal_show_party_mode_id()
pb_normal_show_party_wgt(1)
pb_party_mode()
```

Physical B1 testing confirmed the plain AUDIO screen changes immediately on listener start, without PCM, to Sony PARTY presentation. Observed fields included:

```text
upper-left:  musical-note icon + PARTY Host
upper-right: musical-note icon + Main + S24.6Mbps (operator transcription)
```

`PARTY Host` is a fixed localized PARTY mode label in this presentation and is not evidence that the CLI started singer/host instead of listener.

Native PARTY UI/data paths include title, artist, album, device/singer name, channel/bitrate, play state/icon, elapsed/total time and Sony timebar. PARTY stop/uninit hides the widget bundle and ID3 presentation; physical B1 confirmed clean UI disappearance.

Accepted UI priority:

```text
1. Sony native PARTY playback UI
2. reuse/expose additional native PARTY widgets if needed
3. custom FrankenSony screen only if native PARTY presentation is later disproved/unusable
```

Shairport 5.5.1 maps directly to the proven fields:

```text
minm -> title
asar -> artist
asal -> album
astm/prgr -> duration/current time/timebar
caps + pbeg/prsm/pend -> playback state/icon
snam -> candidate sender/device name
pvol -> Sony master volume/mute policy
```

Shairport cover art (`PICT`) exists, but no native PARTY artwork sink is yet proved. Artwork remains optional/deferred.

## 7. Gate B2 — ACTIVE, zero PCM

B2 validates product source-control independently from audio data.

### B2-A — AUDIO activation

The first candidate is now closed:

```text
func_switch 9
 -> d_ifcon_set_target_function(9)
 -> TARGET_FUNCTION request only
```

Physical result from TV:

```text
start                              FUNCTION_OF_SYSCON = 0x04 / TV
func_switch 9                      accepted silently
visible source/UI                  remained TV
post-command FUNCTION_OF_SYSCON    0x04
```

Therefore:

```text
func_switch 9 / target-only route = PHYSICAL FAIL / CLOSED
```

Do not retry it and do not supplement it with direct SYSCON forcing.

The next Sony-native candidate is Function Switch 2.0, physically visible under:

```text
root -> psesony
```

CLI entry:

```text
func_sw20_input_switch [InputFunction]
handler _playback_cli_func_sw20_input_switch @ 0x0058F2F8
```

Static reverse shows it validates the input and calls:

```text
func_sw20_input_start @ 0x0061FEE8
 -> pb_set_playback_status(5)
 -> construct native input/play-target parameters
 -> pb_hm_play_target_msg_proc(...)
```

Decoded native mapping:

```text
InputFunction 0 -> FunctionStatus 4 = TV
InputFunction 2 -> FunctionStatus 6 = HDMI1
InputFunction 3 -> FunctionStatus 7 = HDMI2
InputFunction 5 -> FunctionStatus 9 = AUDIO
```

Therefore the next B2-A discriminant is exactly:

```text
TV / 0x04
 -> func_sw20_input_switch 5
 -> require visible Sony transition to AUDIO
 -> require FUNCTION_OF_SYSCON = 0x09
```

No PARTY or PCM belongs in this test.

Primary latest record:

```text
docs/worklog/2026-09-14-gateB2-audio-target-only-fail-sw20-next.md
```

### B2-B — HOME return

The native HOME route is statically resolved independently from B2-A:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY stop/cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

Thus HOME is an application/playback return path, not an invented function number. Physical B2-B validation remains pending until B2-A closes. The underlying selected function may remain AUDIO(9) while HOME/XMB resumes; that is not failure.

No synthetic key injection is accepted for the production implementation.

## 8. Gate C — BLOCKED

Only after B2/source-control closes may the first controlled native PARTY PCM be sent:

```text
LPCM stereo
16 bit
44.1 kHz
```

Gate C must verify correct speed/pitch, source isolation, clean stop/flush, no stale audio, Sony SOUND EFFECT behavior and the accepted source lifecycle.

Synthetic metadata/UI field tests may follow lifecycle/audio stability; live Shairport metadata is wired only after the native paths are physically accepted.

## 9. Version policy

```text
M16.R.0259 -> historical accepted reset-proof baseline
M16.R.0260 -> accepted physical CLI/FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration after source/audio/behavior gates close
```
