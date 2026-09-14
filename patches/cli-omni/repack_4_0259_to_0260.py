#!/usr/bin/env python3
from pathlib import Path
import hashlib,struct,sys
BASE_4_SHA='50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9'
BASE_RF_SHA='fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08'
NEW_RF_SHA='5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755'
PITIT_MAGIC=bytes([0x69,0x54,0x49,0x50])*2; PITIT_END=0x69544950; BIT_END=0x8530EFEF
def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def parse(four):
 start=len(four)-len(four)//20; pit=four.find(PITIT_MAGIC,start); assert pit>=0
 q=pit+16; pits=[]
 while u32(four,q)!=PITIT_END: pits.append((q,struct.unpack_from('<IIIIIIII',four,q))); q+=32
 bit=pits[0][1][4]; q=bit+20; bits=[]
 while u32(four,q)!=BIT_END: bits.append((q,struct.unpack_from('<IIIII',four,q))); q+=20
 return pit,pits,bit,bits
def part(four,pid):
 _,_,_,bits=parse(four); xs=[v for _,v in bits if v[0]==pid]; assert len(xs)==1; _,o,s,_,_=xs[0]; return o,s,four[o:o+s]
def xor32(buf,end):
 x=0
 for o in range(0,end,4): x ^= u32(buf,o)
 return x
def main(base4,newrf,out):
 b=bytearray(Path(base4).read_bytes()); rf=Path(newrf).read_bytes(); assert sha(b)==BASE_4_SHA; assert sha(rf)==NEW_RF_SHA
 ro,rs,old=part(b,17); assert sha(old)==BASE_RF_SHA and len(rf)==rs
 pit0,pits0,bit0,bits0=parse(b)
 b[ro:ro+rs]=rf
 L=len(b); assert b[L-16:L-12]==b'XoRS' and b[L-8:L-4]==b'SRoX'
 chk=xor32(b,L-64); struct.pack_into('<I',b,L-12,chk)
 pit1,pits1,bit1,bits1=parse(b); assert (pit0,pits0,bit0,bits0)==(pit1,pits1,bit1,bits1)
 out_hash=sha(b); expected='bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53'
 if out_hash!=expected: raise SystemExit(f'non-canonical corrected 4.bin sha256={out_hash}')
 Path(out).write_bytes(b); print('size',len(b),'rootfs_off',hex(ro),'inner_xor',hex(chk),'sha256',out_hash)
if __name__=='__main__':
 if len(sys.argv)!=4: raise SystemExit('usage: repack_4_0259_to_0260.py accepted_0259_4.bin corrected_rootfs out_4.bin')
 main(*sys.argv[1:])
