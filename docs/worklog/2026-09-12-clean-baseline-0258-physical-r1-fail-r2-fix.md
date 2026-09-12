# 2026-09-12 — Clean baseline 0258 physical r1 failure and r2 correction

## Scope

This checkpoint records the first physical flash of the clean M16.R.0258 updater package, the exact telnet failure observed on Frank, the corrected same-version build, and the remaining key-debug acceptance gate.

GitHub remains canonical. Proprietary Sony binaries stay outside the repository.

## Physical flash: updater path PASS

The first clean updater package was accepted through the normal Sony CD/UI update path over the legacy-unaudited 0260 installation.

The device UI continued to report `M16.R.0257`. This is expected and intentionally retained: the running Sony 0257-derived `bdpprog` still declares `M16.R.0257`; `M16.R.0258` is updater/package metadata used to pass the update-version gate and identify this FrankenSony deployment.

Project version policy from this checkpoint forward:

- runtime/UI Sony identity remains 0257-derived unless a future feature genuinely requires changing it;
- updater metadata identifies meaningful FrankenSony deployment milestones;
- a failed/rejected rebuild does not consume another updater version;
- therefore the corrected clean baseline remains `M16.R.0258`;
- reserve `M16.R.0259` for a future meaningful feature deployment, e.g. AirPlay integration.

## First 0258 build — REJECTED

Rejected package:

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5    a5d6fd030413fc08fea17e48f31b611c
```

The physical serial log proved that the package really installed and that the historical 16-byte `bdpprog` launch hook executed:

```text
[IPCD]CMD: /bin/t -l /bin/sh &
telnetd invoked ok
t: applet not found
```

Root cause is now closed: `/usr/sbin/telnetd` is a BusyBox multicall executable. The r1 rootfs symlink `/bin/t -> /usr/sbin/telnetd` caused BusyBox to receive basename/argv[0] `t`, so multicall dispatch searched for an applet named `t` and exited. This was not a hook failure, IP problem, updater failure, or evidence that the clean rootfs failed to install.

The r1 hash above is permanently **REJECTED** and must not be flashed again.

## Corrected 0258 r2 — canonical candidate

The correction deliberately keeps updater metadata `M16.R.0258` and changes only the telnet multicall invocation.

Exact command invariant:

```text
Sony original: /usr/sbin/telnetd &    # 19 bytes
r2 command:    /telnetd -l/bin/sh&    # 19 bytes
```

Rootfs addition:

```text
/telnetd -> /usr/sbin/telnetd
```

This keeps basename `telnetd` for BusyBox applet dispatch, avoids PATH dependence, preserves the byte immediately following Sony's original 19-byte command, and requires no longer-string overwrite.

Revised `bdpprog`:

```text
MD5    731a8d3145c655ea6144fdafc9744884
SHA256 d58e31b7a39bada49016b6689780f02dee21cca4e1c70c623af54843c2ce4d4b
```

Revised rootfs:

```text
SHA256 15a0e07929c0af6a127c27a8e461fe83d0ee5606ebe5167ee93c9bead1fe2e76
size   77,983,744
```

Revised MediaTek `4.bin`:

```text
SHA256 7c5f9a7e1c7eb8d1b43a226cf54efdb066ac1b46bbb1eb91ee8d3837317a8fec
size   81,165,360
inner XOR-u32 0x90504fed
rootfs offset  0x002c9950
```

Corrected canonical package:

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
SHA256 43e0046ac24d5f8d2359ee574cf2cb6799e1a818393ae8ba3b9799b1063528e4
MD5    125a651aa973098946c745129c9faf0b
size   107,218,182
```

Independent audit PASS includes:

- exact ZIP members/order;
- main and MB BIN/ID version `M16.R.0258`;
- outer Sony XOR-u64 and ID size/checksum coherence;
- embedded `4.bin` identity;
- `XoRS`/`SRoX` and inner XOR-u32;
- BIT/PITIT rootfs ID 17 extraction;
- exact expected corrected `bdpprog`;
- official/unmodified `bdpdrv.ko`;
- preserved `Heartily Demo.mp3`;
- `/telnetd -> /usr/sbin/telnetd` present;
- stale `/bin/t` absent.

## Key-debug result after r1 physical flash

The serial key-debug avalanche persisted after the clean rootfs replacement. Therefore it must not be treated as a rootfs patch inherited from the legacy 0260. It is either persistent state outside the rewritten rootfs or a Sony runtime path that is re-enabling the official driver's runtime flag.

Important correction: `diag pin=0/1` is not evidence for key-debug persistence. Historical hardware experiments deliberately changed the physical diagnostic strap (the archived experiments identify CXD90019 P183/GPIO4 at JL319 as the proven `diag pin` surface). JIG/strap experiments and key-debug runtime state are separate questions.

Do not patch `bdpdrv.ko` and do not write guessed values into NAND merely to silence output.

## Next physical gate

Flash the corrected same-version 0258 r2 through the normal Sony CD/UI path.

Expected serial evidence:

```text
[IPCD]CMD: /telnetd -l/bin/sh&
telnetd invoked ok
```

There must be no `applet not found` error.

Then verify direct root telnet and binary identity:

```text
telnet <Frank IP>
#
/usr/bin/md5sum /usr/local/bin/bdpprog
```

Expected MD5:

```text
731a8d3145c655ea6144fdafc9744884
```

After root is proven, the key-debug investigation resumes conservatively:

1. capture/backup persistent state read-only before any write;
2. use Sony's native `keycheck_fn` / `d_ifcon_set_key_dbg(0)` path as the first runtime diagnostic;
3. observe whether the avalanche stops immediately;
4. cold-power-cycle Frank;
5. if the avalanche returns, stop and identify the persistent boot-time actor before changing persistent storage.

Gate A v5 remains blocked until direct root and the normal non-debug boot acceptance criteria both pass.
