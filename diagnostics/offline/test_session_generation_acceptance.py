"""Host-only trace oracle for prospective AirPlay ownership acceptance.
No native commands, IO, polling, or product state-machine implementation.
Generation and observation epochs are abstract test inputs, not Sony IDs.
"""
from dataclasses import dataclass, replace
from itertools import product
import unittest


@dataclass(frozen=True)
class Trace:
    generation: int
    epoch: int = 0
    admitted_epoch: int | None = None
    confirmed_epoch: int | None = None
    ready: bool = False
    prior_cleanup: bool = False
    definitive_end: bool = False
    cleanup_epoch: int | None = None
    home_confirmed_epoch: int | None = None
    revoked: bool = False
    home_issued: bool = False

    def observe(self, generation, epoch, event, *, agreement=False):
        """Ignore stale session events; source loss invalidates prior permission.

        Event source and truthfulness are deliberately outside this oracle.
        The caller must establish source ownership independently of app ID.
        """
        if generation != self.generation or epoch != self.epoch:
            return self
        if event == 'manual_source_change' or event == 'source_lost':
            return replace(self, epoch=self.epoch + 1, revoked=True,
                           admitted_epoch=None, confirmed_epoch=None, ready=False)
        if self.revoked or self.home_issued:
            return self
        if event == 'admitted' and not self.definitive_end:
            return replace(self, admitted_epoch=epoch)
        if event == 'source_observed':
            if not agreement and self.owns_confirmed_source():
                return self.observe(generation, epoch, 'source_lost')
            if self.definitive_end:
                if (agreement and self.owns_confirmed_source()
                        and self.cleanup_epoch == epoch):
                    return replace(self, home_confirmed_epoch=epoch)
                return self
            return replace(self, confirmed_epoch=epoch if agreement and
                           self.admitted_epoch == epoch else None)
        if event == 'ready' and not self.definitive_end:
            return replace(self, ready=True)
        if event == 'prior_cleanup_verified' and not self.definitive_end:
            return replace(self, prior_cleanup=True)
        if event == 'definitive_end':
            if self.definitive_end:
                return self
            return replace(self, definitive_end=True, ready=False,
                           revoked=not self.owns_confirmed_source(),
                           cleanup_epoch=None, home_confirmed_epoch=None)
        if event == 'cleanup_verified' and self.definitive_end:
            return replace(self, cleanup_epoch=epoch)
        if event == 'home_issued' and self.home_allowed():
            return replace(self, home_issued=True)
        if event == 'pause':
            return replace(self, ready=False)
        return self

    def owns_confirmed_source(self):
        return (not self.revoked and self.admitted_epoch == self.epoch
                and self.confirmed_epoch == self.epoch)

    def pcm_allowed(self, *, b2_closed):
        return (b2_closed and self.owns_confirmed_source() and self.ready
                and self.prior_cleanup and not self.definitive_end)

    def home_allowed(self):
        return (self.owns_confirmed_source() and self.definitive_end
                and self.cleanup_epoch == self.epoch
                and self.home_confirmed_epoch == self.epoch and not self.home_issued)


def step(t, event, **kw):
    return t.observe(t.generation, t.epoch, event, **kw)


def acquired(generation=1):
    t = Trace(generation)
    for event in ('admitted', 'prior_cleanup_verified', 'ready', 'source_observed'):
        t = step(t, event, agreement=True)
    return t


