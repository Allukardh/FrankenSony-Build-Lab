# Frank XIF PARTY probe

Static-reverse-driven client for the Sony/MediaTek XIF interfaces already present in **`/usr/local/lib/libX2.so`** on the Frank rootfs.

## Purpose

This probe exists to validate the **native** cross-process boundary before any Shairport backend is written:

- read current Frank function through `Info::info_function_of_syscon_get()`;
- acquire `Playback` and `Party` XIF stubs using Sony's own client infrastructure;
- configure PARTY at 44.1 kHz (`XIF_ConfigPartyFreq = 1`);
- start listener playback only while the Frank is manually on `AUDIO` (`FunctionStatus = 9`);
- verify that PARTY start does not change the selected Frank function;
- rollback with the canonical normal stop (`XIF_ConfigPartyStopState = 0`) if that invariant fails.

It **does not send PCM yet**. The goal is to prove ownership, IPC, source isolation and lifecycle first.

## Rootfs path proof

The M16.R.0257 rootfs packfile contains:

```text
file /usr/local/lib/libX2.so 0775 0 0 usr/local/lib/libX2.so
```

The probe therefore defaults to `/usr/local/lib/libX2.so`; `--libx2 PATH` remains available only as an explicit diagnostic override.

## Commands

Read-only default:

```sh
./frank_xif_party_probe status
```

Active commands are deliberately gated:

```sh
./frank_xif_party_probe --active guarded-start
./frank_xif_party_probe --active stop
```

Do not run the active commands on the Frank until the corresponding project gate authorizes the physical test.

## Architectural invariants

1. AirPlay belongs to the user-selected `AUDIO` function, never TV/ARC/optical.
2. The client never changes the Frank source itself.
3. `AUDIO(9)` is checked before PARTY start.
4. The source is checked again immediately after PARTY start.
5. Any source change caused by PARTY start triggers immediate Sony-native stop/rollback.
6. Playback ownership remains inside the existing `bdpprog`; this probe does not create MPC/AudioIn directly.
7. No EffectSound/AudMix ring is used.
8. The lifecycle-only gate contains no PCM injection method.

## Reverse anchors (M16.R.0257 baseline)

`libX2.so` exports the client-side interfaces used by this probe:

- `xXIF::initialize()` / `finalize()`
- `xXIF::GetIF<xXIF_CStubInfo>()`
- `xXIF::GetIF<xXIF_CStubPlayback>()`
- `xXIF::getClientInfo()` / `ReleaseIF()`
- `xXIF_CStubInfo::info_function_of_syscon_get()`
- `xXIF_CStubPlayback::pbk_party_listener_start()`
- `xXIF_CStubParty::config_party_audio_frequency_set()`
- `xXIF_CStubParty::pbk_party_stop()`

The PARTY class has no ready-made `GetIF<Party>` instantiation in `libX2.so`, so the probe reproduces the exact generic Sony sequence:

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

## Current gate

Build/static audit first. Gate A is `status` only and is read-only. No PCM is present in this binary.
