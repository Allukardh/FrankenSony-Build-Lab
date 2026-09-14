# 2026-09-14 — AirPlay Auto Standby protection and native PARTY UI direction

**Status:** PRODUCT REQUIREMENTS ACCEPTED / IMPLEMENTATION VALIDATION PENDING  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI  
**Scope:** prevent Auto Standby during real AirPlay playback and prefer Sony-native PARTY UI/metadata over a custom Frank player screen.

## 1. Auto Standby requirement clarified

The operator does not require AirPlay to wake Frank from standby. The accepted usage model is simple:

```text
operator wants AirPlay
 -> operator powers Frank on normally
 -> AirPlay playback starts
```

The actual requirement is that Frank must **not enter Auto Standby while AirPlay is genuinely playing**, even though AirPlay is not a factory-supported source.

Sony documentation for BDV-E2100-class firmware describes automatic return to standby after the configured idle interval when the system is not operated. Regional firmware/manual variants use 20 or 30 minutes; the operator's Frank behavior is 30 minutes.

Therefore FrankenSony must treat active AirPlay playback as real product activity.

Accepted policy:

```text
AirPlay session owns AUDIO and playback is genuinely active
 -> Auto Standby must be inhibited / timer stopped or refreshed
 -> continuous AirPlay playback must never be interrupted by Auto Standby
```

Pause is still not disconnect. The exact long-pause Auto Standby policy can use Sony's normal semantics, but active PCM playback is a hard no-standby condition.

No wake-on-AirPlay requirement exists for M16.R.0261. Network/quick-standby wake is explicitly out of scope unless revisited later.

## 2. Native Sony Auto Standby surfaces found in canonical bdpprog

Static reverse of the canonical Sony `bdpprog` identifies explicit Auto Standby timer controls:

```text
appchg_autopoweroff_stoptimer  @ 0x00625058
appchg_autopoweroff_resettimer @ 0x0062508C
```

The stop path reaches:

```text
scrn_svr_timer_stop(1)
```

and the reset path stops/restarts the same timer through:

```text
scrn_svr_timer_stop(1)
scrn_svr_timer_start()
```

The image also contains native logic explicitly avoiding standby during some active network/browser playback states:

```text
"Now in homeshare or browser plugin playback ,not enter standby!!!"
```

This is strong evidence that Sony already treats active network playback as a legitimate reason to suppress Auto Standby. The production AirPlay backend should reuse the same native activity/timer semantics rather than faking remote-key presses if possible.

Whether native `PB_MEDIA_AUDIO_PARTY` listener playback already suppresses Auto Standby automatically is not yet physically proved and must be tested before adding explicit timer management.

## 3. PARTY is not metadata-only; Sony has a real PARTY playback UI

Static reverse proves PARTY metadata commands feed Sony GUI widget code.

Relevant native update functions:

```text
pb_normal_update_party_title  @ 0x005B7B28
pb_normal_update_party_artist @ 0x005B7C1C
pb_normal_update_party_album  @ 0x005B7D10
pb_party_listener_timer_msg_proc @ 0x005B7FF8
pb_normal_update_party_listener_play_icon @ 0x005B8830
```

The title/artist/album functions convert strings to Sony wide-character form and call native widget operations such as:

```text
c_wgl_do_cmd()
c_wgl_show()
```

The timer path updates and repaints Sony widgets and the native playback time bar.

The CLI/XIF-facing PARTY controls include:

```text
party_set_title
party_set_artist
party_set_album
party_set_total_time
party_set_cur_time
party_set_timer
party_icon_show
```

and route to the same native PARTY configuration/update machinery.

Therefore metadata is not merely stored internally: the Sony firmware already contains a visual PARTY presentation path.

## 4. Product UI decision

Do **not** start by building a custom FrankenSony graphical player for AUDIO.

Preferred order:

```text
1. Start native PARTY listener during Gate B1 and observe what Sony displays automatically.
2. If the native PARTY playback view appears, preserve/reuse it.
3. If PARTY playback exists but some widgets are hidden on AUDIO, expose/reuse the native PARTY widget/view machinery.
4. Only if the native Sony view cannot be reused cleanly should a custom Frank UI be considered.
```

The existing plain AUDIO background is not proof that PARTY has no UI; physical AUDIO input and native PARTY listener are different playback paths inside the Sony application.

Bluetooth is also a separate Sony application/UI path. It is useful as a UX reference but should not be cloned blindly when PARTY already provides title/artist/album/time/state widgets designed for network audio.

## 5. Desired AirPlay visual behavior

When AirPlay owns AUDIO and playback is active, preferred Sony-native presentation is:

```text
AUDIO / AirPlay context
track title
artist
album when available
play/pause state
elapsed/total time when available
PARTY/AirPlay indicator/icon as appropriate
```

Album artwork is desirable only if a clean native Sony path is found; it is not a prerequisite for first audio-complete 0261.

The frontend must not alter Sony global SOUND EFFECT selection.

## 6. Gate implications

### Gate B1

During the first zero-PCM native PARTY listener lifecycle test, observe and record the TV/UI state before start, while LISTENER is active, and after stop.

This observation is free because B1 already starts/stops PARTY and sends no PCM.

### Later metadata/UI validation

After the PARTY lifecycle and first controlled PCM are stable, exercise native metadata setters with harmless synthetic strings before wiring live Shairport metadata.

Acceptance discriminants:

```text
native UI updates without crashes/stale widgets
metadata clears on session end
pause/play state remains coherent
HOME return removes PARTY UI cleanly
no custom parallel UI owner is required unless native path is disproved
```

### Auto Standby

During sustained AirPlay playback testing, keep Frank untouched by remote/front-panel buttons for longer than its 30-minute Auto Standby interval.

Required result:

```text
continuous AirPlay playback >30 min
 -> Frank remains powered and playing
 -> no Auto Standby transition
```

If native PARTY playback already satisfies this, add no workaround. If not, integrate the native Sony Auto Standby timer/activity controls into the AirPlay ownership state.

## 7. Accepted product decisions from this worklog

```text
wake-on-AirPlay                         NOT REQUIRED for 0261
active AirPlay playback vs Auto Standby MUST REMAIN ON
custom AirPlay GUI from scratch         NOT preferred
native Sony PARTY UI/widgets            FIRST CHOICE
Bluetooth UI                            reference only, not default implementation path
```
