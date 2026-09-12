# Frank evidence index

This index connects current canonical conclusions to repository artifacts and preserved external evidence. Read `docs/CANONICAL_STATE.md` first; filenames alone do not define current project state.

## AirPlay Classic transport — accepted

- `runtime/frank-airplay-test5.sh`
- `.github/workflows/frank-shairport-551-classic-test5.yml`

Frozen identities:

```text
TEST5 artifact SHA256 c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e
TEST5 config   SHA256 1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

Classic protocol/mDNS/TLS/PIN/Apple-Challenge investigation is closed without contradictory evidence.

## Native audio architecture

Primary repository evidence:

- `diagnostics/xif-party-probe/REVERSE_NOTES.md`
- `docs/airplay/HOST_CONTEXT_BRIDGE.md`
- `docs/worklog/2026-09-12-gateA-runtime.md`

Accepted static conclusions:

```text
PB_MEDIA_AUDIO_PARTY = 29
PARTY -> native AudioIn/MPC
PARTY skips physical-input switch
PARTY LPCM = S16 stereo, 4 bytes/frame
PARTY supports native 44.1 kHz
FunctionStatus TV=4 / AUDIO=9
```

EffectSound remains lab evidence only and is superseded as product architecture.

## Standalone XIF v4 — accepted diagnostic, simple process model closed

Physical output reached the predicted host-runtime boundary without crashing:

```text
FRANK_PTHREAD=/lib/libpthread.so.0
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
RC=90
```

Artifact:

```text
CI run      34702719216
artifact    10300334959
ZIP SHA256  23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256  6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Do not fabricate `sRM`/`sMsg` host semantics.

## Gate A v5 — ready, runtime held

Sources:

- `diagnostics/function-status-probe/frank_func_status_mem.c`
- `diagnostics/function-status-probe/README.md`
- `.github/workflows/frank-func-status-v5.yml`

Safety markers:

```text
PROCESS_WRITE_CAPABILITY=NONE
PTRACE_USAGE=NONE
HARDCODED_STATUS_ADDRESS=NONE
```

It resolves `_u1_Func_Status` from the running executable symbol table and reads one byte from `/proc/<pid>/mem` O_RDONLY. Physical execution waits for clean-root + key-debug acceptance.

## Legacy 0260 identity — rejected engineering baseline

Physical Frank legacy executable:

```text
MD5 9ef93a4d6008baab837c77423dadfb1b
```

Official M16.R.0257 `bdpprog`:

```text
size     25946932
MD5      d8be7d03760d3fdf8b85c08fb50ad163
SHA256   4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
Drive ID 1OI6pMk4rptjCSX9c0kJo6JUTOa0Ztfvh
```

Historical known 16-byte hook:

```text
MD5      f62c07a4f95ac52c88c10dd9108c473a
SHA256   8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
Drive ID 1-2ANRzxq79dFuPhTYV3wlLqP1UTH55gA
```

The legacy installed binary was the archived `rootfs_v2` variant: known code hook plus old overlong telnet-string corruption.

## Clean-baseline build/repack evidence

Reproducible repository tooling:

```text
patches/clean-baseline/patch_clean_root_telnet.py
patches/clean-baseline/repack_mtk_clean.py
patches/clean-baseline/build_clean_sony.py
patches/clean-baseline/audit_final_independent.py
patches/clean-baseline/README.md
```

Historical build and decision checkpoints:

- `docs/worklog/2026-09-12-clean-baseline-pivot.md`
- `docs/worklog/2026-09-12-clean-baseline-key-debug-acceptance.md`
- `docs/worklog/2026-09-12-clean-baseline-build-pass.md` — first offline build, now superseded at the telnet invocation detail
- `docs/worklog/2026-09-12-clean-baseline-0258-physical-r1-fail-r2-fix.md` — **current physical/build authority**

## First 0258 physical flash — updater PASS, root invocation r1 REJECTED

Normal Sony CD/UI update was physically accepted over legacy 0260. Serial proved the new package and hook actually ran:

```text
[IPCD]CMD: /bin/t -l /bin/sh &
telnetd invoked ok
t: applet not found
```

Rejected package:

```text
SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5    a5d6fd030413fc08fea17e48f31b611c
```

Cause: BusyBox multicall dispatch from basename/argv[0] `t`. This hash is permanently rejected.

