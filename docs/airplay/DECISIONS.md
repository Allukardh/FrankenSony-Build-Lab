# AirPlay decisions and supersessions

This file records decisions that should survive chat/session boundaries.

## D-001 — GitHub is canonical

**Status:** ACCEPTED

`Allukardh/FrankenSony-Build-Lab` on `main` is the live source of truth. Google Drive is the delivery/exchange channel for large artifacts and also the preserved raw historical archive; it is not the live engineering authority. Chats and Cherry/DeepSeek material remain historical evidence unless reviewed and promoted here.

## D-002 — Classic transport baseline is TEST5

**Status:** ACCEPTED / FROZEN

Shairport Sync 5.5.1 Classic with the mbedTLS `/dev/urandom` correction is the accepted protocol baseline. Do not reopen mDNS QU, PIN/TLS or Apple-Challenge investigation without new contradictory evidence.

## D-003 — AirPlay 2 waits

**Status:** ACCEPTED

Do not use AirPlay 2 to mask a local audio-pipeline problem. Close Classic with correct native Sony audio behavior first; then enable/test AirPlay 2.

## D-004 — EffectSound/AudMix is laboratory-only

**Status:** SUPERSEDED FOR PRODUCT

The route is technically valuable and physically proved to carry PCM, but TEST6.1 did not match native Sony SOUND EFFECT/SOUND MODE behavior or quality. Keep probes/evidence; do not continue product development on this endpoint.

## D-005 — native 44.1 kHz is real

**Status:** ACCEPTED

`SE_DEFAULT_FS` runtime evidence proves native 44.1 kHz support. The statement “the Frank is internally fixed at 48 kHz” is superseded.

## D-006 — product ingress must converge before Sony global processing

**Status:** ACCEPTED

The final backend must behave like a real source before the SOUND EFFECT-controlled processing chain. Producing audible stereo after that decision point is insufficient.

## D-007 — PARTY is the current native ingress architecture

**Status:** ACCEPTED AS CURRENT ARCHITECTURE; runtime validation pending

Static reverse proves `PB_MEDIA_AUDIO_PARTY=29` reaches common AudioIn playback, is described as LPCM/stereo/16-bit and skips physical input selection while retaining normal playback ownership. This is preferable to manually instantiating a second MPC owner.

If runtime Party ownership fails for a new, well-instrumented reason, revisit the decision from evidence; do not automatically fall back to EffectSound.

## D-008 — use Sony host/runtime ownership

**Status:** ACCEPTED

Standalone Frank code must operate as a client of the already-running Sony playback owner rather than creating a second MPC owner. The exact production boundary may use the safest native Sony mechanism proved by the active gates.

## D-009 — AirPlay source is AUDIO(9), never automatic TV/source switching

**Status:** SUPERSEDED by D-013

Historical rule: AirPlay output was permitted only while the user manually selected AUDIO and the backend was forbidden from changing source automatically.

This manual-only policy is no longer the product requirement.

## D-010 — physical tests are gated

**Status:** ACCEPTED

Order is intentionally discriminant-driven. PARTY lifecycle, source-control switching and first PCM must remain separate physical gates until independently closed.

Do not merge these into a convenience test.

## D-011 — old DeepSeek/Cherry implementations are legacy, current baselines are canonical

**Status:** ACCEPTED

Historical DeepSeek/Cherry implementations remain legacy and are not trusted merely because they once worked. The current ChatGPT-led M16.R.0259 and accepted corrected M16.R.0260 baselines are canonical because they were independently rebuilt, audited and physically accepted in the current process.

## D-012 — documentation is part of gate completion

**Status:** ACCEPTED

Every meaningful validation or refutation must update `docs/CANONICAL_STATE.md` and the relevant detailed evidence before moving to the next gate. This is what makes new-chat continuation possible without importing old transcripts.

## D-013 — AirPlay activation automatically selects AUDIO(9)

**Status:** ACCEPTED PRODUCT REQUIREMENT

When a real AirPlay playback/session becomes active, Frank should automatically select the dedicated AirPlay function:

```text
AirPlay activation
 -> request Sony AUDIO function
 -> require FunctionStatus = 9
 -> enable/start PARTY audio path
```

This deliberately mimics the comfortable behavior of a native AirPlay television: the user should not have to select AUDIO manually before using AirPlay.

The automatic transition must use a Sony-native source-control path rather than a synthetic UI/key hack when possible.

Gate discipline remains:

1. Gate B1: PARTY lifecycle/source stability, zero PCM, initially with AUDIO selected manually to isolate PARTY behavior.
2. Gate B2: native automatic source-control transition to AUDIO(9) and disconnect return to HOME, zero PCM.
3. Gate C: first controlled PARTY PCM using the accepted lifecycle and source-control behavior.
4. Then production Shairport integration.

## D-014 — normal AirPlay disconnect returns Frank to HOME

**Status:** ACCEPTED PRODUCT REQUIREMENT

The previous proposal to remember and restore the function that was active before AirPlay is superseded.

Accepted normal behavior:

```text
AirPlay session owns AUDIO
 -> AirPlay disconnect/end
 -> stop/flush PARTY cleanly
 -> return Frank to HOME
```

Manual user control remains authoritative. If the user deliberately leaves AUDIO while the AirPlay session is still alive, the backend must not repeatedly force AUDIO, and a later background-session disconnect must not tear the user away from that manually selected function merely to go HOME.

