# Frank roadmap

This roadmap tracks only work that belongs to the current engineering process. Historical DeepSeek/Cherry plans are not inherited automatically.

## Priority 0 — clean official M16.R.0257-derived baseline

This workstream was intentionally pulled forward after the real installed M16.R.0260 `bdpprog` was identified as an unaudited third binary variant:

```text
installed MD5
9ef93a4d6008baab837c77423dadfb1b

!= official 0257
!= preserved known 16-byte telnet patch
```

The current project will therefore stop using legacy 0260 as the active engineering baseline before resuming AirPlay runtime Gate A.

Target baseline:

```text
official M16.R.0257
+ persistent direct-root telnet only
+ no username/password
+ no unrelated 0258/0259/0260 legacy modifications
```

Ordered work:

```text
exact official 0257 inputs + hashes
 -> reproducible extraction
 -> audit MediaTek/Sony repack chain
 -> audit 0257/0259/0260 version + ID/checksum changes
 -> implement minimal telnet/root delta
 -> deterministic repack
 -> byte/file diff manifest
 -> choose minimum updater-visible version proven necessary
 -> independent package audit
 -> CD
 -> update through normal Frank UI
 -> boot/telnet/binary identity verification
```

No NAND/MTD/UBI write through telnet is part of this plan.

The candidate direct-root design is currently:

```text
bdpprog: independently validated historical 16-byte hook structure
command: /usr/sbin/telnetd &  ->  /bin/t -l /bin/sh &   (same 19 bytes)
rootfs:  /bin/t -> /usr/sbin/telnetd
```

This remains DESIGN until rebuilt from official 0257 and audited.

## Priority 1 — AirPlay Classic native integration

Current stage after the baseline reset:

```text
Classic transport PASS
  -> EffectSound product route SUPERSEDED
  -> native PARTY/AudioIn static architecture PASS
  -> standalone-XIF model CLOSED by physical v4 host-boundary PASS
  -> direct FunctionStatus Gate A v5 SOURCE/BUILD READY, RUNTIME ON HOLD
  -> CLEAN 0257 BASELINE [CURRENT BLOCKER]
  -> Gate A v5 on clean baseline: TV=4, AUDIO=9
  -> Gate B PARTY lifecycle/source isolation, no PCM
  -> Gate C minimal native PARTY PCM + SOUND EFFECT behavior
  -> production Shairport backend
  -> long-run acceptance
```

### Gate A — read-only source identification

Goal:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

The current v5 design resolves `_u1_Func_Status` from the actual running ELF symbol table and reads one byte from `/proc/<pid>/mem` read-only. It has no XIF, ptrace, process-write, PARTY or PCM capability.

Do not run it until the clean baseline has booted and its executable identities match the project-built firmware.

### Gate B — lifecycle and source isolation

Goal: prove that Sony PARTY lifecycle can execute in native host context while AUDIO remains selected and TV/other sources stay isolated.

The old pre-v4 standalone-XIF lifecycle artifact is superseded for physical use. Gate B must use the source guard and native host-context control path selected after Gate A.

Intended lifecycle remains:

```text
AUDIO(9) guard
 -> configure PARTY 44.1 kHz
 -> start
 -> verify AUDIO(9)
 -> PARTY STOP
 -> verify AUDIO(9)
 -> exit
```

No PCM.

### Gate C — first native PCM

Goal: feed a short, controlled LPCM stereo 16-bit / 44.1 kHz stream through PARTY while AUDIO is selected.

This is not merely an audible-sound test. Validate:

- clean speed/pitch;
- no physical RCA dependency;
- no output while TV/another function is selected;
- SOUND EFFECT policy actually applies;
- speaker distribution matches native Frank behavior/golden path;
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

## Priority 2 — remaining legacy firmware feature audit/reimplementation

The baseline reset above intentionally handles only persistent direct-root telnet now. Other historical 0258/0259/0260 behavior remains quarantined.

After AirPlay Classic is accepted, independently evaluate whether any legacy features deserve reimplementation, including:

- fast-init / Force UPG behavior;
- Sony endpoint/update policy;
- region-free behavior;
- security hardening;
- other historical debug/temporary changes.

Do not copy the legacy implementation wholesale.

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
