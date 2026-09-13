#!/usr/bin/env python3
from pathlib import Path
import hashlib, struct, sys

OFFICIAL_SHA256='4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8'
R4_SHA256='f3d19cee5a36c4a43e594d152baccdda007c0d0345d7344ceb021c41a88a4bfc'
MAIN_VA=0x00F66424
STUB_VA=0x00AA79B0
INVOKE_TELNETD_VA=0x0101C094
MAIN_OFF=0x00F5E424
STUB_OFF=0x00A9F9B0
OLD_CMD=b'/usr/sbin/telnetd &'
# The historical 0259/0260 command physically proven on Frank was:
#   /usr/sbin/telnetd -l /bin/sh &
# but it was longer than Sony's 19-byte string slot and overwrote the beginning
# of the adjacent diagnostic string "telnetd invoked ok". The clean baseline
# keeps the proven telnetd argv while avoiding that collateral overwrite by
# launching a tiny wrapper from inside the original 19-byte slot.
NEW_CMD=b'/bin/franktel &'
WRAPPER=b'#!/bin/sh\nexec /usr/sbin/telnetd -l /bin/sh\n'
PUSH=0xE92D401F

# r4 serial-noise correction. Runtime probing on the physically accepted r3
# proved b_s_key_debug == 0 while the repeated serial avalanche persisted.
# Static reverse traced the actual lines to two unconditional c_dbg_stmt calls
# inside pb_normal_view_key_ui(). Their return values are unused. Replace only
# those BL instructions with ARM NOP; do not globally disable Sony diagnostics.
KEYUI_DBG1_OFF=0x005B3B40
KEYUI_DBG2_OFF=0x005B3B7C
KEYUI_DBG1_OLD=bytes.fromhex('44f826eb')
KEYUI_DBG2_OLD=bytes.fromhex('35f826eb')
ARM_NOP=bytes.fromhex('0000a0e1')

def arm_b(src,target,link=False):
    delta=target-(src+8)
    if delta%4: raise ValueError('unaligned branch')
    imm=(delta>>2)&0x00FFFFFF
    return (0xEB000000 if link else 0xEA000000)|imm

def sha256(b): return hashlib.sha256(b).hexdigest()

def main(src,dst):
    b=bytearray(Path(src).read_bytes())
    if sha256(b)!=OFFICIAL_SHA256:
        raise SystemExit(f'wrong source sha256={sha256(b)}')
    if bytes(b[STUB_OFF:STUB_OFF+12]) != b'\x00'*12:
        raise SystemExit('stub cave preimage mismatch')
    if bytes(b[MAIN_OFF:MAIN_OFF+4]) != struct.pack('<I',PUSH):
        raise SystemExit('main preimage mismatch')
    if bytes(b[KEYUI_DBG1_OFF:KEYUI_DBG1_OFF+4]) != KEYUI_DBG1_OLD:
        raise SystemExit('key-ui dbg1 preimage mismatch')
    if bytes(b[KEYUI_DBG2_OFF:KEYUI_DBG2_OFF+4]) != KEYUI_DBG2_OLD:
        raise SystemExit('key-ui dbg2 preimage mismatch')
    if len(OLD_CMD)!=19 or len(NEW_CMD)>19:
        raise SystemExit('command slot invariant failed')
    hits=[]; pos=0
    while True:
        i=b.find(OLD_CMD,pos)
        if i<0: break
        hits.append(i); pos=i+1
    if len(hits)!=1:
        raise SystemExit(f'expected one telnet command, found {hits}')
    cmd_off=hits[0]
    if b[cmd_off+19] != 0:
        raise SystemExit('expected NUL immediately after command')
    next_string=bytes(b[cmd_off+20:cmd_off+39])
    if next_string != b'telnetd invoked ok\x00':
        raise SystemExit(f'adjacent log preimage mismatch: {next_string!r}')

    stub=(struct.pack('<I',PUSH)+
          struct.pack('<I',arm_b(STUB_VA+4,INVOKE_TELNETD_VA,True))+
          struct.pack('<I',arm_b(STUB_VA+8,MAIN_VA+4,False)))
    main_branch=struct.pack('<I',arm_b(MAIN_VA,STUB_VA,False))

    b[STUB_OFF:STUB_OFF+12]=stub
    b[MAIN_OFF:MAIN_OFF+4]=main_branch
    # Mutate only Sony's existing 19-byte command allocation. Zero-fill the
    # unused bytes; do not touch the following NUL or diagnostic string.
    b[cmd_off:cmd_off+19]=NEW_CMD+b'\x00'*(19-len(NEW_CMD))
    if b[cmd_off+19] != 0:
        raise SystemExit('terminating NUL changed unexpectedly')
    if bytes(b[cmd_off+20:cmd_off+39]) != next_string:
        raise SystemExit('adjacent log string changed unexpectedly')

    # Quiet only the two proven stray UI debug prints.
    b[KEYUI_DBG1_OFF:KEYUI_DBG1_OFF+4]=ARM_NOP
    b[KEYUI_DBG2_OFF:KEYUI_DBG2_OFF+4]=ARM_NOP

    out_sha=sha256(b)
    if out_sha != R4_SHA256:
        raise SystemExit(f'unexpected r4 output sha256={out_sha}')
    Path(dst).write_bytes(b)
    print(f'cmd_off=0x{cmd_off:x}')
    print(f'stub={stub.hex()}')
    print(f'main_branch={main_branch.hex()}')
    print(f'wrapper_path={NEW_CMD!r}')
    print(f'wrapper_exact={WRAPPER!r}')
    print(f'keyui_dbg1_off=0x{KEYUI_DBG1_OFF:x} -> {ARM_NOP.hex()}')
    print(f'keyui_dbg2_off=0x{KEYUI_DBG2_OFF:x} -> {ARM_NOP.hex()}')
    print(f'output_sha256={out_sha}')

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit(f'usage: {sys.argv[0]} SRC DST')
    main(sys.argv[1],sys.argv[2])
