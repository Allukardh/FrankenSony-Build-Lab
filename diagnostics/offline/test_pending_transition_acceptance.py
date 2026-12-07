"""Host-only cross-generation B2 acceptance oracle, not product code.

Inputs stand for independently verified facts, not native Sony commands.
This barrier is necessary in addition to session ownership, not sufficient
for source acquisition, HOME, PCM, or automatic fallback.
"""
from dataclasses import dataclass, replace
from itertools import permutations, product
import unittest


@dataclass(frozen=True)
class Outstanding:
    generation: int
    request_id: int
    epoch: int = 0
    retired: bool = False
    terminal: bool = False
    source_epoch: int | None = None
    cleanup_epoch: int | None = None

    def retire(self):
        return replace(self, retired=True)

    def manual_change(self):
        return replace(self, retired=True, epoch=self.epoch + 1,
                       source_epoch=None, cleanup_epoch=None)

    def observe(self, generation, request_id, epoch, event):
        if (generation, request_id) != (self.generation, self.request_id):
            return self
        # A verified terminal fact concerns the original request, even if
        # manual revocation already changed the source epoch.
        if event == 'terminal_verified':
            return replace(self, terminal=True)
        if epoch != self.epoch or not self.retired or not self.terminal:
            return self
        if event == 'source_reconciled':
            return replace(self, source_epoch=epoch)
        if event == 'cleanup_verified':
            return replace(self, cleanup_epoch=epoch)
        # Callback, unregister, timeout and submission result are not proof.
        return self

    def next_generation_clear(self, candidate_generation):
        return (candidate_generation > self.generation and self.retired
                and self.terminal and self.source_epoch == self.epoch
                and self.cleanup_epoch == self.epoch)


def step(t, event):
    return t.observe(t.generation, t.request_id, t.epoch, event)


class OutstandingTests(unittest.TestCase):
    def test_initial_request_blocks_next_generation(self):
        self.assertFalse(Outstanding(1, 1).next_generation_clear(2))

    def test_callback_and_unregister_are_not_terminal(self):
        t = Outstanding(1, 1).manual_change()
        for event in ('unregister', 'callback_success', 'callback_failure',
                      'timeout', 'source_reconciled', 'cleanup_verified'):
            t = step(t, event)
            self.assertFalse(t.next_generation_clear(2))
        self.assertFalse(t.terminal)

    def test_terminal_after_manual_change_uses_original_request(self):
        t = Outstanding(1, 1).manual_change()
        t = t.observe(1, 1, 0, 'terminal_verified')
        self.assertTrue(t.terminal)
        self.assertFalse(t.next_generation_clear(2))
        t = step(step(t, 'source_reconciled'), 'cleanup_verified')
        self.assertTrue(t.next_generation_clear(2))

    def test_wrong_generation_or_request_cannot_clear_barrier(self):
        t = Outstanding(2, 7).retire()
        for key in ((1, 7), (2, 6), (3, 7), (2, 8)):
            for event in ('terminal_verified', 'source_reconciled', 'cleanup_verified'):
                self.assertEqual(t.observe(*key, 0, event), t)
        self.assertFalse(t.next_generation_clear(3))

    def test_preterminal_evidence_does_not_count(self):
        t = Outstanding(1, 1).retire()
        t = step(step(t, 'source_reconciled'), 'cleanup_verified')
        t = step(t, 'terminal_verified')
        self.assertFalse(t.next_generation_clear(2))
        t = step(t, 'cleanup_verified')
        self.assertFalse(t.next_generation_clear(2))
        self.assertTrue(step(t, 'source_reconciled').next_generation_clear(2))

    def test_later_manual_choice_invalidates_reconciliation(self):
        t = Outstanding(1, 1).retire()
        for event in ('terminal_verified', 'source_reconciled', 'cleanup_verified'):
            t = step(t, event)
        self.assertTrue(t.next_generation_clear(2))
        t = t.manual_change()
        for event in ('source_reconciled', 'cleanup_verified'):
            t = t.observe(1, 1, 0, event)
        self.assertFalse(t.next_generation_clear(2))
        self.assertTrue(step(step(t, 'source_reconciled'), 'cleanup_verified')
                        .next_generation_clear(2))

    def test_active_generation_cannot_be_displaced(self):
        t = Outstanding(1, 1)
        for event in ('terminal_verified', 'source_reconciled', 'cleanup_verified'):
            t = step(t, event)
        self.assertFalse(t.next_generation_clear(2))
        t = t.retire()
        self.assertFalse(t.next_generation_clear(2))
        t = step(step(t, 'source_reconciled'), 'cleanup_verified')
        self.assertTrue(t.next_generation_clear(2))
        self.assertFalse(t.next_generation_clear(1))
        self.assertFalse(t.next_generation_clear(0))

    def test_all_three_fact_orders(self):
        for order in permutations(('terminal_verified', 'source_reconciled',
                                   'cleanup_verified')):
            t = Outstanding(1, 1).retire()
            for event in order:
                t = step(t, event)
            self.assertEqual(t.next_generation_clear(2),
                             order[0] == 'terminal_verified', order)

    def test_exhaustive_short_sequences_without_terminal(self):
        events = ('unregister', 'callback_success', 'callback_failure',
                  'timeout', 'source_reconciled', 'cleanup_verified', 'manual')
        for order in product(events, repeat=5):
            t = Outstanding(1, 1).retire()
            for event in order:
                t = t.manual_change() if event == 'manual' else step(t, event)
                self.assertFalse(t.next_generation_clear(2), order)

    def test_duplicate_terminal_does_not_reset_or_forge_evidence(self):
        t = step(Outstanding(1, 1).retire(), 'terminal_verified')
        t = step(t, 'source_reconciled')
        self.assertEqual(step(t, 'terminal_verified'), t)
        self.assertFalse(t.next_generation_clear(2))
        t = step(t, 'cleanup_verified')
        self.assertEqual(step(t, 'terminal_verified'), t)
        self.assertTrue(t.next_generation_clear(2))


if __name__ == '__main__':
    unittest.main(verbosity=2)
