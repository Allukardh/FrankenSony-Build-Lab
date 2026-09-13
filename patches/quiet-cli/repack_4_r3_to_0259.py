#!/usr/bin/env python3
from pathlib import Path
import struct, hashlib, sys
PITIT_MAGIC=bytes([0x69,0x54,0x49,0x50])*2
PITIT_END=0x69544950
BIT_MAGIC=struct.pack('<I',0x8530ABCD)*5
BIT_END=0x8530EFEF
ROOTFS_ID=17
EXPECTED_4_SHA='06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53'
EXPECTED_RF_SHA='446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b'
def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def parse(src):
    start=len(src)-len(src)//20
    hits=[]; p=start
    while True:
        i=src.find(PITIT_MAGIC,p)
        if i<0: break
        hits.append(i); p=i+1
    if len(hits)!=1: raise ValueError(f'PITIT hits={hits}')
    pitit=hits[0]; q=pitit+16; pit=[]
    for _ in range(64):
        if u32(src,q)==PITIT_END: break
        vals=struct.unpack_from('<IIIIIIII',src,q); pit.append((q,vals)); q+=32
    else: raise ValueError('PITIT terminator missing')
    bit_off=pit[0][1][4]
    if src[bit_off:bit_off+20]!=BIT_MAGIC: raise ValueError('BIT magic mismatch')
    q=bit_off+20; bit=[]
    for _ in range(256):
        if u32(src,q)==BIT_END: break
        vals=struct.unpack_from('<IIIII',src,q); bit.append((q,vals)); q+=20
    else: raise ValueError('BIT terminator missing')
    roots=[(o,v) for o,v in bit if v[0]==ROOTFS_ID]
    if len(roots)!=1: raise ValueError(f'root count={len(roots)}')
    return pitit,pit,bit,roots[0]
def xor_u32_prefix(buf,end):
    if end%4: raise ValueError('unaligned xor range')
    x=0
    for o in range(0,end,4): x ^= struct.unpack_from('<I',buf,o)[0]
    return x

def main(src_path,rf_path,out_path):
    src=bytearray(Path(src_path).read_bytes()); newrf=Path(rf_path).read_bytes()
    if sha(src)!=EXPECTED_4_SHA: raise ValueError(f'wrong R3 4 sha {sha(src)}')
    pitit,pit,bit,(entry_off,rf)=parse(src)
    pid,rf_off,old_size,oitp,binfo=rf
    oldrf=bytes(src[rf_off:rf_off+old_size])
    if sha(oldrf)!=EXPECTED_RF_SHA: raise ValueError(f'wrong R3 rootfs sha {sha(oldrf)}')
    delta=len(newrf)-old_size
    out=bytearray(src[:rf_off])+newrf+bytearray(src[rf_off+old_size:])
    for boff,vals in bit:
        pid,b_off,b_size,oitp,binfo=vals
        nboff=boff+delta
        if pid==ROOTFS_ID:
            struct.pack_into('<I',out,nboff+8,len(newrf))
        elif b_off>rf_off:
            struct.pack_into('<I',out,nboff+4,b_off+delta)
    npitit=pitit+delta
    q=npitit+16; n=0
    while u32(out,q)!=PITIT_END:
        nand,p_off,p_size,tid,b_off,b_size,pd1,pd2=struct.unpack_from('<IIIIIIII',out,q)
        if p_off<=rf_off or b_off<=rf_off: raise ValueError('unexpected pre-rootfs PITIT ref')
        struct.pack_into('<I',out,q+4,p_off+delta)
        struct.pack_into('<I',out,q+16,b_off+delta)
        q+=32; n+=1
        if n>64: raise ValueError('PITIT runaway')
    L=len(out)
    if out[L-16:L-12]!=b'XoRS' or out[L-8:L-4]!=b'SRoX': raise ValueError('XOR markers missing')
    chk=xor_u32_prefix(out,L-64)
    struct.pack_into('<I',out,L-12,chk)
    pitit2,pit2,bit2,(e2,rf2)=parse(out)
    assert pitit2==npitit and rf2[1]==rf_off and rf2[2]==len(newrf)
    assert bytes(out[rf_off:rf_off+len(newrf)])==newrf
    assert u32(out,L-12)==xor_u32_prefix(out,L-64)
    Path(out_path).write_bytes(out)
    print(f'rootfs_off=0x{rf_off:x} old={old_size} new={len(newrf)} delta={delta:+d}')
    print(f'pitit=0x{pitit:x}->0x{pitit2:x}')
    print(f'inner_xor=0x{chk:08x}')
    print(f'out_size={len(out)} sha256={sha(out)}')
if __name__=='__main__': main(*sys.argv[1:])
