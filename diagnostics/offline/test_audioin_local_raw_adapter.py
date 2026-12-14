"""Local Linux reference adapter for B03RAW1. Not a Sony collector.
No remote transport, target commands, visibility assertion or retry loop.
"""
import errno
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from test_audioin_capture_ingest import MAX_BYTES, MAX_PIDS, MAX_STAT, ingest
from test_audioin_raw_normalization import frame, normalize
from test_audioin_retirement_evidence import parse_stat

DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK


def read_bounded(root, name, limit):
    fd = os.open(name, FILE_FLAGS, dir_fd=root)
    with os.fdopen(fd, 'rb') as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('oversized read')
    return data


def pid_directory(root, pid):
    if type(pid) is not int or pid <= 0:
        raise ValueError('invalid PID')
    return os.open(str(pid), DIR_FLAGS, dir_fd=root)


def old_frame(root, pid, label):
    # Only ENOENT from opening the PID directory counts as observed absence.
    # ENOENT reading stat inside a previously opened directory is ambiguous.
    try:
        directory = pid_directory(root, pid)
    except OSError as exc:
        if exc.errno == errno.ENOENT:
            return frame(label, b'', 'enoent')
        raise
    try:
        return frame(label, read_bounded(directory, 'stat', MAX_STAT))
    finally:
        os.close(directory)


def ids(root):
    values = sorted(int(name) for name in os.listdir(root)
                    if name.isascii() and name.isdecimal() and not name.startswith('0'))
    if not 1 <= len(values) <= MAX_PIDS:
        raise ValueError('enumeration out of bounds')
    return values


def listing(values):
    return ''.join(f'{pid}\n' for pid in values).encode('ascii')


def capture_local(*, comm, old=None):
    """One bounded read-only attempt at actual local /proc; no retries.

    A successful result is internal consistency, not proof of full visibility.
    On an error the attempt raises; no diagnostic error transcript is returned.
    """
    root = os.open('/proc', DIR_FLAGS)
    rows = []
    total = 0

    def append(row):
        nonlocal total
        total += len(row)
        if total > MAX_BYTES:
            raise ValueError('capture too large')
        rows.append(row)

    try:
        append(frame('format', b'B03RAW1'))
        append(frame('begin_ns', str(time.monotonic_ns()).encode('ascii')))
        append(frame('boot_before', read_bounded(root, 'sys/kernel/random/boot_id', 37)))
        for i in (1, 2):
            prefix = f'pass{i}.'
            before = ids(root)
            append(frame(prefix + 'before', listing(before)))
            for pid in before:
                directory = pid_directory(root, pid)
                try:
                    append(frame(prefix + f'stat.{pid}', read_bounded(directory, 'stat', MAX_STAT)))
                finally:
                    os.close(directory)
            append(frame(prefix + 'after', listing(ids(root))))
            if old is not None:
                append(old_frame(root, old.pid, prefix + f'old.{old.pid}'))
        append(frame('boot_after', read_bounded(root, 'sys/kernel/random/boot_id', 37)))
        append(frame('end_ns', str(time.monotonic_ns()).encode('ascii')))
    finally:
        os.close(root)
    raw = b''.join(rows)
    return raw, normalize(raw, comm=comm, old=old)


class LocalAdapterTests(unittest.TestCase):
    def test_missing_directory_distinct_from_missing_stat(self):
        with tempfile.TemporaryDirectory() as temp:
            root = os.open(temp, DIR_FLAGS)
            try:
                self.assertEqual(old_frame(root, 12, 'old'), frame('old', b'', 'enoent'))
                (Path(temp) / '12').mkdir()
                with self.assertRaises(FileNotFoundError):
                    old_frame(root, 12, 'old')
                (Path(temp) / '12/stat').write_bytes(b'exact bytes\n')
                self.assertEqual(old_frame(root, 12, 'old'), frame('old', b'exact bytes\n'))
            finally:
                os.close(root)

    def test_permission_error_not_absence(self):
        with patch(__name__ + '.pid_directory', side_effect=PermissionError(errno.EACCES, 'denied')):
            with self.assertRaises(PermissionError):
                old_frame(0, 12, 'old')

    def test_symlink_and_oversize_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp); (p / '12').symlink_to('/proc/self')
            (p / '13').mkdir(); (p / '13/stat').write_bytes(b'x' * (MAX_STAT+1))
            root = os.open(temp, DIR_FLAGS)
            try:
                with self.assertRaises(OSError): old_frame(root, 12, 'old')
                with self.assertRaises(ValueError): old_frame(root, 13, 'old')
            finally:
                os.close(root)

    def test_controlled_local_child_directory_lifetime(self):
        child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
        root = os.open('/proc', DIR_FLAGS)
        try:
            data = Path(f'/proc/{child.pid}/stat').read_bytes()
            identity = parse_stat(data.decode('utf-8'), child.pid)
            # State and counters may change, so check the identity only.
            import base64
            import json
            row = json.loads(old_frame(root, child.pid, 'old'))
            self.assertEqual(row[:2], ['old', 'ok'])
            self.assertEqual(parse_stat(base64.b64decode(row[2]).decode('utf-8'), child.pid), identity)
            child.terminate(); child.wait(timeout=5)
            self.assertEqual(old_frame(root, child.pid, 'old'), frame('old', b'', 'enoent'))
        finally:
            if child.poll() is None:
                child.kill(); child.wait(timeout=5)
            os.close(root)

    def test_actual_self_identity_in_single_local_capture(self):
        pid = os.getpid()
        identity = parse_stat(Path(f'/proc/{pid}/stat').read_text(), pid)
        raw, normalized = capture_local(comm=identity.comm, old=identity)
        obs = ingest(normalized, comm=identity.comm, old=identity)
        self.assertIn(identity, obs.candidates)
        self.assertEqual(obs.old_pid, 'present')
        self.assertGreater(len(raw), 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
