# Frank evidence index

This index connects canonical conclusions to the repository artifacts that support them.

## AirPlay transport / Classic

### Runtime launch/test helpers

- `runtime/frank-airplay-test4.sh` — historical test stage; not current product state.
- `runtime/frank-airplay-test5.sh` — accepted Classic transport test stage associated with the TEST5 protocol breakthrough.

### Build/source patches

- `patches/classic-defer-play-lock.py` — historical protocol investigation patch; retain as evidence, not as proof that play-lock was the final root cause.
- `patches/tinysvcmdns-qu-unicast.py` — historical QU/unicast implementation; useful evidence, but QU was not the decisive blocker.

Protocol conclusion and frozen hashes live in `docs/CANONICAL_STATE.md`.

### Historical Classic workflows

These workflows are preserved for reproducibility/history; their presence does not make them the active path:

```text
.github/workflows/frank-shairport-551-classic.yml
.github/workflows/frank-shairport-551-classic-test3.yml
.github/workflows/frank-shairport-551-classic-test4.yml
.github/workflows/frank-shairport-551-classic-test5.yml
```

`frank-shairport-551-classic-test5.yml` corresponds to the accepted transport breakthrough stage. Earlier variants remain evidence only.

## EffectSound / clock laboratory evidence

### Clock probe

- `diagnostics/clock-probe/` — sample-consumption/clock measurement tooling and related evidence.
- `.github/workflows/frank-clock-probe.yml` — reproducible ARM build/audit for the clock probe.

### Sony default sample rate

- `diagnostics/default-fs/` — probe/build evidence for the Sony `SE_DEFAULT_FS` selection used to validate native 44.1 kHz.
- `.github/workflows/frank-default-fs.yml` — reproducible build/audit for that probe.

### Historical feeder

- `runtime/frank_airplay_feeder_v4b.c` — EffectSound-era AirPlay feeder source. Preserve for lab/history only; product architecture is superseded.
- `.github/workflows/frank-feeder-v4b.yml` — historical feeder build.
- `.github/workflows/frank-feeder-v4c.yml` — historical follow-up feeder build.

The feeder workflows are **not** current product architecture.

## PARTY / native AudioIn architecture

### Primary reverse/probe directory

- `diagnostics/xif-party-probe/REVERSE_NOTES.md` — detailed static anchors across `bdpprog`, `liblp.so`, `bdpdrv.ko` and `libX2.so`, including the exact generated `GetIF<>` construction/cleanup pattern.
- `diagnostics/xif-party-probe/frank_xif_party_probe.c` — lifecycle-capable Gate B bench source; not Gate A runtime artifact.
- `diagnostics/xif-party-probe/README.md` — current Gate B lifecycle invariants and execution boundary.

### Dedicated read-only Gate A — CURRENT NEXT PHYSICAL GATE

- `diagnostics/xif-party-probe/frank_xif_gateA_status.c` — physically read-only FunctionStatus probe source.
- `diagnostics/xif-party-probe/GATE_A_STATUS_README.md` — self-contained operator runbook packaged with Gate A.
- `.github/workflows/frank-xif-gateA-status.yml` — current build/audit workflow; rejects active PARTY/Playback/sample references.

Final accepted Gate A operator build:

```text
CI run:      34677160780
artifact id: 10292054197
ZIP SHA256:  1f1db7418799c31a5020320876048c8a15397cd187d137f31e8bed95a62d2f9e
ELF SHA256:  071911a7385a3e894357bcf21df5d48e9dcd278a87c9adedbbf933825eff2c7c
runtime:     NOT YET EXECUTED
```

Independent post-download audit passed. The operator README includes dynamic `/mnt/*` USB discovery and the two read-only observations required for TV and AUDIO.

Current Drive handoff, overwritten in place to preserve its stable ID:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank_xif_gateA_status_2026-09-12.zip
Drive file ID: 13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
```

Earlier Gate A packages are superseded as operator handoffs. The status-only ELF itself remained byte-identical across the corrected package rebuilds.

### Gate B lifecycle build — BUILT/AUDITED, RUNTIME BLOCKED

- `.github/workflows/frank-xif-party-probe.yml` — ARMv6/glibc-compatible lifecycle build/audit; trigger scope is limited to executable inputs rather than reverse-note edits.
- `diagnostics/xif-party-probe/frank_xif_party_probe.c` — self-contained AUDIO guard -> 44.1 -> start -> verify -> stop -> verify cycle.

Final CI after workflow-trigger cleanup:

```text
CI run:      34677050588
artifact id: 10292877505
ZIP SHA256:  ec40b526c92d28c93e84e35a8813a4d88976be8b72801f8948fe93003c690641
ELF SHA256:  1571c22dc2709aa1884e84fe99a31bef85a584829c49120c38f74a94406b109d
runtime:     NOT AUTHORIZED / NOT EXECUTED
```

The final ELF is byte-for-byte identical to the previously independently audited Gate B executable. Audit confirms ARMv6/EABI5/soft-float, `GLIBC_2.4` only, self-contained normal stop/source-after-stop markers and absence of both direct/shared PARTY PCM submission APIs.

The Gate B artifact stays in GitHub Actions until Gate A runtime passes; it is deliberately not placed in the operator transfer folder yet.

## Workflow status summary

```text
CURRENT NEXT PHYSICAL GATE
  frank-xif-gateA-status.yml

BUILT / BLOCKED UNTIL GATE A PASS
  frank-xif-party-probe.yml

VALIDATED SUPPORTING EVIDENCE
  frank-shairport-551-classic-test5.yml
  frank-clock-probe.yml
  frank-default-fs.yml

HISTORICAL / SUPERSEDED PRODUCT ROUTE
  frank-shairport-551-classic.yml
  frank-shairport-551-classic-test3.yml
  frank-shairport-551-classic-test4.yml
  frank-feeder-v4b.yml
  frank-feeder-v4c.yml
```

Do not infer project state merely by browsing workflow filenames; consult `docs/CANONICAL_STATE.md` first.

## External exact binaries / firmware

Exact Sony binaries, firmware images, rootfs dumps and other large/proprietary artifacts remain outside Git and are delivered through Google Drive when needed. Their relevant SHA-256/Build ID must be recorded in the reverse note or canonical state that consumes them.

The repository should not depend on the Drive folder layout as its source of truth; `docs/ARCHIVE_INDEX.md` provides stable IDs for historical raw material when needed.

## Historical Cherry/DeepSeek evidence

Chats, archived MD files and `cherrystudio.sqlite` were used to recover commands, failed hypotheses, prior binaries and context. They are not required reading for normal continuation after promotion into the canonical files.

If a future audit of 0258/0259/0260 needs a specific legacy fact, retrieve the historical source, revalidate it and then add the resulting evidence here or in a dedicated future firmware-audit section.
