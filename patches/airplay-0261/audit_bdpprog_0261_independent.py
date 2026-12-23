#!/usr/bin/env python3
"""Independent audit of the D-034 bdpprog 0261 patch.

Usage: audit_bdpprog_0261_independent.py accepted_0260_bdpprog patched_bdpprog

Recalculates everything from the two files; does not import the builder.
"""
import hashlib
import struct
import sys
from pathlib import Path

from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM

SRC_SHA = '2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186'
OUT_SHA = '637bc15a27ef0a1eacab721701f626e48ad03d71f9552af0a6602d150a93b328'

PARTY_TABLE = 0x185a2c0
NODE_PTR_FIELD = 0x185a224
NENTRIES = 24

NEW_TABLE = 0x112e600
HANDLER = 0x112e860
NAME_STR = 0x112e8a0
DESC_STR = 0x112e8b8
PBK_PARTY_STOP = 0x5831b4

CMD_NAME = b'party_stop_native\0'
CMD_DESC = b'Stop party mode native (cleanup + HOME)\0'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def off_of(elf, va):
    for s in elf.iter_sections():
        if s['sh_addr'] and s['sh_addr'] <= va < s['sh_addr'] + max(s['sh_size'], 1):
            return s['sh_offset'] + (va - s['sh_addr'])
    raise ValueError(hex(va))


def main(src_path, out_path):
    src = Path(src_path).read_bytes()
    out = Path(out_path).read_bytes()
    fails = []

    if sha(src) != SRC_SHA:
        fails.append('source sha256 mismatch')
    if sha(out) != OUT_SHA:
        fails.append('output sha256 mismatch')
    if len(src) != len(out):
        fails.append('size changed')
    if fails:
        raise SystemExit('FAIL: ' + '; '.join(fails))

    elf = ELFFile(open(out_path, 'rb'))
    o = lambda va: off_of(elf, va)

    # 1. handler decodes to the expected call
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    ins = list(md.disasm(out[o(HANDLER):o(HANDLER) + 16], HANDLER))
    got = [(i.mnemonic, i.op_str) for i in ins]
    want = [('mov', 'r0, #0'), ('bl', '#0x5831b4'), ('mov', 'r0, #0'), ('bx', 'lr')]
    if got != want:
        fails.append(f'handler decode {got}')

    # 2. table: 25 entries, first 24 equal to the accepted source, last is new
    if out[o(NEW_TABLE):o(NEW_TABLE) + NENTRIES * 0x18] != src[o(PARTY_TABLE):o(PARTY_TABLE) + NENTRIES * 0x18]:
        fails.append('copied 24 entries differ from source table')
    last = struct.unpack_from('<IIIIII', out, o(NEW_TABLE) + NENTRIES * 0x18)
    if last != (NAME_STR, 0, HANDLER, 0, DESC_STR, 0):
        fails.append(f'new entry {last}')

    # 3. node pointer
    ptr = struct.unpack_from('<I', out, o(NODE_PTR_FIELD))[0]
    if ptr != NEW_TABLE:
        fails.append(f'node pointer {ptr:#x}')

    # 4. strings
    if out[o(NAME_STR):o(NAME_STR) + len(CMD_NAME)] != CMD_NAME:
        fails.append('name string')
    if out[o(DESC_STR):o(DESC_STR) + len(CMD_DESC)] != CMD_DESC:
        fails.append('desc string')

    # 5. the byte diff must be confined to the expected windows
    allowed = [(o(NEW_TABLE), o(NEW_TABLE) + NENTRIES * 0x18 + 0x18),
               (o(HANDLER), o(HANDLER) + 16),
               (o(NAME_STR), o(NAME_STR) + len(CMD_NAME)),
               (o(DESC_STR), o(DESC_STR) + len(CMD_DESC)),
               (o(NODE_PTR_FIELD), o(NODE_PTR_FIELD) + 4)]
    for i in range(len(src)):
        if src[i] != out[i]:
            if not any(a <= i < b for a, b in allowed):
                fails.append(f'unexpected change at file offset {i:#x}')
                break

    if fails:
        raise SystemExit('FAIL: ' + '; '.join(fails))
    print('PASS: D-034 bdpprog 0261 patch audit')
    print('  sha256', sha(out))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: audit_bdpprog_0261_independent.py accepted_0260_bdpprog patched_bdpprog')
    main(*sys.argv[1:])
