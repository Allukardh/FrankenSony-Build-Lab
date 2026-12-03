# Consolidated retrospective disposition and Classic session defaults

2026-12-03. Operator delegated coherent parameter selection based on modern receivers and upstream defaults and reaffirmed native Sony standby. No release of engineering HOLD. Frozen cursor 099f25e63230266be91c89046a733cf64bb3037e remains authoritative when operator releases.

## Reference comparison and decision D-027
Read exact 5.6.3 upstream commit 7ce90d89529dd760488f20592a7cbff626672f6c scripts/shairport-sync.conf and shairport.c: documented default interruption no, session timeout 60 s, activity timeout 10.0 s, statistics no. Code sets activity timeout 10.0 and timeout 60; parser and launch options can alter effective policy (previous session audit). Commercial docs checked: Denon AVR-A10H https://manuals.denon.com/avra10h/NA/EN/GFNFSYjfglxuxr.php (auto source on playback, other source stops AirPlay); Yamaha RX-A1080 https://manual.yamaha.com/av/18/rxa1080/en/pages/c4_sf11_ss1.html and R-N2000A https://manual.yamaha.com/av/21/rn2000a/en-US/8393288075.html (auto input and volume interlock); Apple https://support.apple.com/en-gb/guide/homepod/-apdfb81a72e4/homepod and https://support.apple.com/en-euro/guide/iphone/iphcbaf7e8f3/ios (network/handoff/access choices). These sources support familiar user control, not exact cross-vendor competing-sender timeouts. Do not claim uniform AirPlay 2 behavior applies to Classic.

Choose upstream defaults as initial Classic qualification values; enable statistics only for qualification (departure from default). No runtime configuration modified. Existing principal remains until definitive termination; no interruption merely by connecting. Distinguish clean teardown from loss timeout, pause/flush from session end, and session ownership from global active state. No forced new HOME delay from 10/60 timers; consider a short bounded handover grace only if measured need exists. Manual source/HOME overrides immediately revoke ownership and stale events cannot reclaim or navigate HOME. Native standby retained, no parallel timer/fake key/wake. Final tuning based on test evidence, not arbitrary timing.

## Consolidated review disposition
| Area | Accepted evidence | Remaining work |
|---|---|---|
| 0257/0260 identity | Exact ZIPs and decoded payload comparisons; documented-only deltas | Exact intermediate 0258 r3/0259 packages, permanent accepted ZIP backup, live device identity not independently read |
| Root/reset-proof | historical physical results, inherited verified bytes | No new Factory Init on 0260; no whole-device certification |
| OMNI | physical toggle plus bounded 384-case decision audit | complete CLI/parser/handler behavior not exhaustively tested |
| A | native TV/AUDIO mapping | not hardware ack by itself |
| B1 | observed zero-PCM UI entry/removal/restart and registered source | full internal state and driver release not proved |
| B2 | prior failures upheld; native transaction and HOME request path corroborated | legitimate origin, completion, rollback and physical source/controls |
| Receiver | exact TEST5 historical session evidence, 5.6.3 approved target | actual build/dependency/ABI/security qualification and deterministic Shairport output; old patch necessity |
| PCM | PARTY frame/rate/queue contract | byte/channel order, consumed vs offered frames, real clock/delay, continuity |
| Sony processing | native common ingress, policy and volume/mute hooks | no complete DSP equivalence or physical SOUND EFFECT/master/quality acceptance |
| Session/standby/UI | policies and native capability corroborated | ownership, recovery, metadata/UTF8, actual standby interval and integrated physical acceptance |

Topical review of the requested main engineering chain is complete within scope, not exhaustive verification of all historical messages, artifacts, tool outputs, code paths, or every hardware function. Missing exact TEST6.1/raw audio captures and intermediate packages remain disclosed; cannot infer a single legacy degradation cause. No current finding warrants reflash/rebuild of 0260. Corrected canonical filename mismatch: local rehash today 0257 3805136645b7295211975fcdc8de5283cd183e247773ccc606959fa9e385b46b; unsuffixed 0260 failed 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342; _2 accepted a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb; TEST5 bb1786899d0e0285e91b02f2636c41815f5b00e95ec266a35f76fd8e320ec033. Prior docs called accepted ZIP unsuffixed despite matching accepted hash; live docs corrected. Older worklogs remain historical. Compared frozen tree (120 blobs) with pre-this-commit tree (129 blobs): 19 changed paths, zero non-Markdown. This is net tree comparison, not review of every transient commit.

## Return to engineering
No release authorized by this record. Next audit-only dependency: resolve obtainable provenance (intermediate exact packages, permanent backup, remaining archive scope) and explicitly disposition missing evidence; do not repeat obsolete laboratory paths or demand physical retests for already scoped results. After operator releases hold, resume exact B2-A native host-origin/completion dependency, with separate receiver migration qualification and current-session controls. Gate C remains blocked pending B2 and ownership/cleanup readiness. No firmware, runtime, CI, PCM or physical change.
