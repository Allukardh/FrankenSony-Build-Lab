# AirPlay on Frank — product and architecture

## Product goal

Integrate AirPlay as a normal Frank source without sacrificing the Sony/MediaTek processing that makes the BDV-E2100 useful.

The backend is acceptable only if it converges before the Sony global audio policy so the device itself remains responsible for remix/upmix/downmix, speaker mapping, bass management and the selected SOUND EFFECT policy.

## SOUND EFFECT hierarchy

```text
AUDIO SETTINGS
  -> SOUND EFFECT
       -> OFF
       -> SOUND MODE
       -> DOLBY PRO LOGIC
       -> DTS NEO:6 MUSIC
       -> DTS NEO:6 CINEMA
       -> 2ch STEREO
```

SOUND MODE is not the whole audio chain; it is one policy under the global SOUND EFFECT selector.

## Acceptance criteria

AirPlay Classic is complete only when all of the following are true:

1. stable session establishment;
2. pause/resume/seek/track control works;
3. correct speed and pitch for prolonged playback;
4. clean output with no progressive digital degradation;
5. quality comparable to the OLED C2 -> ARC/optical -> Frank golden path;
6. SOUND EFFECT policies behave normally;
7. speaker distribution follows the Frank configuration;
8. volume/mute/source changes do not corrupt state;
9. reconnect works without reboot/reset;
10. flush/cleanup is predictable;
11. activating AirPlay automatically selects Frank's AUDIO function without requiring a separate manual source change;
12. normal AirPlay disconnect returns Frank to HOME when AirPlay still owns the AUDIO function.

Protocol success alone is not product success.

## Frozen protocol baseline

Shairport Sync 5.5.1 Classic TEST5 is the historical session-control reference; 5.6.3 is the operator-approved migration target, not yet qualified. The Apple-Challenge stall on the old Frank platform was fixed by explicitly using `/dev/urandom` in the mbedTLS build. That transport work is frozen unless the native backend requires a specific integration change.

## Architecture history in one line

```text
stdout -> EffectSound/AudMix     = useful lab proof, product superseded
native Sony PARTY -> AudioIn/MPC = current product architecture
```

## Current target

```text
iPhone / AirPlay
  -> Shairport Sync Classic (5.6.3 preferred target, qualification pending)
  -> Frank native backend
  -> Sony-native source control selects AUDIO(9)
  -> PB_MEDIA_AUDIO_PARTY (29)
  -> native AudioIn playback / MPC
  -> global SOUND EFFECT policy
  -> REMIX/PostMix/speaker mapping/bass management/DSP
  -> amplifiers/speakers
```

The audio backend should operate through the already-running Sony playback owner rather than creating a second MPC owner.

## Source policy

AirPlay is assigned to **AUDIO(9)**. TV is **4**.

Previous manual-only source selection is superseded. When a real AirPlay playback/session becomes active, Frank should automatically select AUDIO through a Sony-native control-plane path before PARTY audio becomes active.

Accepted behavior:

```text
AirPlay activation
 -> request AUDIO(9)
 -> verify complete native source transition (UI/VFD/registry/controls)
 -> enable PARTY audio

manual source change while session is active
 -> treat as user override
 -> stop/mute PARTY delivery rather than forcing AUDIO repeatedly

AirPlay disconnect while AirPlay still owns AUDIO
 -> stop/flush PARTY cleanly
 -> return Frank to HOME

AirPlay disconnect after a deliberate manual source override
 -> leave the user's current function alone
```

The previous recommendation to restore the pre-AirPlay function is superseded. The HOME transition must use a Sony-native path; a static candidate exists, but physical completion and resource release remain unproved. No HOME function number is assumed.

Wake-from-standby is out of current scope. Sony owns Auto Standby. Initial Classic session defaults: interruption=no, session timeout=60 s, activity grace=10 s, statistics enabled during qualification (D-027). Neither timeout commands HOME.

## Current testing sequence

```text
Gate A: native FunctionStatus TV=4 / AUDIO=9                         CLOSED/PASS
  -> Gate B1: PARTY start/state/stop, no PCM, AUDIO selected manually
  -> Gate B2: native source-control AUDIO activation + HOME return, no PCM
  -> Gate C: minimal PARTY PCM + Sony SOUND EFFECT verification
  -> backend integration with Shairport callbacks/delay/flush/lifecycle
  -> long-run product acceptance
```

Historical B1 CLI hierarchy was physically listed (do not repeat merely for context):

```text
root -> app -> playback -> party
```

Never collapse these gates into one first physical test.

## Retrospective audit qualification (2026-12-03)

The native PARTY/AudioIn ingress is statically corroborated, not a completed PCM or acoustic quality test. The native buffer has distinct physical capacity and fullness threshold, and an overflow branch that can discard old audio while reporting success. Do not infer DAC delay from the fullness flag or offered-byte counter. Native mute handling, sample byte order, clock and downstream SOUND EFFECT remain acceptance debt. See [PCM contract review](../worklog/2026-12-03-audit-party-pcm-buffer-contract.md). Historical audit hold ended by D-028; this is not a physical test authorization.
