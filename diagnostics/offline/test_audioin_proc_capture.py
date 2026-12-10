"""Host-only preparation of B03 passive evidence collection.
No target transport, commands, polling, or automatic gate decisions.
A consistent read is not proof of full visibility or PARTY context.
"""
from dataclasses import dataclass
from pathlib import Path
import tempfile
import time
import unittest
import uuid

from test_audioin_retirement_evidence import Task, parse_stat


@dataclass(frozen=True)
class Capture:
    boot: str | None
    begin_ns: int
    end_ns: int
    consistent: bool
    candidates: tuple[Task, ...]
    old_pid: str
    reason: str


def read_small(path, limit=8192):
    with path.open('rb') as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('oversize observation')
    return data.decode('utf-8', errors='strict')


def boot_id(root):
    return str(uuid.UUID(read_small(root / 'sys/kernel/random/boot_id', 128).strip()))


def pids(root, limit):
    result = set()
    for entry in root.iterdir():
        name = entry.name
        if name.isascii() and name.isdecimal():
            pid = int(name)
            if pid <= 0 or str(pid) != name:
                raise ValueError('invalid PID directory')
            result.add(pid)
            if len(result) > limit:
                raise ValueError('PID limit exceeded')
    if not result:
        raise ValueError('empty PID view')
    return result


def task(root, pid):
    return parse_stat(read_small(root / str(pid) / 'stat'), pid)


def scan(root, limit):
    before = pids(root, limit)
    records = {pid: task(root, pid) for pid in sorted(before)}
    if pids(root, limit) != before:
        raise ValueError('PID set changed during scan')
    return records


def old_status(root, old, records):
    if old is None:
        return 'unchecked'
    try:
        observed = task(root, old.pid)
    except FileNotFoundError:
        # ENOENT for stat is not absence if the PID directory still exists.
        try:
            (root / str(old.pid)).stat()
        except FileNotFoundError:
            if old.pid not in records:
                return 'absent'
        raise ValueError('ambiguous old PID absence')
    if records.get(old.pid) != observed:
        raise ValueError('old PID changed during scan')
    if observed.identity == old.identity:
        return 'present'
    return 'reused' if observed.starttime > old.starttime else 'error'


def capture(root, *, comm, old=None, limit=4096):
    """Two bounded enumeration passes; no retries, no target actions.

    'consistent' only describes the view sampled, not kernel-wide visibility,
    absence between observations, media ownership, or an authorization.
    Do not pass it directly as Snapshot.complete without independent evidence.
    """
    begin = time.monotonic_ns()
    boot = None
    try:
        if not comm or limit < 1:
            raise ValueError('invalid capture configuration')
        boot = boot_id(root)
        first = scan(root, limit)
        status = old_status(root, old, first)
        second = scan(root, limit)
        if first != second:
            raise ValueError('task identity/name changed between passes')
        if old_status(root, old, second) != status or status == 'error':
            raise ValueError('old PID inconsistent')
        if boot_id(root) != boot:
            raise ValueError('boot changed during capture')
        candidates = tuple(t for t in second.values() if t.comm == comm)
        return Capture(boot, begin, time.monotonic_ns(), True, candidates, status, '')
    except (OSError, ValueError) as exc:
        # Discard all partially collected candidates; never call this absence.
        return Capture(boot, begin, time.monotonic_ns(), False, (), 'error',
                       type(exc).__name__)


COMM = 'AUDINTask Threa'  # fixture only, not confirmed device comm
BOOT = '12345678-1234-4321-8765-123456789abc'


def write_task(root, pid, name, start):
    directory = root / str(pid)
    directory.mkdir(exist_ok=True)
    (directory / 'stat').write_text(f'{pid} ({name}) S ' + '0 ' * 18 + f'{start} 0\n')


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        boot = self.root / 'sys/kernel/random/boot_id'
        boot.parent.mkdir(parents=True)
        boot.write_text(BOOT + '\n')
        write_task(self.root, 1, 'init', 1)
        write_task(self.root, 12, COMM, 100)

    def test_positive_and_old_present(self):
        c = capture(self.root, comm=COMM, old=Task(12, 100, COMM))
        self.assertTrue(c.consistent)
        self.assertEqual(c.candidates, (Task(12, 100, COMM),))
        self.assertEqual(c.old_pid, 'present')
        self.assertEqual(c.boot, BOOT)
        self.assertLessEqual(c.begin_ns, c.end_ns)

    def test_absence_and_reused_pid(self):
        old = Task(12, 100, COMM)
        (self.root / '12/stat').unlink()
        (self.root / '12').rmdir()
        c = capture(self.root, comm=COMM, old=old)
        self.assertTrue(c.consistent)
        self.assertEqual((c.candidates, c.old_pid), ((), 'absent'))
        write_task(self.root, 12, COMM, 110)
        c = capture(self.root, comm=COMM, old=old)
        self.assertTrue(c.consistent)
        self.assertEqual(c.old_pid, 'reused')

    def test_missing_or_malformed_stat_not_absence(self):
        old = Task(12, 100, COMM)
        (self.root / '12/stat').unlink()
        c = capture(self.root, comm=COMM, old=old)
        self.assertFalse(c.consistent)
        self.assertEqual(c.old_pid, 'error')
        (self.root / '12/stat').write_text('12 (broken) S')
        self.assertFalse(capture(self.root, comm=COMM).consistent)

    def test_duplicate_candidates_retained(self):
        write_task(self.root, 13, COMM, 120)
        c = capture(self.root, comm=COMM)
        self.assertTrue(c.consistent)
        self.assertEqual(len(c.candidates), 2)

    def test_bad_boot_and_limit(self):
        self.assertFalse(capture(self.root, comm=COMM, limit=1).consistent)
        (self.root / 'sys/kernel/random/boot_id').write_text('invalid')
        self.assertFalse(capture(self.root, comm=COMM).consistent)

    def test_identity_change_between_passes(self):
        from unittest.mock import patch
        real_scan = scan
        calls = 0

        def changing_scan(root, limit):
            nonlocal calls
            result = real_scan(root, limit)
            calls += 1
            if calls == 1:
                write_task(root, 12, COMM, 101)
            return result

        with patch(__name__ + '.scan', side_effect=changing_scan):
            self.assertFalse(capture(self.root, comm=COMM).consistent)

    def test_boot_change_between_passes(self):
        from unittest.mock import patch
        with patch(__name__ + '.boot_id', side_effect=[BOOT, str(uuid.uuid4())]):
            self.assertFalse(capture(self.root, comm=COMM).consistent)

    def test_unreadable_stat_not_absence(self):
        from unittest.mock import patch
        real_task = task

        def failed_task(root, pid):
            if pid == 12:
                raise PermissionError('fixture')
            return real_task(root, pid)

        with patch(__name__ + '.task', side_effect=failed_task):
            c = capture(self.root, comm=COMM, old=Task(12, 100, COMM))
        self.assertFalse(c.consistent)
        self.assertEqual((c.candidates, c.old_pid), ((), 'error'))

    def test_pid_set_change_within_scan(self):
        from unittest.mock import patch
        with patch(__name__ + '.pids', side_effect=[{1, 12}, {1}]):
            self.assertFalse(capture(self.root, comm=COMM).consistent)


if __name__ == '__main__':
    unittest.main(verbosity=2)
