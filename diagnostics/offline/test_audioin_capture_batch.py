"""Host-only B03 batch provenance/interval guard, not a collector or gate."""
from dataclasses import dataclass, replace
import hashlib
import unittest

from test_audioin_capture_ingest import ingest, fixture, encode, COMM, OLD, NEW
from test_audioin_retirement_evidence import Snapshot, retirement_candidate

PHASES = ('party_active', 'retired', 'retired', 'party_restart', 'party_restart')
MAX_RAW = 8 * 1024 * 1024


@dataclass(frozen=True)
class Review:
    raw_sha256: str
    normalized_sha256: str
    target: str
    clock: str
    phase: str
    visibility_verified: bool
    correspondence_verified: bool


def digest(data):
    return hashlib.sha256(data).hexdigest()


def batch_candidate(records, *, comm):
    """Bind independently reviewed inputs to exact bytes and ordered intervals.

    Each record is (raw transcript bytes, normalized JSON bytes, independent
    Review). The caller must establish Review truth, clock and target identity;
    hashes alone do not establish raw correspondence, visibility or media phase.
    True is still only sampled task-lifetime corroboration, never full teardown.
    """
    if len(records) != len(PHASES) or not comm:
        return False
    snapshots, raw_seen, normalized_seen = [], set(), set()
    old = previous = identity = None
    try:
        for (raw, normalized, review), phase in zip(records, PHASES):
            if type(raw) is not bytes or not 0 < len(raw) <= MAX_RAW:
                return False
            if type(review) is not Review or type(normalized) is not bytes:
                return False
            if (not review.target or not review.clock or review.phase != phase or
                    review.visibility_verified is not True or
                    review.correspondence_verified is not True):
                return False
            rh, nh = digest(raw), digest(normalized)
            if (rh != review.raw_sha256 or nh != review.normalized_sha256 or
                    rh in raw_seen or nh in normalized_seen):
                return False
            raw_seen.add(rh)
            normalized_seen.add(nh)
            observation = ingest(normalized, comm=comm, old=old)
            current = (review.target, review.clock, observation.boot)
            if identity is None:
                identity = current
                if len(observation.candidates) != 1:
                    return False
                old = observation.candidates[0]
            elif current != identity or previous.end_ns >= observation.begin_ns:
                return False
            previous = observation
            snapshots.append(Snapshot(observation.boot, observation.end_ns, True,
                                      phase, observation.candidates, observation.old_pid))
    except (ValueError, TypeError):
        return False
    return retirement_candidate(snapshots, comm=comm)


def samples():
    result = []
    for i, (tasks, phase) in enumerate(zip(((OLD,), (), (), (NEW,), (NEW,)), PHASES), 1):
        raw = f'SYNTHETIC RAW {i}'.encode()
        normalized = encode(fixture(tasks, OLD if i > 1 else None, i))
        result.append((raw, normalized, Review(digest(raw), digest(normalized),
                                              'fixture-target', 'fixture-clock', phase, True, True)))
    return result


class BatchTests(unittest.TestCase):
    def test_positive_synthetic_batch(self):
        self.assertTrue(batch_candidate(samples(), comm=COMM))

    def test_hash_mismatch_and_replayed_raw(self):
        for replay in (False, True):
            s = samples(); raw, normalized, r = s[2]
            raw = s[1][0] if replay else raw + b' altered'
            if replay: r = replace(r, raw_sha256=digest(raw))
            s[2] = (raw, normalized, r)
            self.assertFalse(batch_candidate(s, comm=COMM))
        s = samples(); raw, normalized, r = s[2]
        s[2] = raw, normalized + b' ', r
        self.assertFalse(batch_candidate(s, comm=COMM))

    def test_overlap_and_touching_intervals(self):
        for begin in (20, 21):
            s = samples(); raw, _, r = s[2]
            f = fixture((), OLD, 3); f['begin_ns'] = begin
            normalized = encode(f)
            ingest(normalized, comm=COMM, old=OLD)  # valid individually
            s[2] = raw, normalized, replace(r, normalized_sha256=digest(normalized))
            self.assertFalse(batch_candidate(s, comm=COMM))

    def test_review_not_inferred_from_hash(self):
        for patch in ({'visibility_verified': False}, {'correspondence_verified': False},
                      {'target': 'other'}, {'clock': 'other'}, {'phase': 'rca'}):
            s = samples(); raw, normalized, r = s[2]
            s[2] = raw, normalized, replace(r, **patch)
            self.assertFalse(batch_candidate(s, comm=COMM))

    def test_incomplete_or_reordered_batch(self):
        s = samples()
        self.assertFalse(batch_candidate(s[:-1], comm=COMM))
        s[1], s[2] = s[2], s[1]
        self.assertFalse(batch_candidate(s, comm=COMM))


if __name__ == '__main__':
    unittest.main(verbosity=2)
