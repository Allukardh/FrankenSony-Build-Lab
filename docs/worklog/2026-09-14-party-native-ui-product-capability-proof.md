# 2026-09-14 — PARTY native UI / AirPlay product-capability proof

**Status:** STATIC ARCHITECTURE PROOF / PHYSICAL UI VALIDATION PENDING  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI  
**Target:** AirPlay Classic on Sony BDV-E2100 “Frank” through native `PB_MEDIA_AUDIO_PARTY=29`

## 1. Scope and evidence boundary

This study answers one product question before Gate B1 lifecycle continues:

```text
Can AirPlay become a first-class Sony-style network-music source on Frank,
with native playback UI/metadata/state behavior,
rather than only a hidden PCM pipe behind the plain AUDIO screen?
```

Answer from static reverse: **YES, with high confidence.**

The Sony binary used for this static UI reverse is the exact official M16.R.0257 `bdpprog`:

```text
size    25,946,932
SHA256  4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
MD5     d8be7d03760d3fdf8b85c08fb50ad163
```

The accepted M16.R.0260 patches alter CLI/output/access-control areas, not these PARTY/playback/UI functions. Therefore this is evidence for unchanged Sony application internals inherited by 0260. Physical validation still belongs to the running 0260.

This study does **not** claim that every widget will look ideal before physical observation, and it does not claim a native PARTY album-art path that has not been found.

## 2. Sony documentation already treats PARTY as a first-class music mode

Sony's BDV-E2100 family documentation states that the unit can operate as both PARTY host and PARTY guest.

Relevant factory behavior:

```text
PARTY host:
  Music / FM / AUDIO / Bluetooth AUDIO can feed PARTY STREAMING

PARTY guest:
  HOME -> Music -> PARTY -> select PARTY host device icon
```

The user can leave/close PARTY through the Sony UI.

This means PARTY was not designed as a hidden factory test endpoint. It is a shipping network-music product feature with Sony application/UI ownership.

## 3. Decisive proof: media type 29 has an explicit Sony normal-display path

Native media type:

```text
PB_MEDIA_AUDIO_PARTY = 29
```

The Sony normal playback display functions contain explicit `media == 29` branches.

### `pb_normal_display @ 0x005BF65C`

At the `29` branch the function performs:

```text
pb_set_display_flag(...)
pb_normal_basebar_display(...)
pb_normal_show_party_mode_id()
pb_normal_show_party_wgt(1)
pb_party_mode()
```

### `pb_normal_first_display @ 0x005BFEF4`

It independently contains the same explicit media-29 path:

```text
media == 29
 -> configure display flags
 -> pb_normal_basebar_display(...)
 -> pb_normal_show_party_mode_id()
 -> pb_normal_show_party_wgt(1)
 -> pb_party_mode()
```

Therefore the conclusion is stronger than “PARTY has metadata setters”:

```text
PB_MEDIA_AUDIO_PARTY=29
 -> normal Sony playback-display dispatcher
 -> Sony basebar
 -> PARTY mode identity
 -> PARTY widget bundle
```

A custom FrankenSony UI is not architecturally required unless physical testing disproves clean reuse of this factory view.

## 4. PARTY widget bundle is a real multi-widget Sony screen

`pb_normal_show_party_wgt @ 0x005B7674` manipulates a group of native WGL widget handles through calls including:

```text
c_wgl_set_visibility()
c_wgl_show()
```

The function controls multiple distinct widget objects, not one generic debug label.

This is consistent with a composed Sony playback screen containing PARTY identity plus metadata/state/time elements.

## 5. Native metadata path: setters -> application messages -> GUI widgets

The Sony PARTY domain exposes runtime setters that generate native playback-application messages:

```text
config_party_singer_name_set            -> message 20
config_party_title_set                  -> message 17
config_party_artist_set                 -> message 18
config_party_album_set                  -> message 19
config_party_ch_type_set                -> message 21
config_party_total_playback_time_set    -> message 38
config_party_current_playback_time_set  -> message 39
config_party_current_playback_state_set -> message 40
config_party_icon_show                  -> message 41
req_party_progress_bar_destroy          -> message 42
```

Those messages are consumed by the normal playback/UI machinery.

Relevant GUI update functions include:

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

### Title / artist / album

The title, artist and album functions convert incoming strings for Sony UI use and call:

```text
c_wgl_do_cmd()
c_wgl_show()
```

when the PARTY view is active.

