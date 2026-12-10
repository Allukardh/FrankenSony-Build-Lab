"""Offline B03 evidence oracle. No capture, device I/O or production barrier.
Inputs must come from separately qualified, complete passive observations.
"""
from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class Task:
    pid: int
    starttime: int
    comm: str

    @property
    def identity(self):
        return self.pid, self.starttime


def parse_stat(raw, expected_pid):
    # /proc/PID/stat: comm can contain spaces and closing parentheses.
    head, sep, tail = raw.rstrip('\n').rpartition(') ')
    pid, opening, comm = head.partition(' (')
    if not sep or not opening or not pid.isdecimal() or int(pid) != expected_pid:
        raise ValueError('invalid stat identity')
    fields = tail.split()
    if len(fields) < 20 or len(fields[0]) != 1:
        raise ValueError('truncated stat')
    start = int(fields[19])  # field 22, counting state as field 3
    if expected_pid <= 0 or start < 0 or not comm:
        raise ValueError('invalid task')
    return Task(expected_pid, start, comm)


@dataclass(frozen=True)
class Snapshot:
    boot: str
    tick: int  # monotonic observation order; not a wait duration
    complete: bool
    context: str  # independently established media/lifecycle phase
    tasks: tuple[Task, ...]  # all exact-name candidates, not just chosen PID
    old_pid: str = 'unchecked'  # absent, present, reused, error, unchecked


def retirement_candidate(samples, *, comm):
    """Five observations: active, retired x2, restarted x2.

    True is only task-lifetime corroboration. Complete must mean verified
    visibility and successful reads, not simply a finished enumeration.
    Context and old_pid status are independently verified inputs. This
    oracle cannot establish their truth or rule out between-sample overlap.
    """
    if len(samples) != 5 or not comm:
        return False
    a, b, c, d, e = samples
    if not a.boot or any(s.boot != a.boot or not s.complete for s in samples):
        return False
    if any(x.tick >= y.tick for x, y in zip(samples, samples[1:])):
        return False
    if tuple(s.context for s in samples) != (
            'party_active', 'retired', 'retired', 'party_restart', 'party_restart'):
        return False
    if any(t.comm != comm or t.pid <= 0 or t.starttime < 0
           for s in samples for t in s.tasks):
        return False
    if tuple(len(s.tasks) for s in samples) != (1, 0, 0, 1, 1):
        return False
    old, new = a.tasks[0], d.tasks[0]
    if b.old_pid != 'absent' or c.old_pid != 'absent':
        return False
    if new.identity == old.identity or new.starttime <= old.starttime:
        return False
    if e.tasks[0] != new:
        return False
    # Direct old-PID check after restart must agree with identity reuse.
    expected = 'reused' if new.pid == old.pid else 'absent'
    return d.old_pid == e.old_pid == expected


COMM = 'AUDINTask Threa'  # fixture only; actual target comm not yet observed


def valid_samples():
    old, new = Task(12, 100, COMM), Task(13, 120, COMM)
    return [Snapshot('boot-a', 1, True, 'party_active', (old,)),
            Snapshot('boot-a', 2, True, 'retired', (), 'absent'),
            Snapshot('boot-a', 3, True, 'retired', (), 'absent'),
            Snapshot('boot-a', 4, True, 'party_restart', (new,), 'absent'),
            Snapshot('boot-a', 5, True, 'party_restart', (new,), 'absent')]


class RetirementEvidenceTests(unittest.TestCase):
    def test_stat_spaces_and_parentheses(self):
        raw = '12 (a ) b) S ' + '0 ' * 18 + '123 0 0\n'
        self.assertEqual(parse_stat(raw, 12), Task(12, 123, 'a ) b'))

    def test_stat_invalid_and_truncated(self):
        for raw in ('12 (a) S', '13 (a) S ' + '0 ' * 20,
                    '12 (a) S ' + '0 ' * 18 + '-1'):
            with self.assertRaises(ValueError):
                parse_stat(raw, 12)

    def test_positive_trace(self):
        self.assertTrue(retirement_candidate(valid_samples(), comm=COMM))

    def test_incomplete_and_failed_reads(self):
        for i in range(5):
            s = valid_samples()
            s[i] = replace(s[i], complete=False)
            self.assertFalse(retirement_candidate(s, comm=COMM))
        for i in range(1, 5):
            for status in ('error', 'unchecked', 'present'):
                s = valid_samples()
                s[i] = replace(s[i], old_pid=status)
                self.assertFalse(retirement_candidate(s, comm=COMM))

    def test_same_pid_new_starttime(self):
        s = valid_samples()
        for i in (3, 4):
            s[i] = replace(s[i], tasks=(Task(12, 120, COMM),), old_pid='reused')
        self.assertTrue(retirement_candidate(s, comm=COMM))
        for i in (3, 4):
            s[i] = replace(s[i], tasks=s[0].tasks)
        self.assertFalse(retirement_candidate(s, comm=COMM))

    def test_wrong_context_boot_order_and_ambiguity(self):
        for i, changes in ((1, {'context': 'home_only'}), (3, {'context': 'rca'}),
                           (2, {'boot': 'boot-b'}), (2, {'tick': 2}),
                           (1, {'tasks': (Task(12, 100, COMM),)}),
                           (3, {'tasks': (Task(13, 120, COMM), Task(14, 121, COMM))}),
                           (4, {'tasks': (Task(14, 121, COMM),)}),
                           (4, {'tasks': (Task(13, 120, 'different'),)})):
            s = valid_samples()
            s[i] = replace(s[i], **changes)
            self.assertFalse(retirement_candidate(s, comm=COMM), changes)

    def test_no_single_missing_snapshot_or_name_only(self):
        s = valid_samples()
        self.assertFalse(retirement_candidate(s[:2] + s[3:], comm=COMM))
        self.assertFalse(retirement_candidate(s, comm='AUDINTask Thread'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
