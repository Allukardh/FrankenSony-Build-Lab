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

- `diagnostics/xif-party-probe/REVERSE_NOTES.md` — detailed static anchors across `bdpprog`, `liblp.so`, `bdpdrv.ko` and `libX2.so`.
- `diagnostics/xif-party-probe/frank_xif_party_probe.c` — lifecycle-capable XIF probe bench source; not Gate A runtime artifact.
- `diagnostics/xif-party-probe/README.md` — scope/invariants for the lifecycle probe.

### Dedicated read-only Gate A

- `diagnostics/xif-party-probe/frank_xif_gateA_status.c` — physically read-only FunctionStatus probe source.
- `.github/workflows/frank-xif-gateA-status.yml` — **CURRENT** build/audit workflow for Gate A; rejects active PARTY/Playback/sample references.

At the current pause point:

```text
Gate A CI run: 34673691815
artifact id: 10292135270
artifact ZIP digest: sha256:72a8ca79876fa63dcf5a317f9306f04ad6200dd2995b127ca6def9aa6021ab44
runtime: NOT YET EXECUTED
```

### Lifecycle build audit

- `.github/workflows/frank-xif-party-probe.yml` — ARMv6/glibc-compatible build and lifecycle-probe audit.

This is **bench infrastructure / future Gate B**, not current runtime authorization.

## Workflow status summary

```text
CURRENT NEXT GATE
  frank-xif-gateA-status.yml

FUTURE / BENCH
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

The repository should never depend on the Drive folder layout as a documentation structure.

## Historical Cherry/DeepSeek evidence

Chats, archived MD files and `cherrystudio.sqlite` were used to recover commands, failed hypotheses, prior binaries and context. They are not required reading for normal continuation after promotion into the canonical files.

If a future audit of 0258/0259/0260 needs a specific legacy fact, retrieve the historical source, revalidate it and then add the resulting evidence here or in a dedicated future firmware-audit section.
