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

`/usr/lib/libX2.so` is not the Frank rootfs path. The CI now has an explicit guard against regressing to that stale path.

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

## Future lifecycle probe (Gate B bench)

`frank_xif_party_probe` intentionally contains **no PCM injection call**.

It can acquire `Info`, `Playback` and `Party`, configure PARTY to 44.1 kHz, start a listener only while the function is AUDIO(9), re-read the source and issue the native `PARTY STOP(0)` path.

Corrected lifecycle build CI run `34673504112` passed. Exact generated probe:

```text
SHA256 33e075ce14c87a8afccc5b8f806cf34fe41ea8b39c10882aa2364207f7e8b2d3
ELF32 ARM / EABI5 / ARM1176 (ARMv6) / soft-float
interpreter /lib/ld-linux.so.3
NEEDED libc.so.6, libdl.so.2
required symbol versions: GLIBC_2.4 only
default libX2 path: /usr/local/lib/libX2.so
```

The artifact was independently unpacked after CI and the internal `.sha256` matched byte-for-byte. The build gate explicitly fails if either the stale `/usr/lib/libX2.so` path or `req_party_output_samples_directly` appears in the lifecycle-only binary.

**Important:** this lifecycle binary is not the Gate A runtime artifact and is not yet approved for Gate B physical use. Its successful `guarded-start` path currently leaves PARTY running until a separate stop command. Before Gate B, it must be changed to a self-contained:

```text
start -> verify source -> stop -> verify source
```

cycle.

## Dedicated read-only Gate A

Gate A now uses the separate source:

```text
frank_xif_gateA_status.c
```

That binary acquires only the `Info` XIF interface and reads `info_function_of_syscon_get()`. It contains no `Party`, `Playback`, start, stop, sample-rate or PCM-send capability.

Dedicated workflow:

```text
.github/workflows/frank-xif-gateA-status.yml
```

Current CI identity at the documentation pause point:

```text
GitHub Actions run 34673691815
artifact id 10292135270
artifact ZIP digest sha256:72a8ca79876fa63dcf5a317f9306f04ad6200dd2995b127ca6def9aa6021ab44
```

Build/static audit: **PASS**. Independent post-download ELF/hash audit and physical runtime: **NOT YET EXECUTED**.

## Current conclusion

Static architecture gate: **PASS** for using PARTY as a software producer inside native AudioIn playback while avoiding the RCA/other physical-input switch.

Runtime Gate A (dedicated read-only XIF FunctionStatus): **NOT YET EXECUTED**.

Runtime Gate B (PARTY lifecycle, no PCM): **NOT YET EXECUTED**.

PCM/SOUND EFFECT physical-quality gate: **NOT YET EXECUTED**.
