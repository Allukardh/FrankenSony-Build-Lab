# 2026-09-14 — Gate B zero-PCM native PARTY preflight

## Scope

Static audit of the exact canonical Sony `bdpprog` before any physical Gate B PARTY command.

Gate B purpose remains:

```text
native PARTY lifecycle/source isolation
ZERO PCM
```

No `party_data_send`, file-backed PCM helper, Shairport PCM, EffectSound or other audio injection belongs in this gate.

## Exact native CLI subtree

The Sony playback CLI exposes the PARTY subtree:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate [rate]
```

Separate PCM/test commands exist, including `party_data_send`; they are explicitly excluded from Gate B.

## Sample-rate command — exact syntax and enum

Handler:

```text
_party_set_sample_rate @ 0x0058D2A0
```

Static behavior:

```text
argc must equal 2
argv[1] -> a_atoi()
       -> config_party_audio_frequency_set()
```

Embedded Sony help:

```text
party_set_sample_rate [rate]
        [rate] 0 -> 32k
               1 -> 44.1k
               2 -> 48k
```

`config_party_audio_frequency_set @ 0x00582674` validates only 0/1/2 and stores the resulting frequency in:

```text
_ui4_party_listener_sample_rate @ 0x01858D98
```

Mapping:

```text
0 -> 32000
1 -> 44100
2 -> 48000
```

Therefore the Gate B command is exactly:

```text
playback party party_set_sample_rate 1
```

This is RAM/runtime configuration only; it does not send PCM.

## PARTY state command — exact meanings

Handler:

```text
_playback_cli_get_party_state @ 0x0058D2D0
```

It calls `pb_party_mode @ 0x00581398` and prints native Sony state strings.

Reversed mapping:

```text
pb_party_mode() == 0 -> LISTENER
pb_party_mode() == 1 -> SINGER / SHY SINGER
other                -> IDLE
```

For Gate B only these observations are expected:

```text
before listener start -> IDLE
listener active       -> LISTENER
after stop            -> IDLE
```

## Listener start — zero-PCM lifecycle

CLI handler:

```text
_playback_cli_party_listener @ 0x0058D348
 -> pbk_party_listener_start @ 0x00583058
```

`pbk_party_listener_start()`:

- prepares the native Sony playback start structure;
- sets media type `29` (`PB_MEDIA_AUDIO_PARTY`);
- sets PARTY input-table value `1`;
- submits through `pb_send_appmsg()`;
- resumes the native playback application path.

It does not contain a PCM payload and does not call the separate `party_data_send` helper.

The command is exactly:

```text
playback party party_listener_start
```

## PARTY stop

CLI handler:

```text
_playback_cli_party_stop @ 0x0058D328
 -> pb_party_send_stop_internal_msg @ 0x005814C0
```

The stop helper sends the native internal PARTY stop message. The downstream Sony stop path calls `pb_stop_media_playback()` for the active PARTY mode and pauses the relevant playback app state.

Command:

```text
playback party party_stop
```

No PCM is involved.

## Gate A source guard reused by Gate B

Accepted native source observation:

```text
setreg_rw r FUNCTION_OF_SYSCON
```

Expected throughout Gate B:

```text
FUNCTION_OF_SYSCON: 0x09
```

Source switching remains manual only. Gate B must not invoke any function-switch command.

## Physical Gate B sequence

With Frank manually on AUDIO:

```text
log_stop
setreg_rw r FUNCTION_OF_SYSCON
playback party get_party_state
playback party party_set_sample_rate 1
playback party party_listener_start
playback party get_party_state
setreg_rw r FUNCTION_OF_SYSCON
playback party party_stop
playback party get_party_state
setreg_rw r FUNCTION_OF_SYSCON
log_stop_fn
```

Expected observations:

```text
initial source     0x09
initial PARTY      IDLE
active PARTY       LISTENER
source while PARTY 0x09
stopped PARTY      IDLE
final source       0x09
```

If the first `get_party_state` immediately after `party_stop` still reports `LISTENER`, do not issue a second stop blindly. Allow the asynchronous internal stop message to process, then query `get_party_state` again. The discriminant is transition to `IDLE`, not a fixed timing assumption.

## Safety boundary

```text
persistent writes       NONE
firmware/NAND writes    NONE
automatic source switch NONE
PCM send                NONE
party_data_send         PROHIBITED IN GATE B
XIF emulation           NONE
```

Gate C remains blocked until this sequence physically passes.
