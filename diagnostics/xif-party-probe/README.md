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

Its normal active command is a self-contained lifecycle cycle:

```text
AUDIO(9) guard
 -> configure PARTY 44.1 kHz
 -> start listener
 -> allow async bdpprog path to settle
 -> verify source is still AUDIO(9)
 -> PARTY STOP(0)
 -> allow teardown to settle
 -> verify source is still AUDIO(9)
 -> exit
```

Invocation, only after the canonical project state authorizes Gate B:

```sh
./frank_xif_party_probe --active cycle
```

A separate explicit recovery command exists only for a future abnormal Gate B situation:

```sh
./frank_xif_party_probe --active emergency-stop
```

Gate B contains **no PCM submission method**. Its purpose is ownership/lifecycle/source isolation only.

## XIF construction / cleanup fidelity

The generated Sony `GetIF<>` helper was re-audited in `libX2.so`.

For the static-service-list path it performs the same sequence used by the manual Party acquisition:

```text
getClientInfo(service)
 -> operator new
 -> generated stub 1-arg constructor(endpoint)
 -> postConstructor(errorHandler, communicationType)
 -> GetInterface()
```

If `GetInterface()` fails before registration is complete, Sony calls the generated stub's **deleting destructor directly**. It does not call `xXIF::ReleaseIF()` on that pre-registration failure path. The Party bench mirrors this distinction:

- pre-registration failure -> `xXIF_CStubParty::~xXIF_CStubParty()` deleting destructor;
- successfully acquired interface -> `xXIF::ReleaseIF()` during normal cleanup.

## Rootfs path proof

The M16.R.0257 rootfs packfile contains:

```text
file /usr/local/lib/libX2.so 0775 0 0 usr/local/lib/libX2.so
```

All current XIF code defaults to `/usr/local/lib/libX2.so`. The earlier `/usr/lib/libX2.so` assumption is superseded.

## Product invariants

1. AirPlay belongs to the user-selected `AUDIO` function, never TV/ARC/optical.
2. Client code must not change the Frank source itself.
3. `AUDIO(9)` is required before PARTY start.
4. Gate B success must end with PARTY stopped and the Frank still on AUDIO(9).
5. Playback ownership remains inside the existing `bdpprog`; standalone Frank code is an XIF client, not a second MPC owner.
6. No EffectSound/AudMix ring belongs to the product backend.
7. Gate A contains no active PARTY capability.
8. Gate B contains no PCM capability.
9. PCM is introduced only in a later gate after lifecycle/source isolation passes.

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

The Party class has no ready-made `GetIF<Party>` instantiation in `libX2.so`, so the lifecycle bench reproduces the generated Sony construction sequence explicitly.

The Party object allocation is intentionally larger than the minimum constructor footprint observed statically. Normal destruction after successful acquisition is performed by Sony's own `ReleaseIF()`.

## Detailed static evidence

See `REVERSE_NOTES.md` for the exact `bdpprog`, `liblp.so`, driver and XIF anchors proving the current PARTY/AudioIn architecture.

## Current gate

**Gate A remains the only physical gate currently pending.** The Gate B source/build may be prepared and audited, but Gate B must not be executed until Gate A passes and that result is committed to the canonical state.
