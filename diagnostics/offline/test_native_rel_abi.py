"""Build-only ARM ELF shape fixture. No Sony code, runtime, or device I/O."""
import hashlib
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import unittest

C = r'''/* Inert build-only ABI fixture. Not a Sony module, no device actions. */
typedef unsigned int u32;
_Static_assert(sizeof(void *) == 4 && sizeof(u32) == 4, "32-bit ABI required");
struct ProbeHeader { void *loader_word; u32 version; u32 size; };
_Static_assert(sizeof(struct ProbeHeader) == 12, "fixture layout");
static struct ProbeHeader header = {0, 1, sizeof(struct ProbeHeader)};
__attribute__((visibility("default"))) const u32 ___frankabiprobe_export_flag = 0;
/* Fixture entry only; no native calls or production admission semantics. */
__attribute__((visibility("default"))) void *___frankabiprobe_indexfunc_0(void *opaque, u32 entry) {
    (void)opaque;
    return entry == 3 ? &header : (void *)0;
}
__attribute__((visibility("default"))) void *(*const ___frankabiprobe_index_functions[])(void *, u32) = {
    ___frankabiprobe_indexfunc_0, 0
};
'''
MAP = '''VERS_1.0 {
  global: ___frankabiprobe_export_flag; ___frankabiprobe_indexfunc_0; ___frankabiprobe_index_functions;
  local: *;
};
'''


def readelf(path, *args):
    return subprocess.check_output([os.environ.get('READELF', 'readelf'), *args,
                                    '-W', str(path)], text=True,
                                   env={**os.environ, 'LC_ALL': 'C'})


def build(root, compact=False):
    (root / 'fixture.c').write_text(C, encoding='ascii')
    (root / 'fixture.map').write_text(MAP, encoding='ascii')
    name = 'fixture_compact.elf' if compact else 'fixture.elf'
    flags = '-Wl,--hash-style=sysv,--version-script=fixture.map,-z,max-page-size=32768'
    if compact:
        # Layout comparison ONLY; never recommend disabling RELRO for product.
        flags += ',--no-rosegment,-z,norelro,-z,noseparate-code'
    subprocess.run([os.environ.get('CLANG', 'clang'), '--target=arm-linux-gnueabi',
                    '-march=armv6kz', '-marm', '-mfloat-abi=soft', '-std=c11',
                    '-O2', '-fPIC', '-fvisibility=hidden', '-ffreestanding',
                    '-fno-stack-protector', '-fno-unwind-tables',
                    '-fno-asynchronous-unwind-tables', '-nostdlib', '-shared',
                    '-fuse-ld=lld', flags, '-o', name, 'fixture.c'],
                   cwd=root, check=True)
    return root / name


def inspect_fixture(path):
    data = path.read_bytes()
    assert data[:7] == b'\x7fELF\x01\x01\x01'
    fields = struct.unpack_from('<HHIIIIIHHHHHH', data, 16)
    kind, machine, ver, entry, phoff, shoff, flags, ehsize, phentsize, phnum, *_ = fields
    assert (kind, machine, ver, entry, ehsize, phentsize) == (3, 40, 1, 0, 52, 32)
    assert flags & 0xff000000 == 0x05000000 and flags & 0x200
    assert not flags & 0x400
    loads = []
    for i in range(phnum):
        kind, offset, va, _, filesz, memsz, perm, align = struct.unpack_from('<8I', data, phoff + i * 32)
        if kind != 1:
            continue
        assert align == 0x8000 and offset % align == va % align
        assert filesz <= memsz and offset + filesz <= len(data)
        assert perm & 3 != 3  # no writable+executable segment
        loads.append((offset, va, filesz, perm))
    assert any(p & 1 for _, _, _, p in loads) and any(p & 2 for _, _, _, p in loads)

    def bytes_at(va, n):
        for offset, start, size, _ in loads:
            if start <= va and va + n <= start + size:
                pos = offset + va - start
                return data[pos:pos + n]
        raise AssertionError('VA not file-backed')

    syms = {}
    for line in readelf(path, '--dyn-syms').splitlines():
        m = re.match(r'\s*\d+:\s+([0-9a-f]+)\s+(\d+)\s+(\w+)\s+GLOBAL\s+DEFAULT\s+(\S+)\s+(\S+)', line)
        if m:
            va, size, typ, ndx, name = m.groups()
            assert ndx != 'UND'
            syms[name] = (int(va, 16), int(size), typ)
    prefix = '___frankabiprobe_'
    names = [prefix + suffix + '@@VERS_1.0' for suffix in ('export_flag', 'indexfunc_0', 'index_functions')]
    assert set(syms) == set(names)
    export, func, table = (syms[n] for n in names)
    assert export[1:] == (4, 'OBJECT') and bytes_at(export[0], 4) == bytes(4)
    assert func[1] > 0 and func[2] == 'FUNC'
    assert any(start <= func[0] and func[0] + func[1] <= start + size and perm & 1
               for _, start, size, perm in loads)
    assert table[1:] == (8, 'OBJECT') and bytes_at(table[0], 8) == bytes(8)
    rel = readelf(path, '-r')
    lines = [line for line in rel.splitlines() if 'R_ARM_' in line]
    assert len(lines) == 1 and 'R_ARM_ABS32' in lines[0] and names[1] in lines[0]
    assert int(lines[0].split()[0], 16) == table[0]
    dynamic = readelf(path, '-d')
    for tag in ('(HASH)', '(REL)', '(VERDEF)', '(VERSYM)'):
        assert tag in dynamic
    for tag in ('(NEEDED)', '(TEXTREL)', '(GNU_HASH)', '(RELR)', '(RELA)'):
        assert tag not in dynamic
    attributes = readelf(path, '-A')
    assert re.search(r'Tag_CPU_arch: v6(?:KZ)?\s*$', attributes, re.M)
    assert 'Tag_ARM_ISA_use: Yes' in attributes
    print(f'{path.name}: {len(data)} bytes, LOAD={len(loads)}, SHA256={hashlib.sha256(data).hexdigest()}', flush=True)
    return len(loads)


class BuildOnlyAbiTests(unittest.TestCase):
    def test_default_and_layout_comparison(self):
        with tempfile.TemporaryDirectory(prefix='frank-abi-') as directory:
            root = Path(directory)
            default = build(root)
            compact = build(root, compact=True)
            self.assertGreaterEqual(inspect_fixture(default), 2)
            self.assertEqual(inspect_fixture(compact), 2)

    def test_wrong_machine_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='frank-abi-') as directory:
            path = build(Path(directory))
            data = bytearray(path.read_bytes())
            struct.pack_into('<H', data, 18, 62)
            path.write_bytes(data)
            with self.assertRaises(AssertionError):
                inspect_fixture(path)


if __name__ == '__main__':
    unittest.main(verbosity=2)