## Corrected clean 0258 r2 — current artifact identity

Corrected root invocation:

```text
/telnetd -l/bin/sh&
/telnetd -> /usr/sbin/telnetd
```

Corrected `bdpprog`:

```text
MD5    731a8d3145c655ea6144fdafc9744884
SHA256 d58e31b7a39bada49016b6689780f02dee21cca4e1c70c623af54843c2ce4d4b
```

Rootfs:

```text
SHA256 15a0e07929c0af6a127c27a8e461fe83d0ee5606ebe5167ee93c9bead1fe2e76
size   77,983,744
```

MediaTek `4.bin`:

```text
SHA256 7c5f9a7e1c7eb8d1b43a226cf54efdb066ac1b46bbb1eb91ee8d3837317a8fec
size   81,165,360
inner XOR-u32 0x90504fed
```

Current package:

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
SHA256 43e0046ac24d5f8d2359ee574cf2cb6799e1a818393ae8ba3b9799b1063528e4
MD5    125a651aa973098946c745129c9faf0b
```

Independent audit checks outer Sony version/checksum/size, embedded `4.bin`, inner XOR, BIT/PITIT, exact rootfs, exact corrected `bdpprog`, official `bdpdrv.ko`, Heartily Demo preservation, `/telnetd` presence and stale `/bin/t` absence.

Version policy: UI/runtime stays Sony 0257-derived; updater metadata 0258 identifies this clean-baseline deployment. 0259 is reserved for a meaningful later feature deployment rather than a rebuild-only correction.

## Key-debug evidence — active acceptance gate

Historical DeepSeek work caused the serial avalanche during the Force-UPG / `fast_init_param` experimentation era. The avalanche survived the first clean 0258 rootfs replacement, so it is not explained by the legacy 0260 rootfs alone.

Exact official-0257 reverse:

```text
d_ifcon_set_key_dbg @ 0x007916D0
rm_set subcommand 0x100
0 = OFF
1 = ON

keycheck_on -> KeySircs Check          # never execute
keycheck_fn -> KeySircs Check Finish   # native OFF path
```

`bdpdrv.ko` remains official:

```text
SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

Important separation: historical `diag pin=0/1` states came from deliberate physical strap/JIG/GPIO experiments; they are not evidence for the key-debug runtime flag. The archived proven diag surface is CXD90019 P183/GPIO4 at JL319.

Known `fast_init_param` offsets retained for **read-only** comparison after root:

```text
+0x149 D_DIAG_MODE
+0x3E3 Force UPG one-shot
+0x3E5 D_USB_CLI_FLAG
+0x142/+0x143/+0x144 boot-state bytes
```

Do not write guessed values. Force UPG `+0x3E3` can be clear while key-debug remains active.

## Native Sony PARTY service CLI — future Gate B candidate

`playback_cli_attach_cmd_tbl()` attaches native handlers including:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

Preferred future control plane because handlers execute in the initialized Sony host. Gate B remains blocked until Gate A passes on the clean baseline.

## Native USB CLI evidence

```text
/dev/drvcli
/dev/ttyUSB0
pl2303
serial prefix 5555555 + eighth digit 0..9
recommended 55555550
handshake Snmk2bp, no CR/LF
success: USB-CLI Enabled / Command>
```

Historical raw evidence:

```text
FrankenSony_Fase0_USB_CLI_Evidence_2026-08-30.md
Drive ID 1zvlSGsp_a73IBQdPoirvF0-qvOqQAind
```

## Current workflow status

```text
PHYSICAL NEXT
  flash corrected M16.R.0258 r2 through Sony CD/UI
  prove direct root telnet
  collect persistent state read-only
  test native keycheck_fn OFF path
  cold-boot key-debug acceptance

READY BUT RUNTIME HELD
  FunctionStatus Gate A v5

AFTER GATE A
  native PARTY Gate B / AirPlay ingress

CLOSED DIAGNOSTIC
  standalone XIF v4 host boundary

VALIDATED SUPPORTING
  Shairport 5.5.1 Classic TEST5
  44.1 kHz clock/default-FS evidence
```

## Drive / archive policy

Large/proprietary binaries and raw historical material remain in Google Drive. GitHub `main` is canonical. Drive is artifact exchange + raw historical archive, not a competing live changelog.
