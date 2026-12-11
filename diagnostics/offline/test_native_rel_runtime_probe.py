"""Host analogue of the original REL probe; not ARM or Sony qualification."""
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from test_native_rel_abi import C, MAP

SOURCE = Path(__file__).with_name('native_rel_runtime_probe.c')


def compile_host(root, source):
    # Only relax the fixture's ARM-specific pointer/header-size assertions.
    source = source.replace('sizeof(void *) == 4 && sizeof(u32) == 4', 'sizeof(u32) == 4')
    source = source.replace('sizeof(struct ProbeHeader) == 12',
                            'sizeof(struct ProbeHeader) == sizeof(void *) + 8')
    (root / 'fixture.c').write_text(source, encoding='ascii')
    (root / 'fixture.map').write_text(MAP, encoding='ascii')
    subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-O2', '-fPIC', '-shared',
                    '-fvisibility=hidden', '-Wl,--hash-style=sysv,--version-script=fixture.map',
                    '-o', 'fixture.so', 'fixture.c'], cwd=root, check=True)
    subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-Wall', '-Wextra', '-Werror',
                    str(SOURCE), '-ldl', '-o', str(root / 'probe')], check=True)


def run_fixture(source):
    with tempfile.TemporaryDirectory(prefix='frank-rel-host-') as directory:
        root = Path(directory)
        compile_host(root, source)
        return subprocess.run([str(root / 'probe'), str(root / 'fixture.so')],
                              capture_output=True, text=True, timeout=5)


class HostRuntimeAnalogue(unittest.TestCase):
    def test_relocated_table_and_reserved_word(self):
        result = run_fixture(C)
        self.assertEqual(result.returncode, 0, result.stderr)
        width = struct.calcsize('P')
        self.assertEqual(result.stdout.strip(),
                         f'FRANK_REL_FIXTURE_OK pointer_bytes={width} header_bytes={width+8}')

    def test_bad_version_rejected(self):
        result = run_fixture(C.replace('header = {0, 1,', 'header = {0, 2,'))
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertNotIn('FRANK_REL_FIXTURE_OK', result.stdout)

    def test_bad_export_flag_rejected(self):
        result = run_fixture(C.replace('export_flag = 0;', 'export_flag = 1;'))
        self.assertEqual(result.returncode, 2, result.stderr)

    def test_nonnull_terminator_rejected(self):
        result = run_fixture(C.replace('___frankabiprobe_indexfunc_0, 0',
                                       '___frankabiprobe_indexfunc_0, ___frankabiprobe_indexfunc_0'))
        self.assertEqual(result.returncode, 2, result.stderr)

    def test_unexpected_selector_rejected(self):
        result = run_fixture(C.replace('entry == 3 ?', 'entry >= 3 ?'))
        self.assertEqual(result.returncode, 3, result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
