# Frank 15 — D-034 draft patch: built and verified offline (static + Unicorn)

2026-12-22. Draft only, in a scratch directory outside Git. Input = accepted 0260 `bdpprog` (2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186). No build, no flash, no device.

## What the draft does

| step | placement |
|---|---|
| new handler (16 bytes) | 0x112e860 — `mov r0,#0 ; bl 0x5831b4 ; mov r0,#0 ; bx lr` |
| relocated `party` table (25 entries) | 0x112e600 (copy of the 24 entries at 0x185a2c0 + 1 new) |
| new name string | `party_stop_native` |
| new description | `Stop party mode native (cleanup + HOME)` |
| node pointer repointed | 0x185a224 (was 0x185a2c0 → now 0x112e600) |

Placement is inside the `.rodata` zero gap at ~0x112e522 (974 bytes, zero references), which lives in the R-X `PT_LOAD` (0x8000–0x18493c4) — so the handler is executable there.

## Verification performed (offline)

1. **Static decode** of the patched handler: `mov r0,#0` / `bl #0x5831b4` / `mov r0,#0` / `bx lr`.
2. **Table parse** of the relocated table: 25 entries; entry 24 = `party_stop_native` with handler 0x112e860; entries 0–23 identical to the original.
3. **Node pointer** at 0x185a224 reads 0x112e600.
4. **Unicorn emulation** of the handler: reached `pbk_party_stop` with **r0 = 0** → PASS.

Patched draft sha256: `637bc15a27ef0a1eacab721701f626e48ad03d71f9552af0a6602d150a93b328`.

## Open before this becomes the real 0261 patch

- The second command-set copy at 0x185e9d8 (node pointer at 0x185ddfc, param_count 2 on some entries) was **not** patched — need to establish which table the BDV-E2100 model actually uses, and patch the right one (or both).
- The published pipeline needs the normal project form: script under `patches/cli-omni/`-style, exact input hash check, A/B rebuild, independent audit; the scratch script is not that.
- A real build + physical B2-B validation remain.

No gate change; D-034 accepted; 0260 untouched; 0261 reserved.

## Addendum — both `party` tables are live, under different CLI roots

`c_cli_attach_cmd_tbl` callers (bl/b scan with skipdata): `playback_cli_attach_cmd_tbl` passes table 0x1859e40 (the `playback` tree, node A), and `psesony_cli_attach_cmd_tbl` passes table 0x185cd70 (the `psesony` tree, node B). So the two `party` command sets are both attached, under different roots: `playback -> party` (documented: root -> app -> playback -> party) and `psesony -> party`.

The draft patch repointed only the `playback` node (0x185a224 -> 0x112e600). The `psesony` node (0x185ddfc) still points to its original table 0x185e9d8. Decision needed: add the command to both trees (each needs its own relocated copy, since table B has param_count 2 on some entries) or only to the documented `playback` tree.

Space: the .rodata gap used (0x112e600, ~0x3ce bytes) fits one table (0x258) + handler + strings only; a second relocated table would need another gap (e.g. the .hash zero-run at ~0x28469, 0x483 bytes — to be validated as unused).
