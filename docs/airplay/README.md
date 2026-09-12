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
10. flush/cleanup is predictable.

Protocol success alone is not product success.

## Frozen protocol baseline

Shairport Sync 5.5.1 Classic is the accepted protocol baseline. The Apple-Challenge stall on the old Frank platform was fixed by explicitly using `/dev/urandom` in the mbedTLS build. That transport work is frozen unless the native backend requires a specific integration change.

## Architecture history in one line

```text
stdout -> EffectSound/AudMix     = useful lab proof, product superseded
native Sony PARTY -> AudioIn/MPC = current product architecture
```

## Current target

```text
iPhone / AirPlay
  -> Shairport Sync 5.5.1 Classic
  -> Frank native backend
  -> Sony XIF Party client
  -> PB_MEDIA_AUDIO_PARTY (29)
  -> native AudioIn playback / MPC
  -> global SOUND EFFECT policy
  -> REMIX/PostMix/speaker mapping/bass management/DSP
  -> amplifiers/speakers
```

The backend should be a client of the already-running Sony playback owner (`bdpprog`) through `/usr/local/lib/libX2.so`; do not duplicate MPC ownership unless this route is disproved.

## Source policy

AirPlay is assigned to **AUDIO(9)**. TV is **4**. The backend must not auto-switch sources. A connection may exist while another function is selected, but no stale buffered audio should burst when returning to AUDIO.

## Current testing sequence

```text
Gate A: read-only FunctionStatus via XIF
  -> Gate B: PARTY start/source-isolation/stop, no PCM
  -> Gate C: minimal PARTY PCM + Sony SOUND EFFECT verification
  -> backend integration with Shairport callbacks/delay/flush/lifecycle
  -> long-run product acceptance
```

Never collapse these gates into one first physical test.
