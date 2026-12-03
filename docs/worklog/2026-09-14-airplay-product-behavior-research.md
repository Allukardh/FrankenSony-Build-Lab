# 2026-09-14 — AirPlay receiver behavior research before M16.R.0261

**Status:** HISTORICAL PRODUCT-BEHAVIOR RESEARCH — accepted/refined by D-016, D-019, D-020 and D-025  
**Physical baseline:** accepted M16.R.0260 FRANK_OMNI  
**Purpose:** avoid late firmware churn caused by user-experience policy discovered only after AirPlay audio is integrated.

> 2026-12-03 reconciliation: this preserves original proposed matrix, not alternate current policy. P9 is bounded by conservative Classic single-active-sender policy (no forced interruption merely on connection); P14 native PARTY UI is primary, artwork optional; P16 and B4 wake gate superseded by D-020; B3 ownership/manual override remains a required behavioral check, not a parallel live cursor. See [D-025](../airplay/DECISIONS.md) and [source review](2026-12-03-reversa-frank-09-reconciliation.md). Never bind active_end alone to HOME.

## 1. Why this review exists

The earlier FrankenSony requirement deliberately forbade automatic source switching. After comparing that policy with the operator's LG OLED C2, that rule was judged inconvenient and superseded: a real AirPlay activation should take Frank to AUDIO automatically.

This review broadens the question before M16.R.0261 so we do not repeat the same mistake on pause, disconnect, manual source changes, reconnection, volume, standby or competing sessions.

Important distinction:

```text
AirPlay protocol behavior != receiver UI/source policy
```

Apple specifies sender/receiver capabilities and session behavior, but TV/receiver vendors make different source, power and home-screen decisions. FrankenSony therefore needs an explicit receiver policy rather than assuming one universal AirPlay behavior.

## 2. Cross-device observations

### Apple / sender behavior

Apple documents that iPhone/iPad may suggest or automatically connect to frequently used AirPlay targets depending on `AirPlay & Continuity` settings. A suggested/automatic connection is not the same thing as actual media playback.

Consequence for Frank:

```text
discovery / suggestion / control connection != source takeover
actual playback activation                = source takeover candidate
```

AirPlay also supports explicit user stop/disconnect, destination changes and, in AirPlay 2, multiple destinations.

### Denon / network receivers

Multiple Denon product manuals document the same policy:

```text
AirPlay playback starts
 -> receiver input automatically switches to AirPlay / HEOS Music

user chooses another input
 -> AirPlay playback stops
```

This is directly relevant to Frank because it treats a manual input choice as authoritative and does not leave the previous AirPlay source silently active behind another selected source.

Denon network-control settings also show that network receivers may remain network-operable in standby and that AirPlay/network playback can participate in power-on behavior when network standby is enabled.

### Yamaha / network audio

Yamaha network products expose separate policies for:

```text
Network Standby
AirPlay volume interlock
Auto Power Standby
```

This reinforces that wake, volume synchronization and idle power behavior are independent product-policy dimensions rather than inseparable parts of AirPlay itself.

### Sonos

Sonos exposes explicit autoplay/source-precedence policies for TV and line-in. It also supports AirPlay as a network source. The important product lesson is that physical/user-selected sources and network sources need deterministic precedence rules; otherwise source fights and confusing silent playback occur.

### Roku / TV-class receiver behavior

Roku documentation explicitly uses HOME as a user action to stop AirPlay, and Roku TVs expose power/input controls through HomeKit. This supports HOME as a natural neutral state for TV-class products, but does not establish HOME return as an AirPlay protocol requirement.

### LG OLED / operator reference

The operator's LG C2 is the desired UX reference for two already accepted behaviors:

```text
AirPlay activation takes over the device experience automatically
normal AirPlay end returns to HOME
```

This is a FrankenSony product requirement, not a claim that every AirPlay receiver behaves identically.

### Shairport Sync behavior relevant to policy

Shairport Sync exposes separate concepts/events for:

```text
play start/end
flush
resume
active start/end
metadata
volume
remote-control commands
session drop
```

Its active state starts when audio actually begins rather than merely when a device discovers the receiver. It also deliberately keeps the active state across short gaps between tracks using an `active_state_timeout` so receivers do not power/source-cycle between songs.

This provides a suitable mechanism for implementing a stable Frank ownership state without treating every pause/seek/track boundary as a disconnect.

## 3. Proposed Frank ownership model

Define one explicit logical state:

```text
AIRPLAY_OWNS_AUDIO
```

It is false while Frank is merely discoverable or a client has only performed preliminary network/session setup.

It becomes true only when a valid AirPlay playback activation is accepted and the backend begins taking control of the product audio path.

Ownership is used to decide whether an eventual AirPlay end is allowed to send Frank HOME.

