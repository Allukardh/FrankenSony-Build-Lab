# 2026-09-14 — Gate B1 PARTY lifecycle attempt 2: stop/UI cleanup

**Status:** PHYSICAL PARTIAL PASS / STATE-TEXT LOGGER EXPLAINED  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI firmware  
**Gate:** B1 — native PARTY lifecycle/source stability, zero PCM

## 1. Capture

```text
file    saida(20260915-013918)
size    5786 bytes
MD5     7706f2762282c9477d87d8f209a86e0a
SHA256  a15bcb52d0e3bfdb9b91e967294eefc8dc8ab4f414b74ddfe44b0d1526e9061a
```

This continuation began while the PARTY listener/UI from the previous accepted attempt was still active.

## 2. Physical observations

The operator executed:

```text
cd /
log_stop
setreg_rw r FUNCTION_OF_SYSCON
```

and physically obtained:

```text
<Booting> LOG not output
FUNCTION_OF_SYSCON: 0x09
```

Therefore `log_stop` was active and the Sony function remained AUDIO(9) while PARTY was active.

The operator then returned to `app/playback/party` and executed:

```text
get_party_state
party_stop
get_party_state
```

Both `get_party_state` commands returned to the CLI prompt without visible state text. `party_stop` also returned without crash/reboot.

During this period, touching the remote caused asynchronous UI/LIRC diagnostic output to appear:

```text
<_ifcon_lirc_det_timeout>: Time out
```

This independently confirms that diagnostic visibility was active; the missing PARTY-state text is not explained by `log_stop` being off.

After `party_stop`, the operator observed physically that the PARTY screen elements disappeared.

The final source read was:

```text
FUNCTION_OF_SYSCON: 0x09
```

Thus source stability is physically proved across PARTY stop/cleanup.

## 3. Why `get_party_state` is silent even with `log_stop`

Fresh reverse of the exact accepted 0260 `bdpprog` shows:

```text
_playback_cli_get_party_state @ 0x0058D2D0
```

It calls:

```text
pb_party_mode() @ 0x00581398
```

and selects one of the literal strings:

```text
0 -> "LISTENER\r\n"
1 -> "SINGER\r\n" or "SHY SINGER\r\n"
other -> "IDLE\r\n"
```

However the selected string is emitted via:

```text
c_dbg_stmt @ 0x00F79C58
```

not through `d_diag_printf`.

`log_stop` controls `d_diag_set_log_stop()` plus CLI polling-print behavior, but `c_dbg_stmt` has its own global disable-mask gate at `0x019E6F60`. Therefore a working `log_stop` does not guarantee that `c_dbg_stmt` text is visible.

This explains the physical capture exactly and removes the earlier assumption that missing `get_party_state` output implied diagnostics were not enabled.

No firmware change is justified merely to expose this debug string.

## 4. Static state-machine proof relevant to physical evidence

`pb_party_mode @ 0x00581398` returns the global PARTY mode stored at `0x01858D94`.

`pb_party_init @ 0x00580D0C` begins by requiring:

```text
current PARTY mode == 2
```

otherwise it aborts the init path.

For the media-29 playback rebuild path, Sony invokes:

```text
pb_party_init(0)
```

and successful init stores its argument into the PARTY mode global:

```text
0 = LISTENER
```

Therefore the previous physical fact that `party_listener_start` successfully entered the native media-29 playback UI proves that PARTY was IDLE before init and then entered LISTENER.

For cleanup, `pb_party_uninit @ 0x00580EE0` explicitly stores:

```text
2 = IDLE
```

into the same PARTY mode global.

The listener stop path additionally performs native UI cleanup:

```text
pb_stop_media_playback(...)
pb_normal_show_party_wgt(0)
pb_normal_hide_party_id3_info(1)
a_amb_pause_app(...)
```

The operator's physical observation that the PARTY widgets disappeared after `party_stop` is therefore exactly consistent with the Sony listener-stop/uninit path.

## 5. Current physical classification

```text
PARTY start from normal AUDIO         PHYSICAL PASS (prior accepted attempt)
native PARTY UI appears, zero PCM    PHYSICAL PASS
source while PARTY active            PHYSICAL PASS: AUDIO / 0x09
party_stop returns cleanly            PHYSICAL PASS
native PARTY UI disappears            PHYSICAL PASS
source after stop                     PHYSICAL PASS: AUDIO / 0x09
get_party_state text visibility       NOT AVAILABLE through current c_dbg filter
PCM/data send                         NONE
crash/reboot                          NONE
```

The missing state text is now classified as a diagnostics-visibility issue, not a lifecycle failure.

## 6. Final B1 closure discriminant

Do not alter the firmware or open additional noisy debug merely to print `LISTENER`/`IDLE`.

Instead use a second clean listener re-entry after the completed stop:

```text
current source AUDIO(9)
 -> party_listener_start
 -> native PARTY UI must reappear
 -> source remains AUDIO(9)
 -> party_stop
 -> native PARTY UI must disappear
 -> source remains AUDIO(9)
```

Why this proves the state transition:

```text
successful second init is impossible unless the previous stop/uninit returned PARTY mode to 2 = IDLE
successful media-29 listener init writes PARTY mode 0 = LISTENER
repeat stop/uninit follows the same native path back to 2 = IDLE
```

This produces a stronger product-relevant physical discriminant than modifying logger policy only to expose a debug string.

No PCM belongs in this final B1 closure run.
