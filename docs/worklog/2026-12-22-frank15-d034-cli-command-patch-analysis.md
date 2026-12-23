# Frank 15 — D-034 implementation analysis: what adding `party_stop_native` requires

2026-12-22. Static analysis on the accepted 0260 `bdpprog` (2ce4ba87…). No patch written yet, no build, no device.

## CLI command table layout (decoded)

`playback_cli_attach_cmd_tbl` @0x58ec84: `ldr r0,[pc,#0xc]` (literal at 0x58ec98 → table 0x1859e40), `c_cli_attach_cmd_tbl(table, 2, 2, 0)`.

Command entries are **0x18-byte structs**:

```text
+0x00  name string pointer
+0x04  0
+0x08  handler function pointer
+0x0c  0
+0x10  description string pointer
+0x14  param count (0 in the party entries; 2 seen in the second table copy)
```

The `playback` table at 0x1859e40 has 7 entries (gdl, sdl, echo, "set xvColor", "set repeat mode", "get repeat mode", send_key) and one of them reaches the `party` node, whose entry is:

```text
name "party"  handler 0x0  subtable pointer 0x185a2c0  desc 0x010b527d
```

## The `party` table (0x185a2c0)

20+ entries, each with handler:

```text
party_listener_start  0x58d348      party_singer_start   0x58d338
party_stop            0x58d328      get_party_state      0x58d2d0
singer_test_reg_cbk   0x58ce88      singer_test_unreg_cbk 0x58ce54
party_set_sample_rate 0x58d2a0      party_data_send      0x58d224
party_set_total_time  0x58d128      party_set_cur_time   0x58d1d4
party_set_timer       0x58d1fc      party_icon_show      0x58d1a4
party_pbc_set         0x58d174      party_del_timebar    0x58d150
party_data_stop       0x58d118      party_set_singer_name 0x58d0ec
party_set_ch_type     0x58d0bc      party_set_title      0x58cff4
party_set_artist      0x58cfc8      party_set_album      0x58cf9c
```

A second copy of the same command set exists at 0x185e9d8 (same names/handlers, param count 2 for some entries) — the two likely belong to different model/language variants; which one is active has to be confirmed before patching.

## What the D-034 patch needs

1. **Handler code** — a small code cave: `mov r0,#0 ; bl pbk_party_stop(0x5831b4) ; mov r0,#0 ; bx lr` (following `pbk_party_stop(0)` = state 0 = stop + mute + resume HOME).
2. **Name string** — `"party_stop_native"` (can be appended to an existing string pool or placed in unused .rodata space).
3. **Description string** — e.g. "Stop party mode (native cleanup + HOME)".
4. **Table entry** — one new 0x18-byte entry appended to the active `party` table (or redirect the subtables' pointer to a rebuilt table with one more entry), and `param count 0`.
5. **Both copies** (if both are reachable) and the A/B rebuilt pipeline, then an independent audit like the 0260 one.

## Status

- Analysis recorded; **no patch authored, no build, no flash**.
- D-034 stands as accepted decision; implementation belongs to the 0261 payload.
- Open before coding the patch: which of the two `party` tables is the active one, and where there is free space adjacent to it (or a clean way to relocate it).
