# XIF PARTY / AudioIn reverse notes — M16.R.0257

Status: static evidence for the native AirPlay ingress candidate. These notes describe the exact M16.R.0257 baseline binaries and must not be reused as raw addresses on another firmware without revalidation.

## Product invariant

AirPlay is assigned to the user-selected **AUDIO** function. It must never be audible while TV/ARC/optical or another Frank function is selected. The intended design is to reuse Sony's software PARTY producer inside the native AudioIn/MPC playback path, not to inject PCM through EffectSound/AudMix.

## Function routing in `bdpprog`

`pb_func_trans_refresh_proc` @ `0x0057D620` proves the relevant function IDs for AudioIn routing:

- FunctionStatus `4` -> AudioIn table `2` (**TV**)
- FunctionStatus `9` -> AudioIn table `1` (**AUDIO**)

The AUDIO table was previously identified as the LINEIN/RCA table. The AirPlay design does not change the front-panel/source selection; AUDIO remains the user-visible slot.

## PARTY playback construction in `bdpprog`

`pbk_party_listener_start` @ `0x00583058` builds the normal playback request:

- zeroes the 168-byte start structure;
- stores media type `29` at stack offset `+0x08`;
- stores input-table value `1` at stack offset `+0x74`;
- submits it through `pb_send_appmsg()` @ `0x005913E0`.

No direct FunctionStatus setter is called by this routine.

## PARTY reaches the common AudioIn playback path

`pb_start_media_playback` @ `0x005A56F4`:

1. calls `a_cfg_sound_effect_logic_playback()` @ `0x00549154` before source dispatch;
2. dispatches media types through its jump table;
3. media `25` (AudioIn), `28` (Audio USB) and `30` branch to the common AudioIn block at `0x005A5C64`;
4. media `29` (PARTY) branches to `0x005A5C14` for a small playing-music/karaoke preparation and then falls through to the same common block at `0x005A5C64`;
5. the common block calls `pb_start_audio_in_playback()` @ `0x00599AC8`.

Therefore PARTY is not an EffectSound/post-output shortcut; it is started through the same high-level AudioIn playback function.

## PARTY stream description is native LPCM stereo

Inside `pb_start_audio_in_playback` @ `0x00599AC8`, the `media == 29` branch at `0x00599C64` fills the stream description with:

- channel mode = `6` -> STEREO;
- codec mode = `4` -> LPCM;
- sample rate = current PARTY frequency state;
- sample size = `16` bits;
- valid/enabled flag = `1`.

The function then feeds the AudioIn table to `c_pbmg_set_audio_in_table()` and enters normal `c_pbmg_play()` ownership.

## PARTY deliberately avoids physical input selection

`CLpAudioInMediaManager::fgIsMediaAudioParty()` @ `liblp.so:0x003DA07C` is exact:

```text
media == 29 -> true
```

`CLpAudioInMediaManager::mrSwitchAudioInput()` @ `0x003DA090` has three distinct branches:

- physical AudioIn: select table entry and call `CLpAudioInMpcWrapper::mrSwitchAudioInput(...)`;
- Audio USB: call the wrapper with its USB selection;
- Audio PARTY: call `fgIsMediaAudioParty()` at the branch beginning around `0x003DA3A4`, then return success (`0`) **without calling** `CLpAudioInMpcWrapper::mrSwitchAudioInput(...)`.

This is the key static isolation proof: PARTY remains in the AudioIn/MPC media manager but intentionally does not switch to LINEIN, TV, HDMI or another physical input.

## Physical-input switch wrapper

`CLpAudioInMpcWrapper::mrSwitchAudioInput(PB_AUDIO_IN_SEL_E, ...)` @ `0x003FDADC` is the routine used by physical/USB branches to map the Sony input selection and send MPC command `39`. The PARTY branch above does not enter this routine.

## PARTY PCM format

Sony's internal PARTY test path and driver semantics establish the software sample format as interleaved S16 stereo:

