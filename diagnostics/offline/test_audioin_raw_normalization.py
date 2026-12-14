"""Host-side framed raw observation normalization; no target collector.
Frames preserve output bytes, order and explicitly recorded read status.
A trusted adapter and independent visibility/context review are still required.
"""
import base64
import binascii
import json
import unittest
from pathlib import Path

from test_audioin_capture_ingest import (
    MAX_BYTES, MAX_PIDS, MAX_STAT, COMM, OLD, NEW, fixture, ingest, unique_pairs,
)


def frame(label, payload=b'', status='ok'):
    return json.dumps([label, status, base64.b64encode(payload).decode('ascii')],
                      separators=(',', ':')).encode('ascii') + b'\n'


def decimal(raw):
    if not raw or len(raw) > 20 or not raw.isdigit() or (len(raw) > 1 and raw[0] == 48):
        raise ValueError('invalid decimal')
    return int(raw)


def normalize(raw, *, comm, old=None):
    """Return canonical schema1 bytes derived only from ordered frames.

    This format is a host adapter contract, not arbitrary terminal output.
    'enoent' must be positively established by the adapter; ordinary shell
    failure is not absence. Frame labels and timestamps are not authenticated.
    """
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BYTES or not raw.endswith(b'\n'):
        raise ValueError('invalid raw bounds')
    rows = iter(raw.split(b'\n')[:-1])

    def take(label, statuses=('ok',)):
        try:
            row = json.loads(next(rows).decode('ascii'), object_pairs_hook=unique_pairs)
            if (type(row) is not list or len(row) != 3 or row[0] != label or
                    row[1] not in statuses or type(row[2]) is not str):
                raise ValueError('unexpected frame')
            value = base64.b64decode(row[2], validate=True)
            if base64.b64encode(value).decode('ascii') != row[2]:
                raise ValueError('noncanonical payload')
            return row[1], value
        except (StopIteration, UnicodeError, binascii.Error, TypeError, RecursionError) as exc:
            raise ValueError('invalid frame') from exc

    def text(label, bound=MAX_STAT):
        _, data = take(label)
        if len(data) > bound or b'\x00' in data:
            raise ValueError('invalid text output')
        return data.decode('utf-8')

    def pids(label):
        _, data = take(label)
        if not data.endswith(b'\n'):
            raise ValueError('invalid enumeration')
        lines = data[:-1].split(b'\n')
        if not 1 <= len(lines) <= MAX_PIDS:
            raise ValueError('invalid enumeration count')
        ids = [decimal(line) for line in lines]
        if min(ids) < 1 or len(set(ids)) != len(ids):
            raise ValueError('invalid enumeration PID')
        return ids

    if take('format')[1] != b'B03RAW1':
        raise ValueError('unsupported raw format')
    begin = decimal(take('begin_ns')[1])
    boot_before = text('boot_before', 37).removesuffix('\n')
    passes = []
    for number in (1, 2):
        prefix = f'pass{number}.'
        before = pids(prefix + 'before')
        stats = [[pid, text(prefix + f'stat.{pid}')] for pid in before]
        after = pids(prefix + 'after')
        direct = None
        if old is not None:
            status, data = take(prefix + f'old.{old.pid}', ('ok', 'enoent'))
            if status == 'enoent' and not data:
                direct = dict(pid=old.pid, directory='absent', stat=None, error='ENOENT')
            elif status == 'ok' and 0 < len(data) <= MAX_STAT and b'\x00' not in data:
                direct = dict(pid=old.pid, directory='present', stat=data.decode('utf-8'), error=None)
            else:
                raise ValueError('ambiguous old PID output')
        passes.append(dict(before=before, after=after, stats=stats, old=direct))
    boot_after = text('boot_after', 37).removesuffix('\n')
    end = decimal(take('end_ns')[1])
    if next(rows, None) is not None:
        raise ValueError('unexpected trailing frame')
    obj = dict(schema=1, boot_before=boot_before, boot_after=boot_after,
               begin_ns=begin, end_ns=end, passes=passes)
    normalized = json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode('ascii')
    ingest(normalized, comm=comm, old=old)
    return normalized


def corresponds(raw, normalized, *, comm, old=None):
    try:
        return type(normalized) is bytes and normalize(raw, comm=comm, old=old) == normalized
    except (ValueError, TypeError):
        return False


