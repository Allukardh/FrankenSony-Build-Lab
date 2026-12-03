"""Host-only acceptance oracle; never communicates with the Sony or AirPlay.
Inputs are observations, not commands or a production transition implementation.
"""
from dataclasses import dataclass
from itertools import product
import unittest


@dataclass(frozen=True)
class Observation:
    current: bool
    admitted: bool
    ui_audio: bool
    vfd_audio: bool
    registry_audio: bool
    controls_normal: bool
    ready: bool
    cleanup_verified: bool


def source_confirmed(o):
    return all((o.current, o.admitted, o.ui_audio, o.vfd_audio,
                o.registry_audio, o.controls_normal))


def pcm_permitted(o, b2_closed):
    return b2_closed and source_confirmed(o) and o.ready and o.cleanup_verified


def home_permitted(current, owns_audio, source_still_audio, definitive_end,
                   manual_override, cleanup_verified):
    return (current and owns_audio and source_still_audio and definitive_end
            and not manual_override and cleanup_verified)


class AcceptanceTests(unittest.TestCase):
    def test_all_source_observations(self):
        accepted = 0
        permitted = 0
        for bits in product((False, True), repeat=8):
            o = Observation(*bits)
            accepted += source_confirmed(o)
            self.assertFalse(pcm_permitted(o, False))
            permitted += pcm_permitted(o, True)
        self.assertEqual(accepted, 4)
        self.assertEqual(permitted, 1)

    def test_historical_partial_switches(self):
        target_only = Observation(True, True, False, False, False, True, False, False)
        playback_only = Observation(True, True, True, False, False, True, False, False)
        registry_only = Observation(True, True, False, False, True, True, False, False)
        for obs in (target_only, playback_only, registry_only):
            with self.subTest(obs=obs):
                self.assertFalse(source_confirmed(obs))
                self.assertFalse(pcm_permitted(obs, True))

    def test_home_all_combinations(self):
        allowed = [bits for bits in product((False, True), repeat=6)
                   if home_permitted(*bits)]
        self.assertEqual(allowed, [(True, True, True, True, False, True)])

    def test_no_home_on_stale_end_manual_override_or_pause(self):
        for bits in ((False, True, True, True, False, True),
                     (True, True, True, True, True, True),
                     (True, True, True, False, False, True),
                     (True, True, True, True, False, False)):
            self.assertFalse(home_permitted(*bits))


if __name__ == '__main__':
    unittest.main(verbosity=2)
