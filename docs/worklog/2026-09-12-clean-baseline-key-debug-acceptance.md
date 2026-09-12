# Clean baseline — key-debug acceptance gate

Date: 2026-09-12

## Decision

The clean M16.R.0257-derived baseline is accepted only if it provides:

```text
official M16.R.0257-derived firmware
+ persistent direct-root telnet
+ direct root shell, no username/password
+ no unrelated legacy 0258/0259/0260 changes
+ key-debug disabled during normal boot/runtime
```

Persistent telnet implementation preference:

1. Prefer a minimal boot/rootfs launcher that keeps the official `bdpprog` byte-identical.
2. If a boot launcher cannot be proven reliable across the relevant Frank boot path, fall back to the historically proven minimal `bdpprog` telnet hook, rebuilt cleanly from official M16.R.0257 and without the old overlong-string corruption.

## Key-debug evidence and risk model

Historical evidence indicates that the key-debug runtime flag in the exact M16.R.0257 `bdpdrv.ko` is a `.bss` variable initialized to zero. Therefore key-debug is not treated as an intrinsic property of the official module.

The current legacy M16.R.0260 nevertheless boots with key-debug active. Until the enabling mechanism is proven, the project must assume a possible persistent trigger outside the clean rootfs, including persistent MediaTek/Sony configuration/state such as `fast_init_param`, ACFG/UBI data, or another boot/runtime control path.

Do not assume that flashing a clean rootfs automatically clears that persistent state.

## Required audit before physical flash

1. Keep official M16.R.0257 `bdpdrv.ko` unchanged in the clean image.
2. Do not import legacy key-debug scripts, patches, config changes, `fast_init_param` edits, or diagnostic toggles.
3. Recover the historical evidence for how key-debug was enabled and determine whether the trigger lives in rootfs, writable persistent storage, runtime ioctl/control, or bootloader-adjacent state.
4. Compare the relevant saved pre-modification backups against the current/preserved legacy state where possible.
5. Do not write `boot_1`, `fast_init_param`, UBI, key blocks, or other persistent NAND areas merely to 'clear debug' without a proven byte-level reason and rollback evidence.

## Physical acceptance test after UI/CD update

Perform a cold power cycle with the usual debug serial observation available.

PASS requires all of the following:

```text
key-debug / avalanche output = absent in normal operation
Frank boot/function = normal
telnet root = persistent and direct
official baseline modules = expected hashes
no unrelated diagnostic behavior = observed
```

If key-debug remains active after the clean firmware flash, stop. That result is discriminating evidence that the enabling state survives outside the rebuilt rootfs/package scope. Do not patch `bdpdrv` to suppress prints and do not blindly reset NAND. Identify the persistent trigger first, then revert only the proven state.

## Gate ordering

Gate A v5 remains blocked until the clean-baseline acceptance test above passes. Once clean root + normal non-debug boot are both confirmed, resume FunctionStatus observation (TV=4 / AUDIO=9).