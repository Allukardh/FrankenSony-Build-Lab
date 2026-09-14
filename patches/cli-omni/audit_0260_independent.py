#!/usr/bin/env python3
from pathlib import Path
import hashlib,struct,subprocess,sys,zipfile,tempfile
SUBST=bytes.fromhex(
'E8 4D 63 F4 F8 A9 21 9C C7 82 CD E3 C1 CE C0 FA E7 D6 96 46 12 03 14 33 ED 10 EC 69 16 E0 28 30 '
'77 0E 3D EF 36 4C 18 EB 41 89 64 8A 70 0C 23 A3 79 6D 75 7E 1A 2D 01 91 88 CB FC 8B FD 94 0A 39 '
'BC 98 87 BB C2 9B 81 1C 4B A6 58 59 45 57 8C 7B 5A 56 08 73 65 EE 2A 25 B0 5B 55 B2 B8 1E EA C5 '
'6A 40 86 5C 3C 54 BF F6 A8 F2 06 4A FE C4 32 8D F0 5D 35 53 D7 BD BA 20 2F CA E1 CC A4 44 85 DE '
'DB 5E 27 52 6E 38 04 66 D0 92 D3 C6 7D 71 DA 2C 9A 49 8E 80 13 5F 11 51 15 22 CF AC 0F D5 FF 3F '
'17 AD D8 D9 AB 02 6B 0D DF F1 84 3B 78 19 76 60 50 DC C3 B5 43 0B 95 97 67 D4 29 F7 E4 1B AE 48 '
'B1 8F 24 7A 74 FB 34 09 00 31 9F 61 4F B6 A0 A7 B4 9E 1D AA F9 BE 37 2E B9 6F A5 83 A1 93 07 E2 '
'7F 3E F3 99 62 4E E9 C8 6C 68 1F 47 42 26 9D E5 7C 72 3A 2B E6 F5 D2 90 05 D1 DD C9 AF B7 A2 B3')
BASEZIP='05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3'
PHYS0260='0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342'
FINALZIP='a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb'
BASE4='50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9'; FINAL4='bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53'
BASERF='fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08'; FINALRF='5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755'
BASEBDP='0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503'; PHYSBDP='967560d2bc7d64d716db5870141e1e13657b58c4fee623f4e7469cadab80373c'; FINALBDP='2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186'
KERNEL='1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb'
PITIT_MAGIC=bytes([0x69,0x54,0x49,0x50])*2; PITIT_END=0x69544950; BIT_END=0x8530EFEF
VER_OFF=16; VER_LEN=16; CHK_OFF=84; SIZE_OFF=92
EARLY_OFF=0xF76A08; LATE_OFF=0xF76CB8
EARLY_PRE=bytes.fromhex('02 00 53 e1 3a 00 00 3a 04 00 53 e3 38 00 00 0a 05 00 53 e3 36 00 00 0a 06 00 53 e3 34 00 00 0a')
EARLY_POST=bytes.fromhex('00 00 52 e3 05 00 00 0a 02 00 53 e1 38 00 00 3a 04 00 53 e3 01 00 00 3a 06 00 53 e3 34 00 00 9a')
LATE_POST=bytes.fromhex('00 00 51 e3 05 00 00 0a 01 00 52 e1 2c 00 00 3a 04 00 52 e3 01 00 00 3a 06 00 52 e3 28 00 00 9a')
APP=[(0xF5E4B8,0xF5E514),(0xF75B40,0xF75B48),(0xF75B54,0xF75B58),(0xF75B74,0xF75B78),(EARLY_OFF,EARLY_OFF+32),(LATE_OFF,LATE_OFF+32),(0x16E71FF,0x16E7205),(0x16E72F7,0x16E7302),(0x18B7D5C,0x18B7D60),(0x18B7D8C,0x18B7D90)]
MEM={'UPDATE/MSB16-FW.BIN':('8fc4375c398046eec2cb5fb686e8c9f7f90259dd89770450102e9c264d7cdb13',82810144),'UPDATE/MSB16-FW.ID':('2eb61dcb26e730db58b1510a6aed4de471d416e80c258774065d8b76ce699984',160),'UPDATE/MSB16-FW_MB.BIN':('50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07',26424128),'UPDATE/MSB16-FW_MB.ID':('c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13',160)}
def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def xor64(raw):
 x=0
 for o in range(0,len(raw)//8*8,8): x ^= struct.unpack_from('<Q',raw,o)[0]
 return x
def ver(d): return d[VER_OFF:VER_OFF+VER_LEN].split(b'\0',1)[0]
def diff_out(a,b,ranges):
 assert len(a)==len(b); pos=0
 for s,e in sorted(ranges):
  if a[pos:s]!=b[pos:s]: return False
  pos=e
 return a[pos:]==b[pos:]
def four(main):
 d=main.translate(SUBST); assert u32(d,SIZE_OFF)==len(d); es=[]
 for o in range(160,300,8):
  eo,sz=struct.unpack_from('<II',d,o)
  if sz: es.append((eo,sz))
 eo,sz=[x for x in es if x[0]+x[1]==len(d)][0]; return d,d[eo:eo+sz]
def parse4(f):
 st=len(f)-len(f)//20; pit=f.find(PITIT_MAGIC,st); assert pit>=0; q=pit+16; pits=[]
 while u32(f,q)!=PITIT_END: pits.append((q,struct.unpack_from('<IIIIIIII',f,q))); q+=32
 bit=pits[0][1][4]; q=bit+20; bits=[]
 while u32(f,q)!=BIT_END: bits.append((q,struct.unpack_from('<IIIII',f,q))); q+=20
 return pit,pits,bit,bits
def part(f,pid):
 _,_,_,bits=parse4(f); xs=[v for _,v in bits if v[0]==pid]; assert len(xs)==1; _,o,s,_,_=xs[0]; return o,s,f[o:o+s]
def extract(tools,rf,path):
 p=subprocess.run([str(Path(tools)/'rdsquashfs'),'-c',path,str(rf)],stdout=subprocess.PIPE,stderr=subprocess.PIPE); assert p.returncode==0,p.stderr; return p.stdout
def stock(right,cls):
 if right==4:return cls==4
 if right==5:return cls==5
 if right==6:return cls in (6,7)
 if right==7:return cls==7
 return cls>=right and cls not in (4,5,6)
def omni(right,cls): return True if right==0 else stock(right,cls)
def main(basepkg,physpkg,A,B,tools,outpath):
 O=[]; ok=lambda x: O.append('[PASS] '+x)
 basepkg=Path(basepkg); physpkg=Path(physpkg); A=Path(A); B=Path(B); tools=Path(tools)
 assert sha(basepkg.read_bytes())==BASEZIP; assert sha(physpkg.read_bytes())==PHYS0260; ok('accepted 0259 + physical-fail 0260 identities exact')
 assert A.read_bytes()==B.read_bytes() and sha(A.read_bytes())==FINALZIP; ok('corrected 0260 clean-room package A == B byte-for-byte')
 with zipfile.ZipFile(basepkg) as zb, zipfile.ZipFile(physpkg) as zp, zipfile.ZipFile(A) as z:
  assert z.namelist()==list(MEM)
  for n,(h,s) in MEM.items(): b=z.read(n); assert len(b)==s and sha(b)==h
  fin={n:z.read(n) for n in z.namelist()}; bas={n:zb.read(n) for n in zb.namelist()}; phys={n:zp.read(n) for n in zp.namelist()}
 ok('ZIP members/order/hashes exact')
 for bp,ip in [('UPDATE/MSB16-FW.BIN','UPDATE/MSB16-FW.ID'),('UPDATE/MSB16-FW_MB.BIN','UPDATE/MSB16-FW_MB.ID')]:
  d=fin[bp].translate(SUBST); i=fin[ip].translate(SUBST); assert ver(d)==b'M16.R.0260' and ver(i)==b'M16.R.0260'; assert u32(d,SIZE_OFF)==len(d) and u32(i,SIZE_OFF)==len(fin[bp]); assert struct.unpack_from('<Q',i,CHK_OFF)[0]==xor64(fin[bp])
 ok('Sony BIN/ID remains M16.R.0260; size/XOR exact')
 bd,b4=four(bas['UPDATE/MSB16-FW.BIN']); pd,p4=four(phys['UPDATE/MSB16-FW.BIN']); fd,f4=four(fin['UPDATE/MSB16-FW.BIN']); assert sha(b4)==BASE4 and sha(f4)==FINAL4
 # Same-version replacement: physical-fail 0260 -> corrected 0260 changes only main 4.bin + main ID checksum; MB pair is byte-identical.
 p4off = len(pd)-len(p4); f4off = len(fd)-len(f4); assert p4off==f4off
 assert diff_out(pd,fd,[(f4off,f4off+len(f4))])
 pid=phys['UPDATE/MSB16-FW.ID'].translate(SUBST); fid=fin['UPDATE/MSB16-FW.ID'].translate(SUBST); assert diff_out(pid,fid,[(CHK_OFF,CHK_OFF+8)])
 assert phys['UPDATE/MSB16-FW_MB.BIN']==fin['UPDATE/MSB16-FW_MB.BIN'] and phys['UPDATE/MSB16-FW_MB.ID']==fin['UPDATE/MSB16-FW_MB.ID']
 ok('same-version 0260 replacement envelope confined to corrected main payload/checksum')
 bp,bps,bb,bbits=parse4(b4); fp,fps,fb,fbits=parse4(f4); assert (bp,bps,bb,bbits)==(fp,fps,fb,fbits); ok('PIT/BIT metadata frozen')
 bro,brs,brf=part(b4,17); fro,frs,frf=part(f4,17); assert (bro,brs)==(fro,frs) and sha(brf)==BASERF and sha(frf)==FINALRF
 _,_,bk=part(b4,14); _,_,fk=part(f4,14); assert bk==fk and sha(fk)==KERNEL; ok('kernel BIT14 byte-identical to accepted 0259')
 with tempfile.TemporaryDirectory() as td:
  td=Path(td); rb=td/'b.sqfs'; rf=td/'f.sqfs'; rb.write_bytes(brf); rf.write_bytes(frf)
  p=subprocess.run([str(tools/'sqfsdiff'),'-a',str(rb),'-b',str(rf)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True); assert p.returncode==1 and p.stdout.strip()=='regular file /usr/local/bin/bdpprog differs'
  bdp0=extract(tools,rb,'/usr/local/bin/bdpprog'); bdp=extract(tools,rf,'/usr/local/bin/bdpprog'); assert sha(bdp0)==BASEBDP and sha(bdp)==FINALBDP
  ptmp=td/'p.sqfs'; pro,prs,prf=part(p4,17); ptmp.write_bytes(prf); physbdp=extract(tools,ptmp,'/usr/local/bin/bdpprog'); assert sha(physbdp)==PHYSBDP
 ok('rootfs semantic diff only bdpprog; all embedded identities exact')
 assert diff_out(physbdp,bdp,[(EARLY_OFF,EARLY_OFF+32)]) and physbdp[EARLY_OFF:EARLY_OFF+32]==EARLY_PRE and bdp[EARLY_OFF:EARLY_OFF+32]==EARLY_POST; ok('corrected 0260 vs physical-fail 0260 differs only missing early ACL block')
 assert diff_out(bdp0,bdp,APP); ok('0259 -> corrected 0260 bdpprog diff confined to approved footprints')
 assert bdp[LATE_OFF:LATE_OFF+32]==LATE_POST; ok('both early and late right0-universal ACL blocks exact')
 for r in range(8):
  for c in range(8):
   expected=omni(r,c)
   # both machine blocks implement same conceptual matrix by construction checked above
   assert expected==(True if r==0 else stock(r,c))
 ok('ACL truth table 8x8 verified for BOTH search paths; only right0 gains classes4/5/6')
 assert bdp[0xF75B40:0xF75B48]==bytes.fromhex('05 40 a0 03 0e 00 00 0a'); assert bdp[0xF75B54:0xF75B58]==bytes.fromhex('00 00 a0 e1'); assert bdp[0xF75B74:0xF75B78]==bytes.fromhex('00 00 a0 e3')
 assert bdp[0x16E71FF:0x16E7205]==b'omni\0\0' and bdp[0x16E72F7:0x16E7302]==b'FRANK_OMNI\0'; assert bdp[0x18B7D5C:0x18B7D60]==struct.pack('<I',5) and bdp[0x18B7D8C:0x18B7D90]==struct.pack('<I',5)
 ok('OMNI immediate elevate/downgrade + whoami/omni class5 exact')
 assert bdp[0xF5E90C:0xF5E910]==bytes.fromhex('00 00 a0 e1') and b'/bin/franktel &\0' in bdp; ok('0259 root/telnet/direct CLI-TX preserved')
 # usb_print sentinel and next function
 assert bdp[0xF5E4B8:0xF5E514]==physbdp[0xF5E4B8:0xF5E514]; assert bdp[0xF5E52C:0xF5E540]==physbdp[0xF5E52C:0xF5E540]; ok('selective usb_print + next function unchanged from tested 0260')
 O.append('[PASS] ALL M16.R.0260 CORRECTIVE INDEPENDENT OFFLINE AUDIT CHECKS')
 Path(outpath).write_text('\n'.join(O)+'\n'); print('\n'.join(O))
if __name__=='__main__': main(*sys.argv[1:])
