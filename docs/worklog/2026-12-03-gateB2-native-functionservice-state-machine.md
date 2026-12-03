# 2026-12-03 — Native FunctionService and XMB transition

Status: new offline static evidence; physical B2-A remains open, zero PCM. A/B1 remain closed. No firmware modification, build, CI or device action.

Recovered native modules from archived Cherry firmware tree (see archive workspace): libX2.so, FunctionService.rel, PseudoInputPlayer.rel, xMB_Plugin_Input.rel. SHA-256 verified locally against archive metadata; accepted corrected 0260 equivalence is not established. A historical 0260_mod.zip and historical rootfs_v2 executable have hashes different from the accepted artifacts; do not substitute.

## Findings
- The native XIF client consumes the command-with-factor notification through FunctionService, whose explicit state machine coordinates application ownership, target function display, status, playback and completion.
- The already-active input-player path updates function status with factor before requesting playback input change. Separate success, rejection and failure/HOME paths exist. This supports the distinction between playback-only, target-only and a full source transaction.
- Sony's own XMB input menu uses ordinary application startup through the AppStateManager. The transition controller parses input function status and delivers a SystemManager function-change message to FunctionService, which maps it back to the effective status request. The input player's GUI initialization separately enters the native playback route.
- Therefore a normal host-origin application transition is the preferred candidate for further static validation, not a fabricated key, raw register write or injected notification.

## Remaining proof
Confirm application descriptor, request queue and ownership context, framework parameters, engagement/activation ordering, completion and rollback. Recover exact accepted 0260 component identities. Only then design a minimal zero-PCM physical discriminator. UI AUDIO, VFD AUDIO, registry AUDIO and normal HOME/FUNCTION behavior remain mandatory. No new physical action authorized. B2-B native HOME remains pending physical validation; C blocked.

Evidence provenance: local ARM ELF inspection with readelf, llvm-objdump and file-backed VA mapping. Static archive evidence is not independent physical acknowledgment. The complete technical evidence is retained in the current session; this compact checkpoint records findings and limits.
