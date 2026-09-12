# Frank — canonical current state

**Canonical scope:** AirPlay work validated under the current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed device state:** custom M16.R.0260 (**LEGACY-UNAUDITED** as a firmware implementation).  
**Static audio reverse baseline:** exact M16.R.0257 binaries/modules, with runtime checks where already performed.  
**Current priority:** AirPlay Classic product-quality integration through the native Sony audio path.

> This file is the restart point. If a new chat/session has only this repository, continue from here rather than rebuilding history from archived chats.

## 1. What is already closed

### AirPlay Classic transport — PASS

**[RUNTIME✓] [PHYSICAL✓]** Shairport Sync 5.5.1 Classic transport is stable on the Frank.

Validated behavior:

- discovery/session establishment works;
- Apple-Challenge works;
- music plays;
- pause/resume works;
- seek/track navigation works;
- disconnect/reconnect works;
- no spontaneous disconnect problem was observed in the accepted TEST5 run.

The decisive platform fix was forcing mbedTLS entropy to `/dev/urandom` on the Frank's old Linux environment. Do not reopen mDNS QU, TLS/PIN, Apple-Challenge or play-lock hypotheses without new evidence.

Frozen accepted TEST5 Shairport artifact:

```text
SHA256 c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e
```

Frozen test configuration:

```text
SHA256 1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

### 44.1 kHz support — PASS

**[FIRMWARE✓] [RUNTIME✓]** The Sony audio stack supports native 44.1 kHz. `SE_DEFAULT_FS` on MainDisp uses selector `0x00200152`; value `4` selects 44.1 kHz and value `5` selects 48 kHz. Runtime clock probing confirmed approximately 44.1 kframes/s after the official 44.1 selection.

Therefore, do not explain AirPlay quality problems by the obsolete claim that the Frank is internally locked to 48 kHz.

### EffectSound/AudMix PCM route — LAB PASS, PRODUCT SUPERSEDED

**[PHYSICAL✓] [SUPERSEDED]** The RM/AudMix/EffectSound route can carry PCM to the DSP and remains useful as a laboratory probe. TEST6.1 also proved that simply giving it correct 44.1 kHz does not make it a native source: quality degraded and Sony SOUND EFFECT/SOUND MODE behavior did not match the golden path.

Do not use this route as the final AirPlay backend.

### Golden product reference

The acceptance reference remains:

```text
iPhone
  -> AirPlay on LG OLED C2
  -> ARC/optical
  -> native Frank input
  -> Sony SOUND EFFECT / speaker processing
  -> speakers
```

The final backend must converge before the Sony processing policy, not after it.

## 2. Current architecture — PARTY as native software AudioIn ingress

The current static reverse has moved beyond the older “PARTY is only a promising candidate” state.

### Static chain now proved

**[FIRMWARE✓] [KERNEL✓]**

```text
PB_MEDIA_AUDIO_PARTY = 29
  -> pb_start_media_playback()
  -> global SOUND EFFECT playback policy is configured
  -> pb_start_audio_in_playback()
  -> stream metadata = LPCM / stereo / 16-bit / PARTY sample rate
  -> normal playback manager ownership
  -> CLpAudioInMediaManager
  -> PARTY branch detected
  -> physical input switch is deliberately skipped
  -> native AudioIn/MPC path continues