def fixture_frames(obj):
    """Synthetic adapter output only; never target evidence."""
    result = [frame('format', b'B03RAW1'), frame('begin_ns', str(obj['begin_ns']).encode()),
              frame('boot_before', (obj['boot_before'] + '\n').encode())]
    for i, p in enumerate(obj['passes'], 1):
        prefix = f'pass{i}.'
        ids = lambda values: ''.join(f'{pid}\n' for pid in values).encode()
        result.append(frame(prefix + 'before', ids(p['before'])))
        result.extend(frame(prefix + f'stat.{pid}', data.encode()) for pid, data in p['stats'])
        result.append(frame(prefix + 'after', ids(p['after'])))
        if p['old'] is not None:
            o = p['old']
            result.append(frame(prefix + f'old.{o["pid"]}', (o['stat'] or '').encode(),
                                'ok' if o['error'] is None else o['error'].lower()))
    return result + [frame('boot_after', (obj['boot_after'] + '\n').encode()),
                     frame('end_ns', str(obj['end_ns']).encode())]


class RawNormalizationTests(unittest.TestCase):
    def test_positive_and_preserved_stat_bytes(self):
        f = fixture(); raw = b''.join(fixture_frames(f))
        n = normalize(raw, comm=COMM)
        self.assertEqual(json.loads(n), f)
        self.assertTrue(corresponds(raw, n, comm=COMM))
        self.assertEqual(ingest(n, comm=COMM).candidates, (OLD,))

    def test_old_absence_and_present(self):
        for tasks, expected in [((), 'absent'), ((OLD,), 'present'), ((NEW,), 'absent')]:
            n = normalize(b''.join(fixture_frames(fixture(tasks, OLD))), comm=COMM, old=OLD)
            self.assertEqual(ingest(n, comm=COMM, old=OLD).old_pid, expected)

    def test_missing_reordered_repeated_and_extra_frames(self):
        f = fixture_frames(fixture())
        for rows in (f[:-1], f[:4]+f[5:], f[:4]+[f[5],f[4]]+f[6:], f[:4]+[f[4]]+f[4:], f+[f[-1]]):
            with self.assertRaises(ValueError): normalize(b''.join(rows), comm=COMM)

    def test_failed_read_not_absence(self):
        f = fixture((), OLD); f['passes'][0]['old']['error'] = 'EACCES'
        with self.assertRaises(ValueError): normalize(b''.join(fixture_frames(f)), comm=COMM, old=OLD)
        f = fixture_frames(fixture((), OLD)); i = next(i for i, row in enumerate(f) if b'pass1.old.' in row)
        f[i] = frame('pass1.old.12', b'error', 'enoent')
        with self.assertRaises(ValueError): normalize(b''.join(f), comm=COMM, old=OLD)

    def test_inconsistent_scan_and_boot(self):
        f = fixture(); f['passes'][1]['after'] = [1]
        with self.assertRaises(ValueError): normalize(b''.join(fixture_frames(f)), comm=COMM)
        f = fixture(); f['boot_after'] = '00000000-0000-0000-0000-000000000000'
        with self.assertRaises(ValueError): normalize(b''.join(fixture_frames(f)), comm=COMM)

    def test_correspondence_not_hash_only(self):
        raw = b''.join(fixture_frames(fixture()))
        other = normalize(b''.join(fixture_frames(fixture(tick=2))), comm=COMM)
        self.assertFalse(corresponds(raw, other, comm=COMM))
        self.assertFalse(corresponds(raw, normalize(raw, comm=COMM)+b' ', comm=COMM))

    def test_malformed_frame_and_bounds(self):
        raw = b''.join(fixture_frames(fixture()))
        for bad in (raw[:-1], b'\xff\n'+raw, b'[]\n'+raw, b' '* (MAX_BYTES+1), raw.replace(b'QjAzUkFXMQ==', b'QjAzUkFXMQ?=', 1)):
            with self.assertRaises(ValueError): normalize(bad, comm=COMM)

    def test_live_host_stat_payload(self):
        # Positive local byte preservation only, NOT a complete /proc scan.
        import os
        from test_audioin_retirement_evidence import parse_stat
        pid = os.getpid(); data = Path(f'/proc/{pid}/stat').read_bytes()
        task = parse_stat(data.decode('utf-8'), pid)
        f = fixture()
        for p in f['passes']:
            p.update(before=[pid], after=[pid], stats=[[pid, data.decode('utf-8')]])
        n = normalize(b''.join(fixture_frames(f)), comm=task.comm)
        self.assertEqual(ingest(n, comm=task.comm).candidates, (task,))
        self.assertEqual(json.loads(n)['passes'][0]['stats'][0][1].encode(), data)


if __name__ == '__main__':
    unittest.main(verbosity=2)