Thus those fields are **displayed through native Sony widgets**, not merely cached internally.

### Current time / progress bar

`pb_party_listener_timer_msg_proc @ 0x005B7FF8`:

```text
formats current playback time
 -> c_wgl_do_cmd(text widget)
 -> calculates PARTY time-bar position
 -> pb_normal_show_time_bar(...)
 -> c_wgl_show(...)
 -> c_wgl_set_visibility(...)
 -> c_wgl_repaint(...)
```

This proves a real native time/progress presentation path.

### Play state / icon

`pb_normal_update_party_listener_play_icon @ 0x005B8830` maps PARTY playback-icon states into Sony play-state visuals.

`pb_normal_update_party_listener_play_state @ 0x005B8A04` manages PARTY playback state and the timer used for ongoing time/progress updates.

Therefore the factory surface already contains the concepts needed for a normal music player:

```text
title
artist
album
device/singer name
channel/bitrate information
playback state/icon
elapsed time
total time
progress bar
```

## 6. Shairport Sync 5.5.1 maps unusually well onto the Sony PARTY UI

The accepted AirPlay Classic baseline is Shairport Sync 5.5.1.

Its metadata stream provides, among other items:

```text
minm = title
asar = artist
asal = album
astm = song time
caps = play status
prgr = playback progress timestamps
pbeg = play stream begin
pend = play stream end
pfls = play stream flush
prsm = play stream resume
pvol = AirPlay volume / mute information
snam = sender/client display name
PICT = cover artwork payload
```

Therefore the production mapping can be mostly direct:

```text
Shairport minm -> Sony PARTY title
Shairport asar -> Sony PARTY artist
Shairport asal -> Sony PARTY album
Shairport astm/prgr -> Sony PARTY total/current time + timebar
Shairport caps/pbeg/prsm/pend -> Sony PARTY playback state/icon
Shairport snam -> candidate PARTY singer/device-name field
Shairport pvol -> accepted Sony master-volume/mute control policy
```

This is not a need to scrape Apple UI or invent metadata externally; Shairport already exposes the data as part of the accepted Classic receiver stack.

## 7. Artwork boundary — not yet proved on PARTY

Shairport can supply cover art (`PICT`).

However this static PARTY audit has **not** found a native PARTY cover/jacket/picture setter equivalent to the proven title/artist/album/time/state paths.

Current classification:

```text
cover art available from AirPlay/Shairport    YES
native PARTY artwork sink proved              NO
```

Therefore album artwork must remain optional/deferred. Do not add a custom parallel screen only to obtain artwork before the native PARTY screen is physically evaluated.

A later reverse may find a reusable Sony artwork surface elsewhere, but that is not required for a professional first AirPlay implementation.

## 8. PARTY lifecycle includes native UI cleanup

PARTY stop/uninit paths explicitly clean the playback presentation.

For listener stop, native code reaches:

```text
pb_stop_media_playback()
pb_normal_show_party_wgt(0)
pb_normal_hide_party_id3_info(1)
```

`pb_party_uninit()` likewise hides PARTY widgets/ID3 information and tears down PARTY state.

This is important for the accepted AirPlay policy:

```text
session ends
 -> PARTY cleanup
 -> HOME
```

The Sony code already has a designed path to prevent stale PARTY metadata/widgets from remaining on screen after the network-music lifecycle closes.

## 9. PARTY has native key/control participation

The PARTY application contains dedicated input handlers:

```text
pb_party_normal_key_pre_proc
pb_party_normal_key_proc
pb_party_normal_audio_key_proc
pb_party_normal_option_key_proc
pb_party_normal_display_key_proc
```

`pb_party_normal_key_proc` normalizes several physical/key events and forwards PARTY callback values through:

```text
helper_party_cbk_key(...)
```

It also contains a native HOME-resume path.

This proves that PARTY was designed to participate in Sony remote/front-end control flow rather than be a passive PCM sink.

The exact callback-value mapping to AirPlay PLAY/PAUSE/NEXT/PREV is **not yet classified** and must not be invented. But the architecture can preserve a future native remote-control bridge without redesigning audio/UI ownership.

## 10. PARTY API also exposes volume/mute/control hooks

Sony's PARTY domain exports a broader control surface than the simple metadata setters, including callback/attach paths for concepts such as:

```text
PARTY key changes
volume changes
mute changes
output time
decoded-sample notifications
buffer/full state
direct sample output
```

