# Frank project governance

This file defines how evidence becomes project truth.

## Authority and source precedence

1. **Current GitHub `main` documentation + referenced exact artifacts** are canonical.
2. Runtime evidence from the real Frank can supersede an earlier static interpretation when both measure the same behavior.
3. Exact firmware/kernel/static reverse remains authoritative for ABI, offsets and code paths when runtime does not contradict it.
4. Google Drive is an artifact transport/archive channel, not a second source of truth.
5. Old chats, archived MDs, Cherry/DeepSeek transcripts and SQLite are historical evidence only. They can be mined for clues, commands or artifacts, but nothing is promoted without review.

A new session should not require the user to bring chats 03/04/05 again. Read `README.md`, `docs/CANONICAL_STATE.md`, then the linked evidence needed by the active gate.

## Evidence classes

- **[FIRMWARE✓]** exact static/disassembly evidence from the identified binary.
- **[KERNEL✓]** exact evidence from the identified module/driver/kernel.
- **[BUILD✓]** reproducible build/CI/ELF audit result.
- **[RUNTIME✓]** observed on the real Frank with a discriminating test.
- **[PHYSICAL✓]** audible/physical/product behavior observed on the real device.
- **[DESIGN]** current engineering choice based on the evidence above.
- **[OPEN]** unresolved hypothesis or missing link.
- **[SUPERSEDED]** previously useful route/conclusion that must not drive current work.
- **[LEGACY-UNAUDITED]** historical installed state or artifact that exists but is not trusted until independently reviewed.

## Permanent engineering rules

1. Define the discriminant before running variants.
2. After two reasonable attempts without a new discriminant, stop that hypothesis.
3. `ioctl == 0` or API success does not prove DSP consumption or correct product behavior.
4. Silence alone does not refute an architecture.
5. Separate: call accepted → state changed → DSP consumed → physical output → product behavior correct.
6. Preserve hashes, Build IDs, offsets, CI logs and exact binaries supporting important conclusions.
7. Do not resurrect a superseded route merely because a new error appears elsewhere.
8. Prefer the native Sony lifecycle to a shorter auxiliary path when product behavior requires Sony processing.
9. Never copy offsets/ABIs to another firmware/device without revalidation.
10. Keep the current gate narrow. Do not combine lifecycle, PCM feed and product-quality validation into one first test.

## Operational authority

The former GREEN / YELLOW / RED zoning belonged to the old multi-agent DeepSeek/Cherry orchestration and is deliberately **not** part of the current process.

ChatGPT has standing authority to proceed autonomously with normal engineering work that is reversible or non-persistent, including:

- static reverse and binary analysis;
- documentation;
- source changes and refactors;
- CI/build workflows;
- hashes and artifact audits;
- read-only inspection;
- narrow non-persistent probes whose failure mode is understood and does not write persistent device state.

Stop and obtain explicit operator authorization before actions that can persistently alter or materially endanger the Frank, including:

- firmware flashing or installing a new firmware image;
- NAND/MTD/UBI writes or destructive filesystem operations;
- bootloader/fast-init persistent writes not already covered by an explicitly approved procedure;
- soldering or hardware modification;
- destructive recovery steps;
- any action whose rollback is not clear from current evidence.

An unexpected result in ordinary engineering work is not a separate “zone”: preserve the output, reassess the hypothesis and do not escalate to a more invasive action merely to force progress.

## Documentation transaction rule

A technical gate is not complete until the repository records:

- what was tested;
- exact artifact/hash when relevant;
- expected discriminant;
- observed result;
- classification (PASS / FAIL / OPEN / SUPERSEDED);
- the resulting next gate.

`docs/CANONICAL_STATE.md` should always contain the exact restart point. Detailed reverse belongs beside the relevant code/probe (for example `diagnostics/xif-party-probe/REVERSE_NOTES.md`) and is linked from the canonical state rather than duplicated everywhere.

## Google Drive policy

Drive remains useful for:

- official firmware ZIP/BIN images;
- rootfs/module/binary dumps too large or inappropriate for Git;
- temporary build artifacts handed from ChatGPT to the operator;
- device logs/dumps delivered back for analysis.

Do not maintain a competing canonical changelog on Drive. Once evidence is reviewed, the conclusion and its artifact reference belong in GitHub.

## Legacy firmware policy

The currently installed custom M16.R.0260 is a **starting condition**, not a trusted reference implementation. Historical 0258/0259/0260 work created under the previous DeepSeek/Cherry workflow will be audited and, where useful, reimplemented under the current methodology. Until then it is explicitly `LEGACY-UNAUDITED` except for facts independently revalidated during current work.