```text
4 bytes per frame = 16-bit L + 16-bit R
```

This matches Shairport Classic decoded PCM without requiring a container or a 24/32-bit conversion.

## PARTY frequency enum

The native XIF PARTY frequency enum is:

- `0` = 32000 Hz
- `1` = 44100 Hz
- `2` = 48000 Hz

Classic AirPlay therefore uses enum `1` / 44.1 kHz through the Sony PARTY API. No manual EffectSound `SE_DEFAULT_FS` programming is part of this design.

## XIF client boundary (`libX2.so`)

The exact M16.R.0257 rootfs packfile places Sony's XIF client library at:

```text
/usr/local/lib/libX2.so
```

`/usr/lib/libX2.so` is not the Frank rootfs path. CI has an explicit guard against regressing to that stale path.

Relevant exported interfaces include:

- `xXIF::initialize()` / `finalize()`
- `xXIF::GetIF<xXIF_CStubInfo>()`
- `xXIF::GetIF<xXIF_CStubPlayback>()`
- `xXIF::getClientInfo()` / `ReleaseIF()`
- `xXIF_CStubInfo::info_function_of_syscon_get()`
- `xXIF_CStubPlayback::pbk_party_listener_start()`
- `xXIF_CStubParty::config_party_audio_frequency_set()`
- `xXIF_CStubParty::info_party_write_buffer_is_full()`
- `xXIF_CStubParty::req_party_output_samples_directly()` and shared-array variant
- `xXIF_CStubParty::pbk_party_stop()`

The static XIF service registry is at `libX2.so:0x00381C7C`, 35 records x 104 bytes. Relevant records:

```text
Party     index 11  identity 0.0  communication_type 1  endpoint STAR
Playback  index 19  identity 0.0  communication_type 1  endpoint STAR
Event     index 20  identity 0.0  communication_type 1  endpoint STAR
Info      index 21  identity 0.0  communication_type 1  endpoint STAR
```

So the standalone backend can remain a client of the already-running `bdpprog`, leaving Sony ownership of playback/MPC intact.

## Exact generated `GetIF<>` construction pattern

A fresh disassembly audit of `xXIF::GetIF<xXIF_CStubInfo>()` @ `libX2.so:0x0029DB54` closed the manual Party-construction question.

For the static service-list path (`list = 1`) the generated helper:

1. finds the 104-byte service record;
2. reads endpoint from record `+0x20` and communication type from `+0x1c`;
3. allocates the generated stub with `operator new`;
4. calls the generated **one-argument constructor** `(endpoint)`;
5. calls `xXIF_CStub::postConstructor(errorHandler, communicationType)`;
6. calls `xXIF_CStub::GetInterface()`.

This is the exact sequence used by the manual Party client. The exported 4-argument Party constructor exists, but it is not required to reproduce the observed generic `GetIF<>` path.

### Pre-registration cleanup distinction

The same `GetIF<>` disassembly proves a subtle ownership rule:

- after successful `GetInterface()`, normal cleanup uses `xXIF::ReleaseIF()`;
- if `GetInterface()` itself fails before registration completes, `GetIF<>` invokes the generated stub's **deleting destructor directly** rather than calling `ReleaseIF()`.

`xXIF::ReleaseIF()` @ `0x0032C898` performs bookkeeping first and then dispatches the deleting destructor through vtable offset `+0x14`.

For `xXIF_CStubParty`, the object vptr points at `_ZTV15xXIF_CStubParty + 8`; relocation at the corresponding vtable slot `+0x14` resolves to `_ZN15xXIF_CStubPartyD0Ev` @ `0x00377694`, confirming that this virtual call is the deleting destructor.

The Gate B bench mirrors this exactly: Party `GetInterface()` failure uses `_ZN15xXIF_CStubPartyD0Ev` directly; successfully acquired Party interfaces use `xXIF::ReleaseIF()` during normal teardown.

