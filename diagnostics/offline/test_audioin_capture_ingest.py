"""Host-only normalized capture ingest; not a target collector or gate verdict.
Raw transcript retention and independent visibility/context review remain required.
"""
from dataclasses import dataclass
import json
import unittest
import uuid

from test_audioin_retirement_evidence import Task, Snapshot, parse_stat, retirement_candidate


MAX_BYTES = 8 * 1024 * 1024
MAX_PIDS = 4096
MAX_STAT = 8192


@dataclass(frozen=True)
class Observation:
    boot: str
    begin_ns: int
    end_ns: int
    candidates: tuple[Task, ...]
    old_pid: str


def keys(obj, expected):
    if type(obj) is not dict or set(obj) != set(expected.split()):
        raise ValueError('unexpected fields')


def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError('duplicate JSON key')
        result[k] = v
    return result


def integer(value, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError('invalid integer')
    return value


def pidset(values):
    if type(values) is not list or not 1 <= len(values) <= MAX_PIDS:
        raise ValueError('invalid PID list')
    result = {integer(p, 1) for p in values}
    if len(result) != len(values):
        raise ValueError('duplicate PID')
    return result


def stat(raw, pid):
    if type(raw) is not str or len(raw.encode('utf-8')) > MAX_STAT or '\x00' in raw:
        raise ValueError('invalid raw stat')
    return parse_stat(raw, pid)


def check_old(check, old, records):
    if old is None:
        if check is not None:
            raise ValueError('unexpected old PID check')
        return 'unchecked'
    keys(check, 'pid directory stat error')
    if integer(check['pid'], 1) != old.pid:
        raise ValueError('wrong old PID')
    if (check['directory'], check['stat'], check['error']) == ('absent', None, 'ENOENT'):
        if old.pid in records:
            raise ValueError('contradictory absence')
        return 'absent'
    if check['directory'] != 'present' or check['error'] is not None:
        raise ValueError('ambiguous direct check')
    task = stat(check['stat'], old.pid)
    if records.get(old.pid) != task:
        raise ValueError('direct check disagrees with scan')
    if task == old:
        return 'present'
    if task.starttime > old.starttime:
        return 'reused'
    raise ValueError('old identity not reconciled')


def scan_pass(obj, old):
    keys(obj, 'before after stats old')
    before, after = pidset(obj['before']), pidset(obj['after'])
    if before != after or type(obj['stats']) is not list or len(obj['stats']) != len(before):
        raise ValueError('incomplete enumeration')
    records = {}
    for row in obj['stats']:
        if type(row) is not list or len(row) != 2:
            raise ValueError('invalid stat row')
        pid = integer(row[0], 1)
        if pid not in before or pid in records:
            raise ValueError('unexpected or duplicate stat PID')
        records[pid] = stat(row[1], pid)
    return records, check_old(obj['old'], old, records)


def ingest(raw, *, comm, old=None):
    """Parse one normalized JSON byte record, or raise ValueError.

    No visibility or media-phase assertions are accepted from this record.
    An Observation establishes only internal consistency of supplied evidence;
    it cannot verify collector truth, time source, target identity or freshness.
    """
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BYTES or not comm:
        raise ValueError('invalid input')
    try:
        obj = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_pairs)
        keys(obj, 'schema boot_before boot_after begin_ns end_ns passes')
        if type(obj['schema']) is not int or obj['schema'] != 1:
            raise ValueError('unsupported schema')
        boot = str(uuid.UUID(obj['boot_before']))
        if str(uuid.UUID(obj['boot_after'])) != boot:
            raise ValueError('boot changed')
        begin, end = integer(obj['begin_ns']), integer(obj['end_ns'])
        if begin >= end or type(obj['passes']) is not list or len(obj['passes']) != 2:
            raise ValueError('invalid capture bounds')
        first, second = (scan_pass(p, old) for p in obj['passes'])
        if first != second:
            raise ValueError('passes disagree')
        records, status = second
        return Observation(boot, begin, end,
                           tuple(t for _, t in sorted(records.items()) if t.comm == comm), status)
    except (AttributeError, TypeError, OverflowError, RecursionError) as exc:
        raise ValueError('invalid capture structure') from exc