The exact Sony-native HOME transition mechanism remains to be reversed and physically validated. No HOME function number or synthetic remote-key path is accepted by assumption.

## D-015 — receiver behavior must be frozen before M16.R.0261 is product-complete

**Status:** ACCEPTED PROCESS REQUIREMENT

The project must not wait until the final AirPlay firmware is installed to decide routine receiver behavior such as pause handling, manual source override, reconnect, volume or standby policy.

Before M16.R.0261 can be declared product-complete, the receiver-policy matrix in:

```text
docs/worklog/2026-09-14-airplay-product-behavior-research.md
```

must be reviewed, implemented where in scope and physically validated where behavior is externally visible.

Already accepted invariants remain:

```text
real playback activation -> AUDIO(9)
normal end while AirPlay owns AUDIO -> HOME
manual source choice -> user wins
Sony SOUND EFFECT remains authoritative
```

## D-016 — AirPlay receiver behavior matrix is accepted

**Status:** ACCEPTED PRODUCT REQUIREMENT

The operator reviewed and accepted the behavior direction documented in `docs/worklog/2026-09-14-airplay-product-behavior-research.md`.

The accepted product semantics include:

```text
mere discovery/pre-connect      -> do not steal source
real playback activation        -> AUDIO(9)
Frank already on AUDIO          -> no redundant switch
pause                           -> stay on AUDIO; session remains owned
seek/flush/track change/gap     -> stay on AUDIO; no HOME bounce
clean disconnect                -> HOME if AirPlay still owns AUDIO
manual source/HOME selection    -> user wins; stop/flush PARTY and end/drop AirPlay when practical
new sender / fast reconnect     -> avoid HOME flash between immediately replacing sessions
network/sender death            -> cleanup; HOME only if AirPlay still owns AUDIO
AirPlay volume/mute             -> integrate with Sony master volume/mute rather than double-gain when practical
Sony SOUND EFFECT               -> never changed by AirPlay
metadata/transport hooks        -> preserve in backend architecture
Classic active sender policy    -> conservative single-active-session baseline
```

Only a session that still owns AUDIO may send Frank HOME when it ends.

## D-017 — active AirPlay playback must defeat Frank Auto Standby; wake-on-AirPlay is not required

**Status:** SUPERSEDED IN IMPLEMENTATION DETAIL by D-020

The product requirement remains that genuine AirPlay playback must not be interrupted by Frank Auto Standby, and wake-on-AirPlay is not required.

Earlier wording kept open the possibility of explicit FrankenSony timer management. Fresh PARTY-specific reverse now proves that Sony PARTY lifecycle itself participates in the native Auto Standby/power policy. Therefore no custom keepalive/timer workaround is to be designed unless contradictory physical evidence appears.

## D-018 — reuse Sony native PARTY UI before considering a custom AirPlay screen

**Status:** STRENGTHENED / SUPERSEDED by D-019

Earlier reverse proved individual PARTY metadata widgets. Fresh display-dispatch reverse now proves the stronger statement that `PB_MEDIA_AUDIO_PARTY=29` has an explicit normal Sony playback-screen path.

## D-019 — PB_MEDIA_AUDIO_PARTY=29 native Sony UI is the accepted primary AirPlay presentation architecture

**Status:** ACCEPTED STATIC ARCHITECTURE / PHYSICAL UI ACCEPTANCE PENDING

Static reverse proves both Sony normal-display entry points contain explicit media-type-29 branches:

```text
pb_normal_display()
pb_normal_first_display()
```

The PARTY branch performs:

```text
pb_normal_basebar_display(...)
pb_normal_show_party_mode_id()
pb_normal_show_party_wgt(1)
pb_party_mode()
```

Native PARTY metadata/state paths then drive real Sony WGL widgets for:

```text
title
artist
album
device/singer name
channel/bitrate context
playback state/icon
current time
total time
progress/timebar
```

PARTY stop/uninit hides the PARTY widgets and ID3 presentation through Sony's own cleanup path.

Shairport Sync 5.5.1 exposes matching metadata/session information (`minm`, `asar`, `asal`, `astm`, `caps`, `prgr`, `pbeg`, `pend`, `pfls`, `prsm`, `pvol`, `snam`), so the production adapter can map AirPlay state into the native Sony PARTY presentation rather than owning a parallel UI.

Accepted UI hierarchy:

```text
1. Sony native PARTY playback UI
2. expose/reuse additional native PARTY widgets if physical presentation needs adjustment
3. custom FrankenSony AirPlay screen only if native PARTY UI is physically disproved as usable
```

Album artwork is explicitly **not yet proved** on the PARTY UI. Shairport can provide cover art, but no native PARTY artwork setter has been established; artwork is optional/deferred and must not force a custom player architecture.

Primary proof:

```text
docs/worklog/2026-09-14-party-native-ui-product-capability-proof.md
```

## D-020 — Auto Standby is closed as a native Sony PARTY lifecycle concern

**Status:** ACCEPTED / ARCHITECTURALLY CLOSED

Fresh static reverse proves PARTY lifecycle directly participates in Sony power/Auto-Standby policy:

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

Therefore FrankenSony must **not** add periodic fake keys, a custom keepalive or an independent Auto-Standby timer hack for AirPlay.

Normal long-run product testing may still confirm that continuous PARTY/AirPlay playback remains powered beyond the operator's 30-minute interval, but this is validation of Sony's native behavior rather than an open architecture task.

Reopen Auto Standby engineering only if contradictory physical evidence appears.