```

Important consequences:

- PARTY is not the EffectSound/AudMix auxiliary injection route;
- PARTY enters normal AudioIn playback ownership;
- PARTY uses software LPCM and does not need the physical RCA/LINEIN connector;
- Sony's PARTY PCM is 4 bytes/frame: interleaved S16 stereo, matching Classic AirPlay decoded stereo PCM;
- native 44.1 kHz is supported;
- PARTY is therefore the strongest native ingress architecture currently known.

Detailed reverse anchors are maintained beside the probe in:

`diagnostics/xif-party-probe/REVERSE_NOTES.md`

## 3. Source policy

**[DESIGN]** AirPlay belongs exclusively to the user-selected **AUDIO** function.

Static routing anchors:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

The backend must never auto-switch the Frank merely because an AirPlay client connects. It may maintain session state in the background, but audio output is allowed only while the operator has selected AUDIO.

The PARTY listener start path itself does not call a FunctionStatus setter. Runtime source isolation will still be tested before PCM is permitted.

## 4. XIF boundary

`/usr/local/lib/libX2.so` is the Sony cross-process client library used to talk to the already-running `bdpprog` ownership domain.

The static XIF registry contains the exact services needed by the current plan, including:

```text
Party
Playback
Info
Event
```

The preferred backend design is therefore a client of Sony's existing playback owner, not a second MPC owner created from scratch.

### Correct library path

The exact rootfs path is:

```text
/usr/local/lib/libX2.so
```

The earlier `/usr/lib/libX2.so` assumption was caught before runtime and is superseded.

## 5. Probe gates

### Static architecture gate — PASS

**[FIRMWARE✓] [KERNEL✓]** PARTY has been statically proved as a software producer inside native AudioIn playback while avoiding physical-input selection.

### Gate A — read-only XIF status

**Purpose:** prove the standalone XIF client boundary and real FunctionStatus values without any PARTY lifecycle or PCM activity.

A dedicated binary was created:

```text
frank_xif_gateA_status
```

It is intentionally status-only and contains no Party/Playback/start/stop/frequency/sample API references.

CI workflow:

```text
.github/workflows/frank-xif-gateA-status.yml
```

Latest status-only CI artifact at the pause point:

```text
GitHub Actions run 34673691815
artifact id 10292135270
artifact ZIP digest sha256:72a8ca79876fa63dcf5a317f9306f04ad6200dd2995b127ca6def9aa6021ab44
```

**[BUILD✓ partial]** CI build and static safety audit passed.  
**[OPEN]** The artifact still needs to be downloaded from that run, independently audited/hashed outside the runner, and then replace the temporary Drive handoff ZIP. No Gate A command has yet been executed on the Frank.

Planned runtime discriminant:

1. execute status-only probe while Frank is on TV; expected `FunctionStatus = 4`;
2. manually select AUDIO;
3. execute the same probe; expected `FunctionStatus = 9`;
4. any crash, ABI error or mismatch => stop and return to static reverse. No active PARTY call is allowed during Gate A.

### Gate B — lifecycle/source isolation, zero PCM

**NOT AUTHORIZED/EXECUTED YET.**

The lifecycle probe exists in `diagnostics/xif-party-probe`, but it must be made self-contained as `start -> verify source -> stop -> verify source` before physical use. Its purpose will be to validate PARTY ownership and prove that starting/stopping a listener leaves the Frank on AUDIO(9).

No PCM feed belongs in Gate B.

### PCM / SOUND EFFECT product gate

**NOT EXECUTED.** Only after Gate A and Gate B pass should a narrow PARTY PCM feed be built. The first physical PCM test must verify not just sound, but correct Sony SOUND EFFECT behavior and speaker distribution against the golden path.

## 6. What must not be reopened

Unless new evidence specifically contradicts them:

- AirPlay Classic protocol/mDNS/TLS/PIN investigation;
- Apple-Challenge entropy issue;
- EffectSound as product architecture;
- “Frank only supports 48 kHz”;
- TEST7 EffectSound variants;
- manual second ownership of MPC before proving the XIF/Party route fails;
- physical RCA/LINEIN selection as a requirement for PARTY.

## 7. Legacy firmware boundary

M16.R.0260 is installed and provides the current working access environment, but its historical 0258/0259/0260 modifications were created under the former DeepSeek/Cherry workflow and are **not canonized as trusted engineering**.

After AirPlay is declared complete, perform a clean audit/rebuild of that firmware work under current methodology. See `docs/legacy/README.md`.

## 8. Exact next action

Resume here:

```text
1. Download GitHub Actions artifact 10292135270 from run 34673691815.
2. Independently audit the ELF:
   - ELF32 ARM / EABI5 / ARMv6 / soft-float
   - interpreter /lib/ld-linux.so.3
   - GLIBC requirements compatible with Frank
   - exact /usr/local/lib/libX2.so path
   - absence of Party / Playback / start / stop / frequency / sample symbols/strings.
3. Record executable SHA-256 here and in the Gate A README/workflow evidence.
4. Replace the temporary Drive handoff package with this status-only artifact.
5. Run Gate A on real Frank: TV first, then AUDIO.
6. Commit the runtime result before designing/executing Gate B.
```

No need to retrieve chats 03/04/05 before doing this; their validated conclusions have been promoted into this repository.