## Gate B lifecycle bench — build/audit PASS, runtime blocked

`frank_xif_party_probe` intentionally contains **no PCM injection call**.

Its normal Gate B command is self-contained:

```text
AUDIO(9) guard
 -> configure PARTY 44.1 kHz
 -> start listener
 -> settle
 -> verify source remains AUDIO(9)
 -> PARTY STOP(0)
 -> settle
 -> verify source remains AUDIO(9)
 -> exit
```

Future invocation, only after Gate A runtime passes and the canonical state authorizes Gate B:

```sh
./frank_xif_party_probe --active cycle
```

The old successful `guarded-start` behavior that left PARTY running until a separate stop command is **SUPERSEDED** and no longer exists in current source.

A separately explicit `--active emergency-stop` command exists only as recovery bench functionality; it is not part of the normal Gate B acceptance path.

Final CI after workflow-trigger cleanup:

```text
GitHub Actions run 34677050588
artifact id 10292877505
ZIP SHA256 ec40b526c92d28c93e84e35a8813a4d88976be8b72801f8948fe93003c690641
ELF SHA256 1571c22dc2709aa1884e84fe99a31bef85a584829c49120c38f74a94406b109d
```

The ELF is byte-for-byte identical to the previously independently audited lifecycle executable. Audit confirms ARMv6/EABI5/soft-float, interpreter `/lib/ld-linux.so.3`, only `libc.so.6` + `libdl.so.2`, `GLIBC_2.4` only, required start/verify/stop/verify markers, rollback stop path, and absence of both direct/shared PARTY PCM submission APIs.

Runtime Gate B remains **NOT AUTHORIZED / NOT EXECUTED** until Gate A passes.

## Dedicated read-only Gate A — accepted handoff READY

Gate A uses the separate source:

```text
frank_xif_gateA_status.c
```

That binary acquires only the `Info` XIF interface and reads `info_function_of_syscon_get()`. It contains no `Party`, `Playback`, start, stop, sample-rate or PCM-send capability.

Dedicated workflow:

```text
.github/workflows/frank-xif-gateA-status.yml
```

The status-only ELF remained byte-identical across packaging corrections. The final operator package adds a self-contained runbook without altering the executable.

Final accepted operator build:

```text
GitHub Actions run 34677160780
artifact id 10292054197
ZIP SHA256 1f1db7418799c31a5020320876048c8a15397cd187d137f31e8bed95a62d2f9e
ELF SHA256 071911a7385a3e894357bcf21df5d48e9dcd278a87c9adedbbf933825eff2c7c
```

Independent post-download audit confirms ARMv6/EABI5/soft-float, `/lib/ld-linux.so.3`, only `libc.so.6` + `libdl.so.2`, `GLIBC_2.4` only, correct `/usr/local/lib/libX2.so` path, matching bundled hash, and absence of Party/Playback/lifecycle/PCM capability.

The bundled README now also contains the complete operator procedure: dynamic `/mnt/*` USB discovery, exact-one-candidate guard, read-only libX2 precheck, TV observation, manual source change, AUDIO observation, expected outputs and abort conditions.

Current operator handoff, overwritten in place so its Drive ID remains stable:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank_xif_gateA_status_2026-09-12.zip
Drive file ID 13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
```

Runtime Gate A has **NOT YET BEEN EXECUTED**.

## Current conclusion

Static architecture gate: **PASS** for using PARTY as a software producer inside native AudioIn playback while avoiding the RCA/other physical-input switch.

XIF construction/ownership pattern: **PASS static**, including exact generic `GetIF<>` sequence and pre-registration cleanup distinction.

Gate A artifact/build audit: **PASS**; physical read-only FunctionStatus test pending.

Gate B artifact/build audit: **PASS**; runtime blocked until Gate A runtime PASS.

PCM/SOUND EFFECT physical-quality gate: **NOT YET EXECUTED**.
