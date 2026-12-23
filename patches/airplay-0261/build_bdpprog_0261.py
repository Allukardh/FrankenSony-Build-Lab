#!/usr/bin/env python3
"""D-034 — add the `party_stop_native` CLI command to the 0261 bdpprog.

Input  : accepted M16.R.0260 bdpprog  (sha256 2ce4ba87…)
Output : patched bdpprog                (sha256 637bc15a…)

What it does (all static, all checked against the exact accepted image):
  1. relocates the `playback -> party` command table (24 entries) into a
     zero gap of .rodata, appending the new entry;
  2. writes the handler (mov r0,#0 ; bl pbk_party_stop ; mov r0,#0 ; bx lr);
  3. writes the name/description strings;
  4. repoints the `party` node of the playback tree to the relocated table.

The `psesony -> party` tree is NOT touched (decision: start with the
documented playback tree only).
"""
import hashlib
import struct
import sys
from pathlib import Path

from elftools.elf.elffile import ELFFile

SRC_SHA = '2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186'
OUT_SHA = '637bc15a27ef0a1eacab721701f626e48ad03d71f9552af0a6602d150a93b328'

PARTY_TABLE = 0x185a2c0          # playback -> party subtable, 24 entries
PARTY_NODE_PTR_FIELD = 0x185a224  # word in the `party` node holding the pointer
NENTRIES = 24

NEW_TABLE = 0x112e600            # inside the .rodata zero gap (R-X PT_LOAD)
HANDLER = 0x112e860
NAME_STR = 0x112e8a0
DESC_STR = 0x112e8b8

CMD_NAME = b'party_stop_native\0'
CMD_DESC = b'Stop party mode native (cleanup + HOME)\0'

PBK_PARTY_STOP = 0x5831b4


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main(src, dst):
    raw = bytearray(Path(src).read_bytes())
    if sha(raw) != SRC_SHA:
        raise SystemExit(f'source bdpprog sha256={sha(raw)} != {SRC_SHA}')

    elf = ELFFile(open(src, 'rb'))

    def va2off(va):
        for s in elf.iter_sections():
            if s['sh_addr'] and s['sh_addr'] <= va < s['sh_addr'] + max(s['sh_size'], 1):
                return s['sh_offset'] + (va - s['sh_addr'])
        raise ValueError(hex(va))

    def rd(va, n):
        return bytes(raw[va2off(va):va2off(va) + n])

    def wr(va, data):
        o = va2off(va)
        raw[o:o + len(data)] = data

    # pre-image checks
    if struct.unpack('<I', rd(PARTY_NODE_PTR_FIELD, 4))[0] != PARTY_TABLE:
        raise SystemExit('party node pointer pre-image mismatch')
    for va, n in ((NEW_TABLE, NENTRIES * 0x18), (HANDLER, 16),
                  (NAME_STR, len(CMD_NAME)), (DESC_STR, len(CMD_DESC))):
        if any(rd(va, n)):
            raise SystemExit(f'window not empty at {va:#x}')

    # 1. copy table + append entry 25
    tbl = rd(PARTY_TABLE, NENTRIES * 0x18)
    wr(NEW_TABLE, tbl)

    # 2. handler
    imm = (PBK_PARTY_STOP - (HANDLER + 8 + 4)) // 4
    code = struct.pack('<IIII', 0xE3A00000, 0xEB000000 | (imm & 0xFFFFFF),
                       0xE3A00000, 0xE12FFF1E)
    wr(HANDLER, code)

    # 3. strings
    wr(NAME_STR, CMD_NAME)
    wr(DESC_STR, CMD_DESC)

    # 4. new entry
    wr(NEW_TABLE + NENTRIES * 0x18,
       struct.pack('<IIIIII', NAME_STR, 0, HANDLER, 0, DESC_STR, 0))

    # 5. repoint the node
    wr(PARTY_NODE_PTR_FIELD, struct.pack('<I', NEW_TABLE))

    got = sha(raw)
    if got != OUT_SHA:
        raise SystemExit(f'output sha256={got} != expected {OUT_SHA}')
    Path(dst).write_bytes(bytes(raw))
    print(f'bdpprog 0261 draft size={len(raw)} sha256={got}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: build_bdpprog_0261.py accepted_0260_bdpprog out_bdpprog')
    main(*sys.argv[1:])