class TraceTests(unittest.TestCase):
    def test_healthy_session_and_one_home(self):
        t = acquired()
        self.assertFalse(t.pcm_allowed(b2_closed=False))
        self.assertTrue(t.pcm_allowed(b2_closed=True))
        self.assertFalse(t.home_allowed())
        t = step(t, 'definitive_end')
        self.assertFalse(t.pcm_allowed(b2_closed=True))
        self.assertFalse(t.home_allowed())
        t = step(t, 'cleanup_verified')
        self.assertFalse(t.home_allowed())
        t = step(t, 'source_observed', agreement=True)
        self.assertTrue(t.home_allowed())
        t = step(t, 'home_issued')
        self.assertFalse(t.home_allowed())
        self.assertFalse(step(t, 'definitive_end').home_allowed())

    def test_manual_change_same_app_has_no_dependency_on_app_id(self):
        t = step(acquired(), 'manual_source_change')
        for e in ('admitted', 'source_observed', 'ready', 'definitive_end', 'cleanup_verified'):
            t = step(t, e, agreement=True)
            self.assertFalse(t.pcm_allowed(b2_closed=True))
            self.assertFalse(t.home_allowed())
        self.assertTrue(t.revoked)

    def test_stale_generation_and_epoch(self):
        t = acquired(2)
        for e in ('definitive_end', 'manual_source_change', 'source_observed', 'cleanup_verified'):
            self.assertEqual(t.observe(1, 0, e, agreement=True), t)
        t = step(t, 'manual_source_change')
        self.assertEqual(t.observe(2, 0, 'source_observed', agreement=True), t)
        self.assertFalse(t.pcm_allowed(b2_closed=True))

    def test_pause_and_cleanup_before_end(self):
        t = step(acquired(), 'cleanup_verified')
        t = step(t, 'pause')
        self.assertFalse(t.pcm_allowed(b2_closed=True))
        self.assertFalse(t.home_allowed())
        t = step(t, 'definitive_end')
        self.assertFalse(t.home_allowed())

    def test_source_disagreement_and_out_of_order_confirmation(self):
        t = step(Trace(1), 'source_observed', agreement=True)
        t = step(t, 'admitted')
        self.assertFalse(t.owns_confirmed_source())
        t = step(acquired(), 'source_observed', agreement=False)
        self.assertFalse(t.pcm_allowed(b2_closed=True))
        self.assertFalse(step(step(t, 'definitive_end'), 'cleanup_verified').home_allowed())

    def test_manual_override_after_end_and_before_home(self):
        t = step(step(acquired(), 'definitive_end'), 'cleanup_verified')
        t = step(t, 'source_observed', agreement=True)
        self.assertTrue(t.home_allowed())
        self.assertFalse(step(t, 'manual_source_change').home_allowed())

    def test_late_first_confirmation_cannot_authorize_home(self):
        t = step(step(Trace(1), 'admitted'), 'definitive_end')
        for event in ('cleanup_verified', 'source_observed', 'admitted'):
            t = step(t, event, agreement=True)
            self.assertFalse(t.home_allowed())
            self.assertFalse(t.pcm_allowed(b2_closed=True))

    def test_disagreement_permanently_revokes_confirmed_owner(self):
        t = step(acquired(), 'source_observed', agreement=False)
        for event in ('source_observed', 'ready', 'admitted', 'definitive_end', 'cleanup_verified'):
            t = step(t, event, agreement=True)
            self.assertFalse(t.pcm_allowed(b2_closed=True))
            self.assertFalse(t.home_allowed())

    def test_home_requires_post_cleanup_agreement(self):
        t = step(acquired(), 'definitive_end')
        t = step(t, 'source_observed', agreement=True)
        t = step(t, 'cleanup_verified')
        self.assertFalse(t.home_allowed())
        t = step(t, 'source_observed', agreement=True)
        self.assertTrue(t.home_allowed())
        self.assertFalse(step(t, 'source_observed', agreement=False).home_allowed())

    def test_exhaustive_short_sequences_after_revocation(self):
        events = ('admitted', 'source_observed', 'ready', 'prior_cleanup_verified',
                  'definitive_end', 'cleanup_verified', 'pause', 'home_issued')
        for seq in product(events, repeat=4):
            t = step(acquired(), 'manual_source_change')
            for e in seq:
                t = step(t, e, agreement=True)
                self.assertFalse(t.pcm_allowed(b2_closed=True))
                self.assertFalse(t.home_allowed())


if __name__ == '__main__':
    unittest.main(verbosity=2)
