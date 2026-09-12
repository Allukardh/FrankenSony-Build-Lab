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

- `diagnostics/default-fs/` — probe/build evidence for Sony `SE_DEFAULT_FS`, used to validate native 44.1 kHz.
- `.github/workflows/frank-default-fs.yml` — reproducible build/audit for that probe.

### Historical feeder

- `runtime/frank_airplay_feeder_v4b.c` — EffectSound-era AirPlay feeder source. Preserve for lab/history only; product architecture is superseded.
- `.github/workflows/frank-feeder-v4b.yml` — historical feeder build.
- `.github/workflows/frank-feeder-v4c.yml` — historical follow-up feeder build.

The feeder workflows are **not** current product architecture.

## PARTY / native AudioIn architecture

### Primary reverse/probe directory

- `diagnostics/xif-party-probe/REVERSE_NOTES.md` — detailed static + physical anchors across `bdpprog`, `liblp.so`, `bdpdrv.ko` and `libX2.so`, including generated `GetIF<>` construction/cleanup and the discovered `bdpprog` host-runtime boundary.
- `diagnostics/xif-party-probe/frank_xif_party_probe.c` — lifecycle-capable Gate B bench source; not current physical artifact.
- `diagnostics/xif-party-probe/README.md` — Gate B design/history and execution boundary.

### Dedicated read-only Gate A — CURRENT NEXT PHYSICAL GATE

Files:

- `diagnostics/xif-party-probe/frank_xif_gateA_status.c` — physically read-only FunctionStatus/host-boundary diagnostic source.
- `diagnostics/xif-party-probe/GATE_A_STATUS_README.md` — self-contained operator runbook packaged with Gate A.
- `.github/workflows/frank-xif-gateA-status.yml` — ARMv6 build/audit workflow; rejects active PARTY/Playback/sample references.
- `docs/worklog/2026-09-12-gateA-runtime.md` — physical v1/v2/v3 observations and current v4 handoff state.

#### Physical v1/v2/v3 evidence

- v1: eager `RTLD_NOW` failed at `sqlite3_bind_int`, proving `libX2.so` expects a wider Sony host namespace.
- v2: `RTLD_LAZY | RTLD_GLOBAL` crossed `dlopen()` and then segfaulted in initialization.
- v3: physical mapping proved `XIF_INIT_PTR - LIBX2_BASE = 0x0032C92C`, exactly matching static `xXIF::initialize()`.

These observations disproved the assumption that an arbitrary independent process can initialize `libX2.so` as though it were `bdpprog`.

#### Gate A v4 — accepted host-runtime boundary diagnostic

Final accepted v4 build:

```text
CI run:      34702719216
artifact id: 10300334959
ZIP SHA256:  23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256:  6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
runtime:     NOT YET EXECUTED
```

Independent post-download audit passed:

```text
ELF32 ARM / EABI5 / ARMv6 / soft-float
interpreter /lib/ld-linux.so.3
DT_NEEDED = libc.so.6 + libdl.so.2 only
GLIBC_2.4 only
no undefined pthread_mutex_init
no link-time libpthread dependency
runtime /lib/libpthread.so.0 path present
/usr/local/lib/libX2.so path present
five required bdpprog-host ABI symbols exported
sRM/sMsg deliberate boundary markers present
Party/Playback/lifecycle/PCM strings absent
bundled executable SHA256 matches
```

The exact Frank pthread runtime was also checked from the M16.R.0257 rootfs:

```text
/lib/libpthread-2.12.2.so
/lib/libpthread.so.0 -> libpthread-2.12.2.so
pthread_mutex_init@@GLIBC_2.4
```

v4 reproduces only statically proven trivial host wrappers (`sPL_InitializeMutex`, `sPL_Malloc`, `sPL_Free`) and deliberately stops instead of fabricating complex Sony runtime semantics:

```text
sRM_GetGlobalUniqueMsgGrpName -> RC=90
sMsg::CreateMsgQueue          -> RC=91
```

Expected strongest TV-only physical discriminant:

```text
STAGE=DLOPEN_LIBPTHREAD
FRANK_PTHREAD=/lib/libpthread.so.0
PTHREAD_MUTEX_INIT_PTR=...
...
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex
...
GATE_A_HOST_RUNTIME_BOUNDARY
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
GATE_A_HOST_RUNTIME_BOUNDARY_END
RC=90
```

`RC=90` is a deliberate diagnostic success condition for the host-boundary hypothesis; it is **not** final Gate A PASS.

#### Current Drive handoff — byte-for-byte verified

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank_xif_gateA_status_2026-09-12.zip
Drive file ID: 13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
size:          268036 bytes
ZIP SHA256:    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
```

The existing Drive file was replaced in place on 2026-09-12, preserving the same ID. A raw authenticated readback was hashed and compared byte-for-byte against GitHub artifact `10300334959`; result: **identical**.

Earlier Gate A packages are superseded and must not be executed.

### Gate B lifecycle — BLOCKED / OLD PHYSICAL ARTIFACT SUPERSEDED

The intended future lifecycle remains:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz
 -> start
 -> verify AUDIO(9)
 -> PARTY STOP(0)
 -> verify AUDIO(9)
 -> exit
```

Historical final CI before the Gate A host-runtime discovery:

```text
CI run:      34677050588
artifact id: 10292877505
ZIP SHA256:  ec40b526c92d28c93e84e35a8813a4d88976be8b72801f8948fe93003c690641
ELF SHA256:  1571c22dc2709aa1884e84fe99a31bef85a584829c49120c38f74a94406b109d
```

That artifact remains useful as source/build history, but it inherited the pre-v4 standalone-XIF assumption and is **superseded for physical use**. Do not stage or run it. Gate B must be redesigned/rebuilt only after Gate A determines the correct Sony host-context strategy.

## Workflow status summary

```text
CURRENT NEXT PHYSICAL GATE
  frank-xif-gateA-status.yml
  TV only; v4 host-runtime boundary diagnostic

BLOCKED / MUST BE REDESIGNED AFTER GATE A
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

The repository should not depend on the Drive folder layout as its source of truth; Drive is an artifact exchange/archive surface only.

## Historical Cherry/DeepSeek evidence

Chats, archived MD files and `cherrystudio.sqlite` were used to recover commands, failed hypotheses, prior binaries and context. They are historical evidence, not current authority.

If a future audit of 0258/0259/0260 needs a specific legacy fact, retrieve the historical source, revalidate it and then promote the resulting evidence into the current GitHub documentation.
