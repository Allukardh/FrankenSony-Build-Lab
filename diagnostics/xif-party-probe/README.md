# Frank XIF PARTY probe bench

Static-reverse-driven XIF bench for the Sony/MediaTek interfaces already present in **`/usr/local/lib/libX2.so`** on the Frank rootfs.

> **Canonical state:** read `../../docs/CANONICAL_STATE.md` before executing anything from this directory.

## Two different binaries — do not confuse them

### `frank_xif_gateA_status.c`

This is the **only Gate A runtime source**.

Purpose:

- initialize Sony XIF;
- acquire only the `Info` interface;
- read `Info::info_function_of_syscon_get()`;
- release/finalize;
- exit.

It deliberately contains **no Party or Playback interface, no start/stop, no frequency setter and no PCM API**. The dedicated workflow `.github/workflows/frank-xif-gateA-status.yml` audits that property.

### `frank_xif_party_probe.c`

This is **future Gate B bench infrastructure**, not the Gate A executable.

It exercises the lifecycle-capable interfaces needed to investigate:

- `Playback` and `Party` XIF acquisition;
- PARTY 44.1 kHz configuration (`XIF_ConfigPartyFreq = 1`);
- listener start only while the Frank is manually on `AUDIO` (`FunctionStatus = 9`);
- source invariant checks;
- Sony-native normal stop (`XIF_ConfigPartyStopState = 0`).

It contains no PCM injection method, but **it is not yet authorized for physical Gate B use**. Before Gate B, the success path must be made self-contained as:

```text
start -> verify source -> stop -> verify source
```

The current lifecycle bench historically leaves PARTY started on a successful `guarded-start` until a separate stop command. That behavior is unsuitable for the final Gate B test and must be corrected first.

## Rootfs path proof

The M16.R.0257 rootfs packfile contains:

```text
file /usr/local/lib/libX2.so 0775 0 0 usr/local/lib/libX2.so
```

All current XIF code defaults to `/usr/local/lib/libX2.so`. The earlier `/usr/lib/libX2.so` assumption is superseded.

## Product invariants

1. AirPlay belongs to the user-selected `AUDIO` function, never TV/ARC/optical.
2. Client code must not change the Frank source itself.
3. `AUDIO(9)` is the required source before any future PARTY start.
4. Playback ownership remains inside the existing `bdpprog`; standalone Frank code is an XIF client, not a second MPC owner.
5. No EffectSound/AudMix ring belongs to the product backend.
6. Gate A contains no active PARTY capability.
7. Gate B contains no PCM capability.
8. PCM is introduced only in a later gate after lifecycle/source isolation passes.

## Reverse anchors (M16.R.0257 baseline)

`libX2.so` exports the relevant client-side interfaces:

- `xXIF::initialize()` / `finalize()`
- `xXIF::GetIF<xXIF_CStubInfo>()`
- `xXIF::GetIF<xXIF_CStubPlayback>()`
- `xXIF::getClientInfo()` / `ReleaseIF()`
- `xXIF_CStubInfo::info_function_of_syscon_get()`
- `xXIF_CStubPlayback::pbk_party_listener_start()`
- `xXIF_CStubParty::config_party_audio_frequency_set()`
- `xXIF_CStubParty::pbk_party_stop()`

The PARTY class has no ready-made `GetIF<Party>` instantiation in `libX2.so`, so the lifecycle bench reproduces the generic Sony sequence:

```text
getClientInfo("Party")
 -> operator new
 -> xXIF_CStubParty(endpoint)
 -> postConstructor(errorHandler, communicationType)
 -> GetInterface()
 -> ...
 -> ReleaseIF()
```

The object allocation is intentionally larger than the minimum constructor footprint; destruction is performed by Sony's own `ReleaseIF()` and the same libstdc++ `operator new` resolved after `libX2.so` is loaded.

## Detailed static evidence

See `REVERSE_NOTES.md` for the exact `bdpprog`, `liblp.so`, driver and XIF anchors proving the current PARTY/AudioIn architecture.

## Current gate

**Gate A only.** The dedicated status-only CI artifact has been built but has not yet been executed on the Frank. See `../../docs/CANONICAL_STATE.md` for the exact continuation and artifact identity.
