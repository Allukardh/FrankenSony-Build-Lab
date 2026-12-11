# FrankenSony — post-0261 shared infrastructure

**2026-12-11 — operator-approved direction, deferred implementation.** D-031/032/033. Not an implemented API, a release specification for a new version, or authorization for physical work.

## Order and boundaries

1. Finish AirPlay Classic M16.R.0261 under existing B2-A/B2-B/C and full integration/physical requirements. Both A01/A02 qualification tracks and all16 routes retained under D-030. No new interpreter, protocol or kernel research dependency. Keep current components cohesive and reusable where this does not enlarge current scope or delay acceptance.
2. Operator's real everyday listening and explicit acceptance of the exact 0261 release candidate is required before promoting the post-0261 program. Preserve technical acceptance independently; ordinary use after controlled tests is additional evidence, not a substitute or permission to skip gates. Record actual firmware hash, observed defects, regressions and operator verdict. Correct defects and requalify as needed. Do not assign an arbitrary minimum number of days or assume silence means acceptance.
3. Consolidate the qualified native integration into a shared FrankenSony Core and API. Design and qualify infrastructure before starting the next protocol; no new version number assigned.
4. Selectively qualify useful language/runtime/toolchain additions, then evaluate AirPlay 2, Spotify Connect and other justified mods independently. AirPlay 2 remains the existing next protocol preference; Spotify is a subsequent candidate, exact ordering may be decided when ready. No commitment to simultaneous implementation or particular third-party client.
5. Deferred kernel research at a later/end-of-program stage, only if a useful offline path can reduce or eliminate physical soldering or intrusive intervention. No current need to reopen closed proc-mem or hardware access experiments.

## Core and API concept

One qualified native control and ownership layer; C/C++ preferred for existing native ABI and critical audio paths. Protocol adapters (Classic, future AirPlay 2, Spotify, DLNA) use shared capabilities rather than independently taking over source/playback. Separate control-plane and data-plane interfaces. A versioned narrow API may expose session acquire/release, source observation, PCM transport, metadata, master volume/mute, health/diagnostics and asynchronous completion. Exact transport, ABI and process boundary to be chosen after evidence; no callable Sony private entry, raw setter, borrowed identity, synthetic key or independent source manager. Capability/error semantics must distinguish admitted, completed, rejected, ambiguous and retired, preserve generation ownership, manual precedence, native effects and independent source/cleanup evidence. No unsafe public network control or root-by-default service; local least privilege, bounded resources, explicit permissions and auditability. Scripts must never become a mandatory middle layer in PCM delivery. One production route selected by actual evidence, alternative qualified routes preserved for later engineering, no automatic fallbacks.

## Selective runtime qualification

- Keep Python in laboratory and existing BusyBox shell for maintenance. Lua is a preferred lightweight embedded scripting candidate; MicroPython alternative/complement only if useful. Full Python optional and lower priority; avoid duplicate runtimes.
- Rust cross-toolchain qualification may be needed for a future Spotify client, not a requirement to install rustc on Frank. Zig may assist cross-compilation where justified. Candidate modern versions rechecked/pinned at actual implementation under D-029; no version or compatibility claim here.
- Compile offline for ARMv6/actual ABI/Linux2.6.35. Use public-source isolated CI/reference guest before target. Measure executable/installed footprint, memory/CPU, boot impact, compatibility, privilege and stability; qualify rollback. Test via existing authorized temporary user-space execution (USB or temporary storage only if execution is permitted and available); no soldering or reflash needed merely to try an interpreter in principle, but target compatibility unproved. Integrate into rootfs only after scoped physical acceptance. Do not expose root Telnet externally or deploy additional listeners by default.
- No schedule promise, no unconditional adoption. Real saved engineering time and system constraints decide. Kernel research remains deferred, no new physical probing. All existing safety/acceptance gates apply.

## Success criteria

Shared proven Sony interfaces actually reduce duplicate integration and preserve normal device behavior; no regression of accepted 0261, no competing ownership or protocol-specific raw native bypass. Runtime additions must demonstrate tangible utility and fit resource budgets; otherwise retain offline tooling only. This is architecture direction, not a new active implementation task before 0261 acceptance.
