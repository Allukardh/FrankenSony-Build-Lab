#!/usr/bin/env python3
from pathlib import Path
import struct, hashlib, sys

PITIT_MAGIC = bytes([0x69,0x54,0x49,0x50])*2
PITIT_END = 0x69544950
BIT_MAGIC = struct.pack('<I',0x8530ABCD)*5
BIT_END = 0x8530EFEF
ROOTFS_ID=17
EXPECTED_4_SHA256='31fc6d35a9323ac6bc81e86ee027a3082bff327ed0676db29ed6265bc9edccf4'
EXPECTED_ROOTFS_SHA256='b357ee9df8ff369248f3fb050d51b6cb38c7f1fc2d7e86da91f2ec2fa1b674a1'

def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,o): return struct.unpack_from('<I',b,o)[0]

def parse(src):
    start=len(src)-len(src)//20
    pitit_hits=[]; pos=start
    while True:
        i=src.find(PITIT_MAGIC,pos)
        if i<0: break
        pitit_hits.append(i); pos=i+1
    if len(pitit_hits)!=1: raise ValueError(f'expected one PITIT magic near tail, got {pitit_hits}')
    pitit=pitit_hits[0]
    q=pitit+16
    pit=[]
    for _ in range(32):
        if u32(src,q)==PITIT_END: break
        vals=struct.unpack_from('<IIIIIIII',src,q)
        pit.append((q,vals)); q+=32
    else: raise ValueError('PITIT terminator not found')
    if not pit: raise ValueError('empty PITIT')
    bit_off=pit[0][1][4]
    if src[bit_off:bit_off+20] != BIT_MAGIC: raise ValueError(f'BIT magic mismatch @0x{bit_off:x}')
    q=bit_off+20; bit=[]
    for _ in range(128):
        pid=u32(src,q)
        if pid==BIT_END: break
        vals=struct.unpack_from('<IIIII',src,q)
        bit.append((q,vals)); q+=20
    else: raise ValueError('BIT terminator not found')
    roots=[(o,v) for o,v in bit if v[0]==ROOTFS_ID]
    if len(roots)!=1: raise ValueError(f'rootfs id17 count={len(roots)}')
    return pitit,pit,bit,roots[0]

def xor_u32_prefix(buf, end):
    if end%4: raise ValueError('xor range not u32 aligned')
    x=0
    for o in range(0,end,4): x ^= struct.unpack_from('<I',buf,o)[0]
    return x

def main(src_path,rootfs_path,out_path):
    src=bytearray(Path(src_path).read_bytes()); newrf=Path(rootfs_path).read_bytes()
    if sha(src)!=EXPECTED_4_SHA256: raise SystemExit(f'wrong 4.bin source sha={sha(src)}')
    pitit,pit,bit,(rf_entry_off,rf)=parse(src)
    pid,rf_off,old_size,oitp,binfo=rf
    oldrf=bytes(src[rf_off:rf_off+old_size])
    if sha(oldrf)!=EXPECTED_ROOTFS_SHA256: raise SystemExit(f'embedded rootfs mismatch sha={sha(oldrf)}')
    delta=len(newrf)-old_size
    tail_start=rf_off+old_size
    out=bytearray(src[:rf_off])+newrf+bytearray(src[tail_start:])

    for entry_off, vals in bit:
        pid,b_off,b_size,oitp,binfo=vals
        ne=entry_off+delta
        if pid==ROOTFS_ID:
            struct.pack_into('<I',out,ne+8,len(newrf))
        elif b_off>rf_off:
            struct.pack_into('<I',out,ne+4,b_off+delta)

    npitit=pitit+delta
    q=npitit+16
    count=0
    while True:
        if u32(out,q)==PITIT_END: break
        nand,p_off,p_size,tid,b_off,b_size,pd1,pd2=struct.unpack_from('<IIIIIIII',out,q)
        if p_off <= rf_off or b_off <= rf_off:
            raise ValueError(f'unexpected pre-rootfs PITIT reference p=0x{p_off:x} b=0x{b_off:x}')
        struct.pack_into('<I',out,q+4,p_off+delta)
        struct.pack_into('<I',out,q+16,b_off+delta)
        q+=32;count+=1
        if count>32: raise ValueError('PITIT runaway')

    L=len(out)
    if out[L-16:L-12]!=b'XoRS' or out[L-8:L-4]!=b'SRoX':
        raise ValueError('XOR trailer markers missing')
    chk=xor_u32_prefix(out,L-64)
    struct.pack_into('<I',out,L-12,chk)

    pitit2,pit2,bit2,(rfeo2,rf2)=parse(out)
    assert pitit2==pitit+delta
    assert rf2[1]==rf_off and rf2[2]==len(newrf)
    assert bytes(out[rf_off:rf_off+len(newrf)])==newrf
    assert u32(out,L-12)==xor_u32_prefix(out,L-64)
    Path(out_path).write_bytes(out)
    print(f'rootfs_off=0x{rf_off:x} old={old_size} new={len(newrf)} delta={delta:+d}')
    print(f'pitit: 0x{pitit:x} -> 0x{pitit2:x}; records={len(pit)}')
    print(f'inner_xor=0x{chk:08x}')
    print(f'out_size={len(out)} sha256={sha(out)}')

if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit('usage: repack_mtk_clean.py 4.bin new_rootfs out.bin')
    main(*sys.argv[1:])