This reinforces the architectural conclusion: PARTY is a network-audio application surface integrating audio, UI, timing and controls.

It does not automatically prove every desired AirPlay behavior; each outward behavior still needs the appropriate gate. But the production backend does not need a second independent player/application owner.

## 11. Auto Standby concern is architecturally closed

The user's requirement is only that Frank not enter Auto Standby during genuine AirPlay playback; wake-on-AirPlay is not required.

Fresh PARTY-specific reverse is stronger than the earlier generic timer evidence.

`pb_party_init @ 0x00580D0C` directly interacts with Sony power policy through:

```text
d_md_get_auto_power_off_type()
a_cfg_get_bdv_auto_standby()
d_ifcon_set_bdv_host_status()
```

`pb_party_uninit @ 0x00580EE0` performs corresponding PARTY teardown, including:

```text
d_ifcon_set_playing_music(0)
a_cfg_get_bdv_auto_standby()
d_md_get_auto_power_off_type()
d_ifcon_set_bdv_host_status()
```

Thus Auto Standby is already a native concern of the Sony PARTY lifecycle.

Canonical policy:

```text
No FrankenSony keepalive/timer hack is to be designed.
Do not create a separate Auto-Standby gate.
Only reopen this topic if later physical sustained-playback evidence contradicts Sony's own PARTY behavior.
```

A long playback run remains normal final product validation, not an unresolved architecture task.

## 12. Product-level conclusion

### Statically proved

```text
PB_MEDIA_AUDIO_PARTY=29 has an explicit normal Sony playback-display path
native PARTY basebar/mode/widget bundle exists
title/artist/album update native GUI widgets
play state/icon update native GUI state
elapsed/total time and timebar are native
PARTY stop/uninit hides/cleans the UI
PARTY participates in Sony key handling
PARTY lifecycle participates in Sony Auto Standby/power policy
```

### Directly available from accepted Shairport 5.5.1

```text
title
artist
album
song duration/progress
play/resume/flush/end events
play status
sender/client name
volume/mute value
cover art payload
```

### Still requires physical or later reverse validation

```text
exact visual layout on Frank's TV during PARTY listener mode
which widgets appear before first PCM
text encoding/truncation/scrolling behavior
exact PARTY key callback -> AirPlay transport mapping
bidirectional volume feedback details
native album-art presentation through PARTY (not currently proved)
```

## 13. Accepted product architecture after this proof

AirPlay should be implemented as a client/adapter into Sony's existing network-audio product surface:

```text
iPhone / AirPlay Classic
 -> Shairport Sync 5.5.1
 -> Frank AirPlay adapter/state machine
      |-- real-playback ownership -> AUDIO(9)
      |-- PCM -> native PARTY audio ingress
      |-- title/artist/album -> native PARTY metadata
      |-- progress/state -> native PARTY timebar/play state
      |-- sender name -> PARTY device/singer context where suitable
      |-- volume/mute -> Sony master control policy
      '-- session end -> PARTY cleanup -> HOME
 -> PB_MEDIA_AUDIO_PARTY=29
 -> Sony normal PARTY playback UI
 -> AudioIn / CFA / MPC
 -> Sony SOUND EFFECT / DSP
 -> speakers
```

No custom AirPlay player screen and no independent audio/UI owner should be introduced unless physical evidence demonstrates that the native PARTY presentation is unusable.

## 14. Next physical proof

The next Gate B1 lifecycle test remains zero PCM, but must record **both** CLI state and TV/UI behavior.

Before PARTY:

```text
AUDIO normal screen
PARTY state expected IDLE
```

After `party_listener_start`:

```text
PARTY state expected LISTENER
observe whether Sony normal PARTY view/widgets appear
no PCM is sent
```

After `party_stop`:

```text
PARTY state returns IDLE
observe whether Sony PARTY view/widgets cleanly disappear/reset
```

Only after the lifecycle itself passes should harmless synthetic metadata be used to prove individual widgets physically, and only later should live Shairport metadata be wired in.

## 15. Decision

The architecture is sufficiently proved to freeze the UI direction before continuing Gate B:

```text
Sony native PARTY UI = ACCEPTED PRIMARY PRODUCT UI ARCHITECTURE
custom FrankenSony AirPlay UI = FALLBACK ONLY
Auto Standby special workaround = NOT REQUIRED / CLOSED unless contradicted
```

The remaining uncertainty is visual/runtime acceptance, not whether Sony possesses the required native UI/control framework.
