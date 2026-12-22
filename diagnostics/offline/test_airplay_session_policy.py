"""Host-only policy oracle for the AirPlay session-end matrix (2026-12-22).

Encodes the accepted product rules; it never talks to the Sony or to AirPlay and
is not an implementation of the transition. Pure predicates over events.
"""
from itertools import product
import unittest


# Events that can reach the policy layer.
EVENTS = (
    "clean_teardown",        # RTSP TEARDOWN from the sender
    "pause",                 # transport paused, session alive
    "active_state_timeout",  # Shairport active_state_timeout (10 s) – NOT session end
    "track_gap",             # seek / track change
    "session_timeout",       # Shairport session_timeout (60 s) expired
    "reconnect_in_window",   # a new session before session_timeout
    "manual_source_change",  # user changes source / HOME
)


def home_allowed(event, owns_audio, manual_override):
    """Only a definitive end of a session that still owns AUDIO returns HOME."""
    if manual_override or not owns_audio:
        return False
    return event in ("clean_teardown", "session_timeout")


def source_change_allowed(event):
    """AirPlay never changes the source (manual FUNCTION selection is native)."""
    return False


def teardown_required(event):
    """Native PARTY cleanup is required on a definitive end, not on pause/gap."""
    return event in ("clean_teardown", "session_timeout")


def stays_on_audio(event):
    """Whether the device remains on AUDIO with no HOME."""
    return event in ("pause", "active_state_timeout", "track_gap",
                     "reconnect_in_window")


class SessionPolicyTests(unittest.TestCase):
    def test_no_event_ever_changes_source(self):
        for event in EVENTS:
            self.assertFalse(source_change_allowed(event))

    def test_home_only_on_definitive_end_with_ownership_and_no_override(self):
        allowed = []
        for event, owns, manual in product(EVENTS, (False, True), (False, True)):
            if home_allowed(event, owns, manual):
                allowed.append((event, owns, manual))
        self.assertEqual(
            sorted(allowed),
            sorted([
                ("clean_teardown", True, False),
                ("session_timeout", True, False),
            ]),
        )

    def test_pause_and_active_timeout_never_home(self):
        for event in ("pause", "active_state_timeout", "track_gap",
                      "reconnect_in_window"):
            for owns in (False, True):
                for manual in (False, True):
                    self.assertFalse(home_allowed(event, owns, manual))

    def test_manual_override_blocks_late_home(self):
        for event in EVENTS:
            self.assertFalse(home_allowed(event, True, True))

    def test_no_home_when_ownership_is_gone(self):
        for event in EVENTS:
            self.assertFalse(home_allowed(event, False, False))

    def test_teardown_required_only_on_definitive_end(self):
        req = sorted(e for e in EVENTS if teardown_required(e))
        self.assertEqual(req, ["clean_teardown", "session_timeout"])

    def test_quiet_events_keep_audio(self):
        keep = sorted(e for e in EVENTS if stays_on_audio(e))
        self.assertEqual(
            keep,
            ["active_state_timeout", "pause", "reconnect_in_window", "track_gap"],
        )

    def test_complete_2x2x7_matrix_has_exactly_two_home_cells(self):
        cells = [c for c in product(EVENTS, (False, True), (False, True))
                 if home_allowed(*c)]
        self.assertEqual(len(cells), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
