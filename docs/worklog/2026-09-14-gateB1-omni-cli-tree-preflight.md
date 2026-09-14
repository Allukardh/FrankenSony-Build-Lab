# 2026-09-14 — Gate B1 OMNI CLI-tree preflight

**Status:** PHYSICAL PASS / PREFLIGHT CLOSED  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI firmware  
**Gate:** B1 — native PARTY lifecycle, zero PCM

## 1. Physical attempt 1 — OMNI PASS, root path corrected

Operator capture:

```text
file    saida(20260914-214436)
size    1877 bytes
MD5     c5dc6a4bf84b906a2567ab28cfd790da
SHA256  ce77fc9b002b2fe5c4339d49f686aac0133bfd78faf0f0adaa0f9f5519eef551
```

Relevant result:

```text
normal login -> boot                PASS
omni -> FRANK_OMNI                  PASS
root ls                             PASS
playback at root                    DISPROVED
PARTY handler reached               NO
PCM sent                            NO
```

Static resolution of `playback_cli_attach_cmd_tbl @ 0x0058EC84` against `cli_parser_attach_cmd_tbl @ 0x00F7EE00` proved:

```text
attachment group 2 = app / Application
root -> app -> playback -> party
```

## 2. Physical attempt 2 — corrected hierarchy PASS

Operator capture:

```text
file    saida(20260914-220513)
size    8888 bytes
MD5     1bfd573c5388784c19a1034fea3e3c13
SHA256  1370d3171b7e1105602f45a5f1d93176397f423bb90db83e79c15a5dda379565
```

Physical navigation:

```text
Command>cd app
 -> Application table visible
 -> playback: Playback commands visible

Command.app>cd playback
 -> Playback table visible
 -> party: party mode test visible

Command.app.playback>cd party
 -> PARTY table visible
```

The physical PARTY table contains exactly the audited Gate B1 controls:

```text
party_listener_start:   Party listener test start
party_stop:             Stop party mode test
get_party_state:        get party state
party_set_sample_rate:  set sample rate
```

It also exposes the separately known test/data controls including:

```text
party_data_send
party_data_stop
party_set_total_time
party_set_cur_time
party_set_timer
party_set_title
party_set_artist
party_set_album
...
```

`party_data_send` remains explicitly prohibited in Gate B1.

## 3. Classification

```text
M16.R.0260 OMNI access                 PHYSICAL PASS
root -> app                            PHYSICAL PASS
app -> playback                        PHYSICAL PASS
playback -> party                      PHYSICAL PASS
required zero-PCM PARTY controls       PHYSICAL PASS / VISIBLE
PARTY lifecycle executed               NO
PARTY sample rate changed              NO
PCM sent                               NO
side effect from preflight             NONE OBSERVED
```

Therefore the CLI-tree/access preflight is **CLOSED / PHYSICAL PASS**.

## 4. Gate B1 next physical discriminant

Gate B1 may now execute the already-audited native PARTY lifecycle while Frank is manually on AUDIO and with zero PCM:

```text
get_party_state
party_set_sample_rate 1
party_listener_start
get_party_state
party_stop
get_party_state
```

Source stability must still be independently checked through native `FUNCTION_OF_SYSCON = 0x09` before/during/after the lifecycle.

Expected PARTY state sequence:

```text
IDLE -> LISTENER -> IDLE
```

No `party_data_send`, file-backed PCM, Shairport PCM or other audio payload belongs in Gate B1.
