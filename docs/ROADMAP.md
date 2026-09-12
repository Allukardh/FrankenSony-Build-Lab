# Frank roadmap

This roadmap tracks only work that belongs to the current engineering process. Historical DeepSeek/Cherry plans are not inherited automatically.

## Priority 1 — AirPlay Classic native integration

Current stage:

```text
Classic transport PASS
  -> EffectSound product route SUPERSEDED
  -> native PARTY/AudioIn static architecture PASS
  -> Gate A read-only XIF status [NEXT PHYSICAL GATE]
  -> Gate B PARTY lifecycle/source isolation, no PCM [BUILD READY / RUNTIME BLOCKED]
  -> Gate C minimal native PARTY PCM + SOUND EFFECT behavior
  -> production Shairport backend
  -> long-run acceptance
```

### Gate A — read-only source identification

Goal: prove the standalone XIF boundary and the real function IDs on the Frank.

Expected:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

No PARTY lifecycle and no PCM.

The accepted Gate A operator package has passed CI and independent post-download audit and is staged in Drive `00_TRANSFER/FROM_CHATGPT`. Runtime is the only remaining Gate A step.

### Gate B — lifecycle and source isolation

Goal: prove that the Sony PARTY listener can be started/stopped through XIF while AUDIO remains the selected function and TV/other sources stay isolated.

Static/build preparation is complete. Current source implements:

```text
AUDIO(9) guard
 -> configure PARTY 44.1 kHz
 -> start
 -> settle
 -> verify AUDIO(9)
 -> native PARTY STOP(0)
 -> settle
 -> verify AUDIO(9)
 -> exit
```

Build/audit has passed and no PCM submission API is present. **Runtime remains blocked until Gate A passes and is recorded in `docs/CANONICAL_STATE.md`.**

### Gate C — first native PCM

Goal: feed a short, controlled LPCM stereo 16-bit / 44.1 kHz stream through PARTY while AUDIO is selected.

This is not merely an “audible sound” test. Validate:

- clean speed/pitch;
- no physical RCA dependency;
- no output while TV/another function is selected;
- SOUND EFFECT policy actually applies;
- speaker distribution matches the native Frank behavior/golden path;
- stop/flush returns the system cleanly.

### Production backend

Only after Gate C passes:

- integrate with Shairport output callbacks rather than `stdout | feeder`;
- use Sony buffer/backpressure information for pacing/delay;
- implement prepare/start/play/delay/flush/stop cleanly;
- keep AirPlay session independent from manual source selection;
- drop stale audio while not on AUDIO;
- validate long-run behavior and reconnection.

### AirPlay Classic completion

Declare `airplay concluido` only when the full criteria in `docs/airplay/README.md` pass.

## Priority 2 — firmware 0258/0259/0260 clean audit/rebuild

Triggered immediately after AirPlay Classic is accepted.

Do not trust or copy the legacy implementation wholesale. Re-establish desired features from official 0257/current-device evidence under the present methodology.

Primary targets:

- exact installed-state inventory;
- persistent root/telnet decision and clean implementation;
- remove legacy debug/temporary changes;
- fast-init / Force UPG reconciliation;
- Sony endpoint/update policy;
- region-free re-evaluation;
- security review;
- reproducible final firmware + rollback + hashes.

See `docs/legacy/README.md`.

## Priority 3 — AirPlay 2

Only after Classic uses the correct native audio backend.

Validate protocol/timing/rates independently and repeat the same audio-quality/source-isolation/SOUND EFFECT criteria.

## Priority 4 — additional modern media/network features

Candidates after the base is clean:

- Spotify Connect;
- exFAT;
- Samba/CIFS;
- DLNA renderer/native reuse;
- Miracast/Wi-Fi Direct/Bluetooth improvements as justified.

Each future feature gets its own evidence and acceptance criteria before becoming canonical.

## Deferred audio refinements

Bass/LFE/crossover/EQ refinements are deliberately deferred until the native main playback path is stable. Do not use them to mask a source-integration problem.
