#!/usr/bin/env python3
from pathlib import Path

p = Path("rtsp.c")
s = p.read_text()
old = '''#ifndef CONFIG_AIRPLAY_2
        // in Classic AirPlay, since we know (by getting here) that interruptions are allowed, grab
        // the principal conn
        if (get_play_lock(conn, config.allow_session_interruption) ==
            play_lock_acquired_without_breaking_in) {
          // now, if this new session did not break in, then it's okay to reset the next UDP ports
          // to the start of the range
          resetFreeUDPPort();
        }
#endif
'''
new = '''#ifndef CONFIG_AIRPLAY_2
        /* FrankenSony Classic TEST3:
         * Do not claim principal_conn at raw TCP accept time.
         * iOS may open IPv4/IPv6 candidate sockets in parallel before choosing one.
         * Classic handle_announce() already acquires principal_conn using
         * config.allow_session_interruption and resets UDP allocation when appropriate.
         */
        debug(3, "FRANK_DEFER_PLAY_LOCK: Connection %d accepted; play lock deferred to ANNOUNCE.",
              conn->connection_number);
#endif
'''
count = s.count(old)
if count != 1:
    raise SystemExit(f"expected exactly one early Classic get_play_lock block, found {count}")
p.write_text(s.replace(old, new))
print("PATCH_PASS classic-defer-play-lock-to-ANNOUNCE-v1")
