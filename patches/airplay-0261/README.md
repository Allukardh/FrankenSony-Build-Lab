# M16.R.0261 — AirPlay payload (in progress)

Text-only, reproducible patch pipeline for the reserved 0261 payload. Proprietary Sony binaries are **not** committed.

## Input

Accepted corrected **M16.R.0260** `bdpprog`:

```text
size    25946932
SHA256  2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
```

## D-034 — `party_stop_native` CLI command

Decision D-034 (2026-12-22): the AirPlay backend ends a session through one new CLI command in the `playback -> party` tree. Its handler calls the existing native `pbk_party_stop(0)` (0x5831b4), the same producer the on-screen stop item and the served `xParty` method (FuncID 0x76) use, so the accepted cleanup + HOME path runs (playback message 16 -> `pb_party_stop` -> `pb_send_msg_and_resume_home`). The old `party_stop` (message 22 -> `pb_party_stop_internal`) stays B1-only.

Patch (`build_bdpprog_0261.py`) — all checked against the exact accepted image:

```text
handler  0x112e860  mov r0,#0 ; bl pbk_party_stop ; mov r0,#0 ; bx lr
table    0x112e600  copy of the 24 playback->party entries + entry 25 (party_stop_native)
strings  name 0x112e8a0, description 0x112e8b8
node     0x185a224  repointed 0x185a2c0 -> 0x112e600
```

Placement is inside a `.rodata` zero gap in the R-X `PT_LOAD` (0x8000–0x18493c4).

Output draft identity:

```text
size    25946932
SHA256  637bc15a27ef0a1eacab721701f626e48ad03d71f9552af0a6602d150a93b328
```

## Offline verification already performed

1. static decode of the handler (`bl #0x5831b4`, r0 = 0 before the call);
2. parse of the relocated table (25 entries, entry 24 = `party_stop_native`);
3. node pointer reads 0x112e600;
4. Unicorn emulation of the handler reached `pbk_party_stop` with r0 = 0.

## Not done yet

- The `psesony -> party` tree (node 0x185ddfc, table 0x185e9d8) is **not** patched. Decision recorded: start with the documented `playback` tree.
- No rootfs/package rebuild, no independent audit script, no physical validation, no flash.

## Independent audit

`audit_bdpprog_0261_independent.py accepted_0260_bdpprog patched_bdpprog` — recomputes from the two files (does not import the builder): source/output sha, handler decode (`mov r0,#0 ; bl #0x5831b4 ; mov r0,#0 ; bx lr`), table copy + new entry, node pointer, strings, and that the byte diff is confined to the expected windows. PASS on the draft; a tampered byte elsewhere gives FAIL.
