# 2026-09-14 — Gate B zero-PCM native PARTY preflight

## Scope

Gate B remains strictly:

```text
native PARTY lifecycle/source isolation
ZERO PCM
```

No `party_data_send`, file-backed PCM, Shairport PCM, EffectSound or other audio injection belongs in this gate.

## Static PARTY surface

The canonical Sony `bdpprog` contains a hierarchical CLI tree.

Top-level playback entry:

```text
VA       0x01859E40
name     playback
handler  NULL
child    0x01859E70
help     Playback commands
access   0
```

Within the playback child table, PARTY is another directory:

```text
VA       0x0185A218
name     party
handler  NULL
child    0x0185A2C0
help     party mode test
access   0
```

The PARTY child table includes:

```text
party_listener_start     handler 0x0058D348  access 0
party_stop               handler 0x0058D328  access 0
get_party_state          handler 0x0058D2D0  access 0
party_set_sample_rate    handler 0x0058D2A0  access 0
party_data_send          handler 0x0058D224  access 0   [PROHIBITED IN GATE B]
```

### Sample rate

`party_set_sample_rate` accepts one argument:

```text
0 -> 32000
1 -> 44100
2 -> 48000
```

Therefore Gate B will eventually use `party_set_sample_rate 1` after entering the PARTY directory.

### Lifecycle state

`get_party_state` uses Sony's native PARTY mode state. Gate B expects:

```text
before listener start -> IDLE
listener active       -> LISTENER
after stop            -> IDLE
```

`party_listener_start` reaches `pbk_party_listener_start()` and creates the native `PB_MEDIA_AUDIO_PARTY=29` lifecycle without embedding a PCM payload. `party_stop` sends the Sony internal PARTY stop message. The stop path may be asynchronous.

## Physical attempt 1 — command-path rejected before PARTY

Captured physical output:

```text
file    saida(20260914-011510)
size    698 bytes
MD5     febd8badaf1327cdddda0d71ae82e416
SHA256  c5d003eade8131133aab158ac858ec1341f6e88f8491f802e94eca1c22caa7f5
```

Frank was manually selected on AUDIO. Native source reads before, during and after the attempted command sequence all returned:

```text
FUNCTION_OF_SYSCON: 0x09
```

Every attempted one-line hierarchical PARTY command was rejected by the CLI parser:

```text
playback party get_party_state
 -> Invalid command

playback party party_set_sample_rate 1
 -> Invalid command

playback party party_listener_start
 -> Invalid command

playback party party_stop
 -> Invalid command
```

Classification:

```text
selected source remained AUDIO(9)    PHYSICAL PASS
PARTY handler reached                NO
PARTY sample rate changed            NO
PARTY listener started               NO
PARTY stop executed                  NO
PCM sent                             NO
side effect from rejected commands   NONE OBSERVED
Gate B lifecycle result              NOT EXECUTED
```

This is **not** a PARTY lifecycle failure. It is a CLI command-path/access failure occurring before any PARTY handler executes.

## Corrected CLI model

Fresh reverse of the canonical parser shows that the Sony CLI is hierarchical. Mandatory commands include:

```text
cd       Change directory    access 7
ls       List commands       access 7
whoami   Get access right    access 7
suadmin  Change access right access 7
sumtk    Change access right access 7
```

Therefore `playback party ...` must not be treated as a shell-like multiword path. The native model is directory navigation, conceptually:

```text
cd playback
cd party
<party command>
```

However syntax was only half of the problem.

## Access-right boundary — decisive finding

The fixed service credential used for the accepted M16.R.0259 CLI:

```text
bp2012somt80
```

is hardcoded to call:

```text
SetAccessRight(5)
```

The `playback` root entry, its `party` directory and all relevant PARTY commands are registered with:

```text
access = 0
```

The parser applies access filtering before exposing/executing commands. Therefore the absence of `playback` from the access-5 `Help` output and the physical `Invalid command` result are expected.

This closes the ambiguity:

```text
one-line path syntax       WRONG
current access right       5
required playback access   0
```

Do not retry PARTY commands under access 5.

## Native access-0 route under reverse

Sony already contains a native privilege path; no RAM/process write is justified at this stage.

The initial password handler calculates seven time-derived values through `calc_password()`. The fixed service credentials are separate special cases. Native mandatory commands `suadmin` and `sumtk` implement privilege transitions.

`sumtk` behavior is especially relevant:

```text
current access 0       -> already privileged
current access 4/5/6   -> promotion refused
other access           -> x_cli_passwd(6)
                       -> success sets access 0
```

Thus the current access-5 login cannot call `sumtk` to reach access 0. The intended native route is to enter through an eligible time-derived access class and then use `sumtk` with Sony's own second-stage password mechanism.

The time-derived password and its CLI encoding are being reversed offline before any physical privilege test. Until that is complete, do not use RAM pokes, process writes, firmware patches or undocumented privilege forcing merely to enter the playback tree.

## Gate A source guard reused by Gate B

Accepted source observation remains:

```text
setreg_rw r FUNCTION_OF_SYSCON
```

Required throughout the eventual lifecycle test:

```text
FUNCTION_OF_SYSCON: 0x09
```

Source switching remains manual only.

## Safety boundary

```text
persistent writes       NONE
firmware/NAND writes    NONE
process/RAM writes      NONE
automatic source switch NONE
PCM send                NONE
party_data_send         PROHIBITED IN GATE B
XIF emulation           NONE
```

## Current status

```text
Gate A FunctionStatus     PHYSICAL PASS / CLOSED
Gate B PARTY lifecycle    ACTIVE / BLOCKED ON NATIVE CLI ACCESS 0
Gate C native PCM         BLOCKED
```

Next discriminant is native access-0 authentication and read-only CLI-tree visibility. PARTY lifecycle must not be executed until that access boundary is physically closed.