BOOT = '12345678-1234-4321-8765-123456789abc'
COMM = 'fixture audio'  # not an observed target task name
OLD = Task(12, 100, COMM)
NEW = Task(13, 120, COMM)


def raw_stat(t):
    return f'{t.pid} ({t.comm}) S ' + '0 ' * 18 + f'{t.starttime} 0\n'


def fixture(tasks=(OLD,), old=None, tick=1):
    tasks = (Task(1, 1, 'init'),) + tasks
    ids = [t.pid for t in tasks]
    direct = None
    if old is not None:
        found = next((t for t in tasks if t.pid == old.pid), None)
        direct = dict(pid=old.pid, directory='present' if found else 'absent',
                      stat=raw_stat(found) if found else None, error=None if found else 'ENOENT')
    p = dict(before=ids, after=ids, stats=[[t.pid, raw_stat(t)] for t in tasks], old=direct)
    return json.loads(json.dumps(dict(schema=1, boot_before=BOOT, boot_after=BOOT,
                                    begin_ns=tick*10, end_ns=tick*10+1, passes=[p,p])))


def encode(obj):
    return json.dumps(obj).encode('utf-8')


class IngestTests(unittest.TestCase):
    def test_consistent_record(self):
        o = ingest(encode(fixture()), comm=COMM)
        self.assertEqual((o.candidates, o.old_pid), ((OLD,), 'unchecked'))
        self.assertFalse(hasattr(o, 'complete'))

    def test_absent_and_reused(self):
        for tasks, expected in [((), 'absent'), ((Task(12, 120, COMM),), 'reused'), ((OLD,), 'present')]:
            self.assertEqual(ingest(encode(fixture(tasks, OLD)), comm=COMM, old=OLD).old_pid, expected)

    def test_missing_duplicate_and_changed_pid_set(self):
        for field, value in [('stats', []), ('before', [1,12,12]), ('after', [1]),
                             ('stats', [[1, raw_stat(Task(1,1,'init'))]]*2)]:
            f = fixture(); f['passes'][0][field] = value
            with self.assertRaises(ValueError): ingest(encode(f), comm=COMM)

    def test_failed_direct_read_not_absence(self):
        for patch in [{'error':'EACCES'}, {'directory':'present'}, {'pid':13}]:
            f = fixture((), OLD); f['passes'][0]['old'].update(patch)
            with self.assertRaises(ValueError): ingest(encode(f), comm=COMM, old=OLD)

    def test_changed_identity_and_boot(self):
        f = fixture(); f['passes'][1]['stats'][1][1] = raw_stat(Task(12,101,COMM))
        with self.assertRaises(ValueError): ingest(encode(f), comm=COMM)
        f = fixture(); f['boot_after'] = str(uuid.UUID(int=1))
        with self.assertRaises(ValueError): ingest(encode(f), comm=COMM)

    def test_schema_and_bounds(self):
        for patch in [{'schema':True}, {'begin_ns':11}, {'complete':True}, {'passes':[]}]:
            f = fixture(); f.update(patch)
            with self.assertRaises(ValueError): ingest(encode(f), comm=COMM)
        for raw in [b'{"schema":1,"schema":1}', b'\xff', b' '*(MAX_BYTES+1)]:
            with self.assertRaises(ValueError): ingest(raw, comm=COMM)

    def test_duplicate_candidates_retained(self):
        o = ingest(encode(fixture((OLD,NEW))), comm=COMM)
        self.assertEqual(o.candidates, (OLD,NEW))

    def test_existing_oracle_with_explicit_fixture_context(self):
        phases = ('party_active','retired','retired','party_restart','party_restart')
        samples = []
        for i, tasks in enumerate(((OLD,),(),(),(NEW,),(NEW,)), 1):
            old = OLD if i>1 else None
            o = ingest(encode(fixture(tasks, old, i)), comm=COMM, old=old)
            # These are independently supplied SYNTHETIC phase/visibility labels.
            samples.append(Snapshot(o.boot, o.end_ns, True, phases[i-1], o.candidates, o.old_pid))
        self.assertTrue(retirement_candidate(samples, comm=COMM))


if __name__ == '__main__':
    unittest.main(verbosity=2)