## 4. Proposed behavior matrix for M16.R.0261

### P1 — Discovery / selection without playback

```text
client sees Frank in AirPlay list
client negotiates / pre-connects
no real playback yet

=> do not change Frank source
=> do not start PARTY
=> do not leave current TV/BD/etc. activity
```

Rationale: Apple can suggest or automatically connect to frequent AirPlay targets. Source takeover on mere discovery/connection would be intrusive.

### P2 — Real playback activation

```text
valid AirPlay playback becomes active
 -> set AIRPLAY_OWNS_AUDIO = pending
 -> request Sony AUDIO(9)
 -> wait for FunctionStatus == 9
 -> start/enable PARTY
 -> set AIRPLAY_OWNS_AUDIO = true
```

If AUDIO(9) cannot be reached, reject/abort the playback activation rather than allowing delayed or hidden takeover later.

### P3 — Frank already on AUDIO

```text
AirPlay playback begins while FunctionStatus == 9
 -> no redundant source switch
 -> start/enable PARTY normally
 -> AIRPLAY_OWNS_AUDIO = true
```

### P4 — Pause

Pause is not disconnect.

```text
AirPlay pause
 -> keep AUDIO selected
 -> keep ownership/session alive
 -> stop/hold PCM according to protocol
 -> do not go HOME
```

A long user pause should not make Frank unexpectedly abandon AirPlay while the sender still owns a live session.

### P5 — Seek / flush / track change / short gap

```text
seek
next/previous
track boundary
short inter-track silence
protocol flush

=> remain on AUDIO
=> do not visit HOME
=> do not perform a fresh source takeover
=> flush stale PARTY audio as required
```

This is exactly the type of transient gap Shairport's active-state grace is designed to absorb.

### P6 — Clean AirPlay disconnect / destination removed

Accepted operator policy:

```text
if AIRPLAY_OWNS_AUDIO == true
and Frank is still on AUDIO because of that session:
 -> stop/flush PARTY
 -> release ownership
 -> transition Frank to HOME
```

The previous idea of restoring the source that existed before AirPlay is superseded.

### P7 — Manual source change while AirPlay is active

User input wins immediately.

Preferred behavior, consistent with network receivers such as Denon:

```text
user manually selects TV / BD / another function / HOME
 -> mark manual override
 -> stop/flush PARTY
 -> terminate/drop the current AirPlay playback session when technically possible
 -> clear AIRPLAY_OWNS_AUDIO
 -> never force AUDIO back in a loop
 -> later teardown of that already-revoked AirPlay session does NOT send Frank HOME
```

Reason: keeping the iPhone showing an active Frank destination while Frank is actually playing another source is misleading. A clean session drop makes the sender state match the receiver state.

Fallback only if Classic/Shairport cannot cleanly signal/drop the sender: stop PARTY and discard incoming PCM, but this is less desirable and must not trigger auto-return to AUDIO.

### P8 — HOME pressed manually while AirPlay is active

Treat exactly as manual source override:

```text
user HOME
 -> user wins
 -> end/drop AirPlay playback ownership
 -> remain HOME
```

No later session cleanup may cause another visible transition.

### P9 — New sender takes over

Classic receiver behavior should be single-active-session.

Recommended:

```text
new valid AirPlay playback arrives while another AirPlay session owns AUDIO
 -> cleanly replace/drop old sender
 -> keep AUDIO continuously
 -> flush old PARTY data
 -> begin new session
 -> do not flash HOME between senders
```

This is a receiver handover, not a source change.

### P10 — Fast reconnect after disconnect

Avoid visual/source flapping around transient reconnects.

Recommended implementation:

```text
clean end
 -> arm a very short HOME-return grace
new valid AirPlay playback during grace
 -> cancel HOME transition
 -> keep AUDIO
```

The grace should be short and bounded; it exists only to absorb immediate reconnect/handover and must not turn normal disconnect into a long wait.

Exact duration belongs to runtime tuning, not firmware semantics.

### P11 — Network loss / sender crash

```text
session becomes definitively dead
 -> flush/stop PARTY
 -> if AirPlay still owns AUDIO, return HOME
```

Do not use ordinary momentary packet starvation as proof of disconnect. Session/RTSP state must be the discriminant.

### P12 — Volume and mute

Cross-device practice strongly favors AirPlay volume control being linked to receiver volume.

Product direction:

```text
AirPlay volume command
 -> Sony/Frank master volume control

AirPlay mute
 -> Sony/Frank mute when practical
```

Do not implement two independent gain controls (AirPlay software attenuation plus unrelated Sony master level) unless unavoidable, because that creates confusing volume state and poorer effective resolution.

Do not reset Frank to a fixed volume on AirPlay start or HOME return.

Exact bidirectional volume-feedback capability must be verified against the Classic Shairport/DACP build before declaring this closed.

