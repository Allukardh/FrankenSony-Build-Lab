#!/usr/bin/env python3
from pathlib import Path
import struct,hashlib,sys
PITIT_MAGIC=bytes([0x69,0x54,0x49,0x50])*2; PITIT_END=0x69544950; BIT_MAGIC=struct.pack('<I',0x8530ABCD)*5; BIT_END=0x8530EFEF; ROOTFS_ID=17
BASE_4_SHA='50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9'; BASE_RF_SHA='fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08'
NEW_RF_SHA='d59996ea49323b9210e3b0429b140c19383839d2efcbba6373626cf65f9edbed'; OUT_4_SHA='cb360802134dfaefaffddf2399675490c64e4eb14e6af08e8f4b83ab212bfc85'
def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def parse(src):
 start=len(src)-len(src)//20; hits=[]; p=start
 while True:
  i=src.find(PITIT_MAGIC,p)
  if i<0: break
  hits.append(i); p=i+1
 if len(hits)!=1: raise ValueError(f'PITIT hits={hits}')
 pit=hits[0]; q=pit+16; pits=[]
 while u32(src,q)!=PITIT_END: pits.append((q,struct.unpack_from('<IIIIIIII',src,q))); q+=32
 bit=pits[0][1][4]
 if src[bit:bit+20]!=BIT_MAGIC: raise ValueError('BIT magic')
 q=bit+20; bits=[]
 while u32(src,q)!=BIT_END: bits.append((q,struct.unpack_from('<IIIII',src,q))); q+=20
 roots=[x for x in bits if x[1][0]==ROOTFS_ID]
 if len(roots)!=1: raise ValueError('root count')
 return pit,pits,bit,bits,roots[0]
def xor32(buf,end):
 x=0
 for o in range(0,end,4): x^=struct.unpack_from('<I',buf,o)[0]
 return x
def main(base4,newrf,outp):
 src=bytearray(Path(base4).read_bytes()); rfnew=Path(newrf).read_bytes()
 if sha(src)!=BASE_4_SHA: raise SystemExit(f'wrong accepted-0259 4.bin {sha(src)}')
 if sha(rfnew)!=NEW_RF_SHA: raise SystemExit(f'wrong final rootfs {sha(rfnew)}')
 pit,pits,bit,bits,(eo,rv)=parse(src); pid,roff,oldsz,oitp,binfo=rv
 oldrf=bytes(src[roff:roff+oldsz])
 if sha(oldrf)!=BASE_RF_SHA: raise SystemExit('wrong embedded accepted-0259 rootfs')
 delta=len(rfnew)-oldsz
 out=bytearray(src[:roff])+rfnew+bytearray(src[roff+oldsz:])
 for boff,vals in bits:
  pid,off,sz,oitp,binfo=vals; nboff=boff+delta
  if pid==ROOTFS_ID: struct.pack_into('<I',out,nboff+8,len(rfnew))
  elif off>roff: struct.pack_into('<I',out,nboff+4,off+delta)
 npit=pit+delta; q=npit+16
 while u32(out,q)!=PITIT_END:
  nand,po,ps,tid,bo,bs,p1,p2=struct.unpack_from('<IIIIIIII',out,q)
  if po<=roff or bo<=roff: raise ValueError('unexpected pre-rootfs PITIT ref')
  struct.pack_into('<I',out,q+4,po+delta); struct.pack_into('<I',out,q+16,bo+delta); q+=32
 L=len(out)
 if out[L-16:L-12]!=b'XoRS' or out[L-8:L-4]!=b'SRoX': raise ValueError('XOR markers')
 chk=xor32(out,L-64); struct.pack_into('<I',out,L-12,chk)
 pit2,pits2,bit2,bits2,(eo2,rv2)=parse(out)
 if rv2[1]!=roff or rv2[2]!=len(rfnew): raise ValueError('rootfs metadata')
 if bytes(out[roff:roff+len(rfnew)])!=rfnew: raise ValueError('embedded rootfs')
 out_hash=sha(out)
 if out_hash!=OUT_4_SHA: raise SystemExit(f'non-canonical final 4.bin sha256={out_hash}')
 Path(outp).write_bytes(out)
 print(f'rootfs_off=0x{roff:x} old={oldsz} new={len(rfnew)} delta={delta:+d}')
 print(f'BIT=0x{bit:x}->0x{bit2:x} PITIT=0x{pit:x}->0x{pit2:x} inner_xor=0x{chk:08x}')
 print(f'4.bin size={len(out)} sha256={out_hash}')
if __name__=='__main__':
 if len(sys.argv)!=4: raise SystemExit('usage: repack_4_0259_to_0260.py accepted_0259_4.bin new_rootfs out_4.bin')
 main(*sys.argv[1:])
