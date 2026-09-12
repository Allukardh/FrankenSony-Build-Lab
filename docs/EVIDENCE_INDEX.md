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

Accepted conclusions:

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

## Legacy 0260 identity — rejected as engineering baseline, retained as telnet evidence

Physical Frank legacy executable:

```text
MD5    9ef93a4d6008baab837c77423dadfb1b
SHA256 b55fccc65f3824b6d2a2302dafe6a25745f32d41f28752e12c2225a2785a5e38
```

Official M16.R.0257 `bdpprog`:

```text
size     25946932
MD5      d8be7d03760d3fdf8b85c08fb50ad163
SHA256   4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
Drive ID 1OI6pMk4rptjCSX9c0kJo6JUTOa0Ztfvh
```

Historical known 16-byte hook only:

```text
MD5      f62c07a4f95ac52c88c10dd9108c473a
SHA256   8d4cd585d426ddf7195c5cd9f6e9cdd70282dc627cb2c316e9b8215015e2dffb
Drive ID 1-2ANRzxq79dFuPhTYV3wlLqP1UTH55gA
```

Direct byte comparison proved the legacy working `rootfs_v2` differs from official by exactly 29 byte positions:

```text
12-byte known hook stub
4-byte known main branch
13 changed value positions from the overlong telnet command
```

The old overrun was localized to the adjacent diagnostic string, not executable code:

```text
official:
/usr/sbin/telnetd &\0telnetd invoked ok\0...

historical working 0259/0260:
/usr/sbin/telnetd -l /bin/sh &\0oked ok\0...
```

Thus the physically proven direct-root argv is exactly `/usr/sbin/telnetd -l /bin/sh`.

## Sony telnetd / BusyBox evidence

Exact official `/usr/sbin/telnetd` extracted from 0257:

```text
size   584,608
MD5    6c575c810179ec868590ffae3fe52d8a
SHA256 d84cd07f50c84a3538fff1aeb3f64aa355b8cfaf015de230e2756a9968c42e24
```

It belongs to the BusyBox 1.17.2 multicall hardlink family. Therefore basename/argv[0] matters.

This closes r1: `/bin/t -> /usr/sbin/telnetd` caused BusyBox to dispatch nonexistent applet `t`.

## Clean-baseline build/repack evidence

Reproducible tooling:

```text
patches/clean-baseline/patch_clean_root_telnet.py
patches/clean-baseline/repack_mtk_clean.py
patches/clean-baseline/build_clean_sony.py
patches/clean-baseline/audit_final_independent.py
patches/clean-baseline/README.md
```

Historical checkpoints:

- `docs/worklog/2026-09-12-clean-baseline-pivot.md`
- `docs/worklog/2026-09-12-clean-baseline-key-debug-acceptance.md`
- `docs/worklog/2026-09-12-clean-baseline-build-pass.md`
- `docs/worklog/2026-09-12-clean-baseline-0258-physical-r1-fail-r2-fix.md`
- `docs/worklog/2026-09-12-clean-baseline-0258-r3-deepseek-telnet-forensics.md` — **current build/forensic authority**

## 0258 r1 — physical REJECTED

Physical serial:

```text
[IPCD]CMD: /bin/t -l /bin/sh &
telnetd invoked ok
t: applet not found
```

Package:

```text
SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5    a5d6fd030413fc08fea17e48f31b611c
```

Permanent REJECTED.

## 0258 r2 — physical REJECTED

Design:

```text
/telnetd -l/bin/sh&
/telnetd -> /usr/sbin/telnetd
```

Physical update completed normally but TCP/23 still refused connections. No serial failure string was captured, so do not invent a more specific root cause. The compressed `-l/bin/sh` syntax was not historically proven and r2 is rejected.

Package:

```text
SHA256 43e0046ac24d5f8d2359ee574cf2cb6799e1a818393ae8ba3b9799b1063528e4
MD5    125a651aa973098946c745129c9faf0b
```

Permanent REJECTED.

## 0258 r3 — current canonical candidate

Design preserves the exact DeepSeek/0259/0260-proven telnetd argv without the historical overflow.

`bdpprog` command slot:

```text
/bin/franktel &
```

Rootfs wrapper:

```sh
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Properties:

- same physically proven 16-byte startup hook/timing;
- command mutation stays inside Sony's original 19-byte allocation;
- original following NUL is preserved;
- adjacent `telnetd invoked ok` remains byte-identical;
- Sony `/usr/sbin/telnetd` remains byte-identical official;
- no `/bin/t` or `/telnetd` alias;
- exact separate `-l` and `/bin/sh` argv are preserved.

r3 `bdpprog`:

```text
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b
```

r3 rootfs:

```text
size   77,791,232
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b
```

r3 MediaTek `4.bin`:

```text
size   80,972,848
SHA256 06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53
inner XOR-u32 0x0D9F8D55
```

Final r3 package:

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
size   107,023,773
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

Independent audit additionally verifies exact `/bin/franktel` bytes, exact official telnetd identity, exact hook boundaries and preservation of adjacent diagnostic text.

Classification: **OFFLINE BUILD/AUDIT PASS / PHYSICAL PENDING**.

Version policy: runtime/UI stays Sony 0257-derived; updater metadata stays 0258 for rebuild-only corrections. Reserve 0259 for a meaningful later feature deployment.

## Key-debug evidence — active acceptance gate after root

The serial avalanche survived clean-root replacement, so it is not explained by the legacy 0260 rootfs alone.

Exact official-0257 reverse:

```text
d_ifcon_set_key_dbg @ 0x007916D0
rm_set subcommand 0x100
0 = OFF
1 = ON

keycheck_on -> KeySircs Check          # never execute
keycheck_fn -> KeySircs Check Finish   # native OFF path
```

Official `bdpdrv.ko`:

```text
SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

Historical `diag pin=0/1` came from deliberate physical strap/GPIO experiments and is not evidence for runtime key-debug state. Proven diag surface: CXD90019 P183/GPIO4 at JL319.

Known `fast_init_param` offsets retained for read-only comparison after root:

```text
+0x149 D_DIAG_MODE
+0x3E3 Force UPG one-shot
+0x3E5 D_USB_CLI_FLAG
+0x142/+0x143/+0x144 boot-state bytes
```

Do not write guessed values. Force UPG `+0x3E3` can be clear while key-debug remains active.

## Native Sony PARTY service CLI — future Gate B candidate

Native handlers include:

```text
playback party party_listener_start
playback party party_stop
playback party get_party_state
playback party party_set_sample_rate
```

Preferred future control plane after Gate A.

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
  flash M16.R.0258 r3 through Sony CD/UI
  expect [IPCD]CMD: /bin/franktel &
  prove direct-root telnet
  verify bdpprog MD5 ef89fe9653bb4f509a9d320c3ac53a00
  collect persistent state read-only
  test native keycheck_fn OFF path
  cold-boot key-debug acceptance

READY BUT RUNTIME HELD
  FunctionStatus Gate A v5

AFTER GATE A
  native PARTY Gate B / AirPlay ingress

CLOSED DIAGNOSTIC
  standalone XIF v4 host boundary
```

## Drive / archive policy

Large/proprietary binaries and raw historical material remain in Google Drive. GitHub `main` is canonical. Drive is artifact exchange + raw historical archive, not a competing live changelog.