### P13 — Frank remote transport controls

Many receiver implementations can relay play/pause/next/previous to the AirPlay sender; Shairport exposes DACP remote-control support.

Recommended product behavior if the sender exposes the capability:

```text
PLAY/PAUSE/NEXT/PREV on Frank while AirPlay owns AUDIO
 -> relay to AirPlay sender
```

This is polish, not a prerequisite for proving PARTY audio integrity, but the backend architecture should not make it impossible later.

### P14 — Metadata / UI

Shairport can provide title/artist/album/artwork/progress metadata. Sony PARTY itself exposes metadata/timebar/icon controls.

Recommended architecture:

```text
preserve metadata hooks from the first production backend
```

Actual Frank UI/VFD rendering is optional for the first audio-complete 0261 and must not compromise audio stability. It should not require redesigning the PCM path later.

### P15 — SOUND EFFECT / volume/source independence

AirPlay must never silently alter the user's global SOUND EFFECT policy.

```text
AirPlay chooses source AUDIO
AirPlay may control transport / master volume
AirPlay does NOT choose SOUND MODE / Pro Logic / Neo6 / Stereo / OFF
```

Sony remains authoritative for the selected global audio-processing policy.

### P16 — Standby / wake

This is the largest still-unclosed UX dimension.

Modern TVs and network receivers commonly support network-controlled wake when a network-standby/quick-start mode keeps the relevant network subsystem alive. LG and Denon/Yamaha all expose such concepts.

Desired long-term behavior:

```text
if Frank's standby state keeps the AirPlay receiver discoverable/alive:
 -> selecting/starting AirPlay may wake Frank
 -> then transition to AUDIO(9)
```

But FrankenSony must first prove what the BDV-E2100 actually keeps alive in standby. Do not assume that a userspace Shairport daemon survives or that arbitrary network traffic can wake the SoC.

Therefore standby wake should receive its own read-only/static/runtime feasibility gate before it is promised for 0261. Deep power-off remains out of scope.

### P17 — Security / access policy

For the home product baseline:

```text
receiver visible on local network
no synthetic PIN ceremony added solely for Frank
```

AirPlay access/password policy is orthogonal and can be exposed later if desired. Do not confuse mbedTLS usage with a mandatory on-screen PIN requirement.

### P18 — AirPlay 2 / multiroom

Classic remains the frozen protocol target for the current backend. AirPlay 2 multiroom behavior is a later protocol phase.

The 0261 state machine should nevertheless avoid assumptions that make a later multiroom upgrade impossible, especially around source ownership, session replacement and volume handling.

## 5. Recommended product state machine

```text
IDLE_OTHER_SOURCE
  |
  | real AirPlay playback activation
  v
REQUEST_AUDIO
  |
  | FunctionStatus == 9
  v
AIRPLAY_ACTIVE
  |  pause/seek/track-gap -> remain AIRPLAY_ACTIVE
  |  new sender          -> replace session, remain AIRPLAY_ACTIVE
  |
  | manual source change
  v
USER_OVERRIDE
  -> stop PARTY / drop session
  -> stay on user's chosen function

AIRPLAY_ACTIVE
  |
  | clean disconnect / definitive session death
  v
RETURN_HOME_PENDING
  |  immediate replacement session -> AIRPLAY_ACTIVE
  |  grace expires
  v
HOME
```

Critical ownership rule:

```text
Only a session that still owns AUDIO is allowed to send Frank HOME when it ends.
```

## 6. Gate impact before firmware integration

Recommended order before product firmware work is frozen:

```text
Gate B1  PARTY lifecycle, zero PCM
Gate B2  native AUDIO activation + native HOME return, zero PCM
Gate B3  source-ownership/manual-override behavior, zero PCM
Gate B4  standby/wake feasibility decision (may close as unsupported for 0261)
Gate C   first controlled PCM + SOUND EFFECT + source lifecycle
```

Transport-control, metadata and volume behavior can be validated during/after Gate C, but their product semantics should be frozen before the final 0261 package is declared complete.

## 7. Research conclusion

The already accepted choices remain sound:

```text
AirPlay playback -> AUDIO automatically
normal disconnect -> HOME
manual user source choice -> wins
```

The most important refinements discovered by cross-device review are:

```text
1. trigger takeover on real playback, not mere connection/discovery;
2. pause/seek/track changes must not cause HOME/source bouncing;
3. manual source change should end/drop the active AirPlay playback rather than leave a misleading hidden stream;
4. only the session that still owns AUDIO may return Frank HOME;
5. quick session replacement must not flash HOME between senders;
6. volume, standby/wake, metadata and transport controls need explicit policy now, not after 0261 ships.
```

This document is the proposed behavior freeze for review before the production AirPlay firmware is finalized.
