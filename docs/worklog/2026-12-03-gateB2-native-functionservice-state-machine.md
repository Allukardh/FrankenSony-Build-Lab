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

## Verified local identities and static evidence anchors

| Component | SHA256 | Drive file ID |
|---|---|---|
| libX2.so | a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b | 1MwNSa9EXV0D8wo3d6bBNs82QS4t3vSGi |
| FunctionService.rel | 1d3f49a537c5da99d7f5c140f65b0ca7dba4b0963b3584bcab7d3b8d00205c4a | 1p69XxojPkEVu_w3wNoqzISi7LZl1H46k |
| PseudoInputPlayer.rel | 902f518d1518e368e12875965acdc015a09db071aabd0f869a18256bc5884550 | 1hdbbTaZ52h9vsdLdFBMZDg2Jqdc1c6V4 |
| xMB_Plugin_Input.rel (rootfs_v2) | ca498690f5b22ade793520fbdbb50291820ae88566dcb976978b611b198bc8ea | 1qN0lpkJvqoI069tFpV7vlYaQhXX2teyT |

ELF link-time symbols: FunctionServiceStubIF::AttachObservers and OnChange_event_cbk_function_command_with_factor_changed; FunctionServiceSM::DetectFunctionCommandWithFactor, UpdateMainState, DetectFuncChgMsg; FunctionServiceRel::ReqStartDefaultApp, ReqSwitchInputFunc and SystemManagerFuncChgMessageHandler; XmbPluginInput::InputPlay; xAppStateManager_RequestStartUpApp; CAppTransitionController::ExecuteFunctionChangeRequest; SystemManager::PostFunctionChangeRequest; CPseudoInputPlayerApp::OnInitGui and CPseudoInputPlayerStubMgr::SetStartPlayback. The archive contains the normal Sony application transitions; these are static inspection anchors, not instructions for device execution. Wire event argument 39 and message discriminator 0x00470002 are distinct; host SystemManager function-change class 0x2328/type 300 is distinct from IFCON event notifications. Historical ZIP SHA256 57fd26686105c3aab9f14a81055a8ae3ad785b1324c43803237c20b4a015ea2a; historical rootfs_v2 executable SHA256 b55fccc65f3824b6d2a2302dafe6a25745f32d41f28752e12c2225a2785a5e38 (provider metadata only); neither is the accepted 0260.
