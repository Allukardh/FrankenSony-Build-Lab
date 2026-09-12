#!/usr/bin/env python3
from pathlib import Path
import hashlib, struct, sys

OFFICIAL_SHA256='4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8'
MAIN_VA=0x00F66424
STUB_VA=0x00AA79B0
INVOKE_TELNETD_VA=0x0101C094
MAIN_OFF=0x00F5E424
STUB_OFF=0x00A9F9B0
OLD_CMD=b'/usr/sbin/telnetd &'
# Exactly 19 bytes, matching Sony's original command. The rootfs must contain:
#   /telnetd -> /usr/sbin/telnetd
# Keeping basename "telnetd" is required because this target is a BusyBox
# multicall binary and dispatches the applet from argv[0].
NEW_CMD=b'/telnetd -l/bin/sh&'
PUSH=0xE92D401F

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
    if len(OLD_CMD)!=19 or len(NEW_CMD)!=19:
        raise SystemExit('command length invariant failed')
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

    stub=(struct.pack('<I',PUSH)+
          struct.pack('<I',arm_b(STUB_VA+4,INVOKE_TELNETD_VA,True))+
          struct.pack('<I',arm_b(STUB_VA+8,MAIN_VA+4,False)))
    main_branch=struct.pack('<I',arm_b(MAIN_VA,STUB_VA,False))

    b[STUB_OFF:STUB_OFF+12]=stub
    b[MAIN_OFF:MAIN_OFF+4]=main_branch
    b[cmd_off:cmd_off+19]=NEW_CMD
    if b[cmd_off+19] != 0:
        raise SystemExit('NUL changed unexpectedly')
    Path(dst).write_bytes(b)
    print(f'cmd_off=0x{cmd_off:x}')
    print(f'stub={stub.hex()}')
    print(f'main_branch={main_branch.hex()}')
    print(f'output_sha256={sha256(b)}')

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit(f'usage: {sys.argv[0]} SRC DST')
    main(sys.argv[1],sys.argv[2])
