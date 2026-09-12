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

If runtime XIF/Party ownership fails for a new, well-instrumented reason, revisit the decision from evidence; do not automatically fall back to EffectSound.

## D-008 — use Sony XIF boundary

**Status:** ACCEPTED

Standalone Frank code should prefer `/usr/local/lib/libX2.so` to operate as a client of the existing `bdpprog` owner. Relevant services include `Info`, `Playback` and `Party`.

The former `/usr/lib/libX2.so` path is superseded.

## D-009 — AirPlay source is AUDIO(9), never automatic TV/source switching

**Status:** ACCEPTED

Firmware routing identifies TV=4 and AUDIO=9 for the relevant function state. AirPlay output is permitted only while the user has manually selected AUDIO. Connection state can exist in background; source selection remains user-controlled.

## D-010 — physical tests are gated

**Status:** ACCEPTED

Order:

1. Gate A: read-only XIF FunctionStatus.
2. Gate B: PARTY lifecycle/source isolation; no PCM.
3. Gate C: minimal PARTY PCM and SOUND EFFECT/speaker behavior.
4. Only then integrate a production Shairport backend with delay/flush/lifecycle.

Do not merge these into a convenience test.

## D-011 — old 0258/0259/0260 work is legacy, not canonical engineering

**Status:** ACCEPTED

0260 is the currently installed starting environment, but modifications developed under the earlier DeepSeek/Cherry process will be audited/reimplemented later. They are not trusted merely because they are installed or once worked.

## D-012 — documentation is part of gate completion

**Status:** ACCEPTED

Every meaningful validation or refutation must update `docs/CANONICAL_STATE.md` and the relevant detailed evidence before moving to the next gate. This is what makes new-chat continuation possible without importing old transcripts.
