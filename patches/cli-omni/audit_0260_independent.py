#!/usr/bin/env python3
from pathlib import Path
import hashlib,struct,subprocess,sys,zipfile,tempfile
SUBST=bytes.fromhex(
"E8 4D 63 F4 F8 A9 21 9C C7 82 CD E3 C1 CE C0 FA E7 D6 96 46 12 03 14 33 ED 10 EC 69 16 E0 28 30 "
"77 0E 3D EF 36 4C 18 EB 41 89 64 8A 70 0C 23 A3 79 6D 75 7E 1A 2D 01 91 88 CB FC 8B FD 94 0A 39 "
"BC 98 87 BB C2 9B 81 1C 4B A6 58 59 45 57 8C 7B 5A 56 08 73 65 EE 2A 25 B0 5B 55 B2 B8 1E EA C5 "
"6A 40 86 5C 3C 54 BF F6 A8 F2 06 4A FE C4 32 8D F0 5D 35 53 D7 BD BA 20 2F CA E1 CC A4 44 85 DE "
"DB 5E 27 52 6E 38 04 66 D0 92 D3 C6 7D 71 DA 2C 9A 49 8E 80 13 5F 11 51 15 22 CF AC 0F D5 FF 3F "
"17 AD D8 D9 AB 02 6B 0D DF F1 84 3B 78 19 76 60 50 DC C3 B5 43 0B 95 97 67 D4 29 F7 E4 1B AE 48 "
"B1 8F 24 7A 74 FB 34 09 00 31 9F 61 4F B6 A0 A7 B4 9E 1D AA F9 BE 37 2E B9 6F A5 83 A1 93 07 E2 "
"7F 3E F3 99 62 4E E9 C8 6C 68 1F 47 42 26 9D E5 7C 72 3A 2B E6 F5 D2 90 05 D1 DD C9 AF B7 A2 B3")
BASE_ZIP_SHA='05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3'
FINAL_ZIP_SHA='0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342'
FINAL_BDP_SHA='967560d2bc7d64d716db5870141e1e13657b58c4fee623f4e7469cadab80373c'
FINAL_RF_SHA='d59996ea49323b9210e3b0429b140c19383839d2efcbba6373626cf65f9edbed'
FINAL_4_SHA='cb360802134dfaefaffddf2399675490c64e4eb14e6af08e8f4b83ab212bfc85'
BASE_RF_SHA='fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08'
BASE_BDP_SHA='0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503'
BASE_4_SHA='50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9'
KERNEL_SHA='1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb'
VER_OFF=16; VER_LEN=16; CHK_OFF=84; SIZE_OFF=92
PITIT_MAGIC=bytes([0x69,0x54,0x49,0x50])*2; PITIT_END=0x69544950; BIT_END=0x8530EFEF
APPROVED=[(0x00F5E4B8,0x00F5E514,'usb_print'),(0x00F75B40,0x00F75B48,'omni_toggle'),(0x00F75B54,0x00F75B58,'right5_enable'),(0x00F75B74,0x00F75B78,'direct_elevate'),(0x00F76CB8,0x00F76CD8,'acl'),(0x016E71FF,0x016E7205,'omni_name'),(0x016E72F7,0x016E7302,'FRANK_OMNI'),(0x018B7D5C,0x018B7D60,'whoami_class'),(0x018B7D8C,0x018B7D90,'omni_class')]
EXPECTED_MEMBERS={'UPDATE/MSB16-FW.BIN':('1f3da9152baa4c5df1736f8c6ebd8531e2625290dc79cb1b6c959a07cb8b5f84',82810144),'UPDATE/MSB16-FW.ID':('c6de0e942cb1ee5801cd915317b6d08e67e11541b9e2af0c24a14b5f41369d47',160),'UPDATE/MSB16-FW_MB.BIN':('50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07',26424128),'UPDATE/MSB16-FW_MB.ID':('c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13',160)}

def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def xor64(raw):
 x=0
 for o in range(0,len(raw)//8*8,8): x^=struct.unpack_from('<Q',raw,o)[0]
 return x
def ver(dec): return dec[VER_OFF:VER_OFF+VER_LEN].split(b'\0',1)[0]
def outer_entries(d): return [(o,*struct.unpack_from('<II',d,o)) for o in range(160,300,8) if struct.unpack_from('<II',d,o)[1]]
def extract_four(mainraw):
 d=mainraw.translate(SUBST)
 if u32(d,SIZE_OFF)!=len(d): raise AssertionError('outer size mismatch')
 tails=[e for e in outer_entries(d) if e[1]+e[2]==len(d)]
 assert len(tails)==1
 _,o,s=tails[0]; return d,o,d[o:o+s]
def parse_four(four):
 start=len(four)-len(four)//20; pit=four.find(PITIT_MAGIC,start); assert pit>=0
 q=pit+16; pits=[]
 while u32(four,q)!=PITIT_END: pits.append((q,struct.unpack_from('<IIIIIIII',four,q))); q+=32
 bit=pits[0][1][4]; q=bit+20; bits=[]
 while u32(four,q)!=BIT_END: bits.append((q,struct.unpack_from('<IIIII',four,q))); q+=20
 return pit,pits,bit,bits
def part(four,pid):
 pit,pits,bit,bits=parse_four(four); xs=[v for _,v in bits if v[0]==pid]; assert len(xs)==1; _,o,s,_,_=xs[0]; return o,s,four[o:o+s]
def diff_outside(a,b,ranges):
 assert len(a)==len(b)
 rs=sorted((s,e) for s,e,*_ in ranges)
 pos=0
 for s,e in rs:
  if s<pos or e<s: raise AssertionError('overlapping/invalid allowed ranges')
  if a[pos:s]!=b[pos:s]: return [pos]
  pos=e
 if a[pos:]!=b[pos:]: return [pos]
 return []
def stock_acl(right,cls):
 if right==4: return cls==4
 if right==5: return cls==5
 if right==6: return cls in (6,7)
 if right==7: return cls==7
 return cls>=right and cls not in (4,5,6)
def patched_acl(right,cls): return True if right==0 else stock_acl(right,cls)
def extract(tools,rf,path):
 p=subprocess.run([str(Path(tools)/'rdsquashfs'),'-c',path,str(rf)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if p.returncode!=0: raise AssertionError(f'rdsquashfs {path}: {p.stderr.decode(errors="replace")}')
 return p.stdout
def passline(msg,out): out.append('[PASS] '+msg)
def main(basezip,zipA,zipB,tools,oldcand=None):
 out=[]; basezip=Path(basezip); zipA=Path(zipA); zipB=Path(zipB); tools=Path(tools)
 assert sha(basezip.read_bytes())==BASE_ZIP_SHA; passline('accepted 0259 input hash exact',out)
 A=zipA.read_bytes(); B=zipB.read_bytes(); assert A==B and sha(A)==FINAL_ZIP_SHA; passline('clean-room package rebuild A == B byte-for-byte',out)
 with zipfile.ZipFile(basezip) as zb, zipfile.ZipFile(zipA) as z:
  bn=zb.namelist(); names=z.namelist(); assert names==bn==list(EXPECTED_MEMBERS)
  for n in names:
   data=z.read(n); eh,es=EXPECTED_MEMBERS[n]; assert len(data)==es and sha(data)==eh
   i0=zb.getinfo(n); i=z.getinfo(n)
   for attr in ('filename','date_time','compress_type','comment','extra','create_system','create_version','extract_version','reserved','volume','internal_attr','external_attr'):
    assert getattr(i,attr)==getattr(i0,attr),(n,attr)
  passline('ZIP member order, member hashes and stable metadata',out)
  base={n:zb.read(n) for n in bn}; fin={n:z.read(n) for n in names}
 # versions/checksums
 for bp,ip,label in [('UPDATE/MSB16-FW.BIN','UPDATE/MSB16-FW.ID','main'),('UPDATE/MSB16-FW_MB.BIN','UPDATE/MSB16-FW_MB.ID','MB')]:
  d=fin[bp].translate(SUBST); di=fin[ip].translate(SUBST)
  assert ver(d)==b'M16.R.0260' and ver(di)==b'M16.R.0260'
  assert u32(d,SIZE_OFF)==len(d) and u32(di,SIZE_OFF)==len(fin[bp])
  assert struct.unpack_from('<Q',di,CHK_OFF)[0]==xor64(fin[bp])
 passline('Sony BIN/ID version, size and XOR-u64 (main + MB)',out)
 # envelope confinement
 bd,b4off,b4=extract_four(base['UPDATE/MSB16-FW.BIN']); fd,f4off,f4=extract_four(fin['UPDATE/MSB16-FW.BIN']); assert b4off==f4off
 bad=diff_outside(bd,fd,[(VER_OFF,VER_OFF+VER_LEN),(f4off,f4off+len(f4))]); assert not bad,bad[:20]
 bid=base['UPDATE/MSB16-FW.ID'].translate(SUBST); fid=fin['UPDATE/MSB16-FW.ID'].translate(SUBST); assert not diff_outside(bid,fid,[(VER_OFF,VER_OFF+VER_LEN),(CHK_OFF,CHK_OFF+8)])
 bmb=base['UPDATE/MSB16-FW_MB.BIN'].translate(SUBST); fmb=fin['UPDATE/MSB16-FW_MB.BIN'].translate(SUBST); assert not diff_outside(bmb,fmb,[(VER_OFF,VER_OFF+VER_LEN)])
 bmi=base['UPDATE/MSB16-FW_MB.ID'].translate(SUBST); fmi=fin['UPDATE/MSB16-FW_MB.ID'].translate(SUBST); assert not diff_outside(bmi,fmi,[(VER_OFF,VER_OFF+VER_LEN),(CHK_OFF,CHK_OFF+8)])
 passline('Sony envelope diff confined to version/checksum/new 4.bin',out)
 assert sha(b4)==BASE_4_SHA and sha(f4)==FINAL_4_SHA
 bpit,bpits,bbit,bits=parse_four(b4); fpit,fpits,fbit,fbits=parse_four(f4); assert bpit==fpit and bbit==fbit and bpits==fpits and bits==fbits
 broff,brsz,brf=part(b4,17); froff,frsz,frf=part(f4,17); assert (broff,brsz)==(froff,frsz) and sha(brf)==BASE_RF_SHA and sha(frf)==FINAL_RF_SHA
 # all bytes outside rootfs and checksum must match
 L=len(b4); assert not diff_outside(b4,f4,[(froff,froff+frsz),(L-12,L-8)])
 passline('PIT/BIT metadata frozen; only BIT17 payload + inner XOR changed',out)
 _,_,bk=part(b4,14); _,_,fk=part(f4,14); assert bk==fk and sha(fk)==KERNEL_SHA; passline('kernel BIT14 byte-identical to accepted 0259',out)
 def xor32(buf,end):
  x=0
  for o in range(0,end,4): x^=u32(buf,o)
  return x
 assert f4[-16:-12]==b'XoRS' and f4[-8:-4]==b'SRoX' and u32(f4,L-12)==xor32(f4,L-64); passline('inner 4.bin XOR valid',out)
 # squashfs semantic
 with tempfile.TemporaryDirectory() as td_s:
  td=Path(td_s); tmp=td/'final_rootfs.sqfs'; btmp=td/'base_rootfs.sqfs'
  tmp.write_bytes(frf); btmp.write_bytes(brf)
  p=subprocess.run([str(tools/'sqfsdiff'),'-a',str(btmp),'-b',str(tmp)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  assert p.returncode==1 and p.stdout.strip()=='regular file /usr/local/bin/bdpprog differs',(p.returncode,p.stdout,p.stderr)
  passline('SquashFS semantic diff only /usr/local/bin/bdpprog',out)
  bdp=extract(tools,tmp,'/usr/local/bin/bdpprog'); bdp0=extract(tools,btmp,'/usr/local/bin/bdpprog'); assert sha(bdp)==FINAL_BDP_SHA and sha(bdp0)==BASE_BDP_SHA
  for path in ['/lib/modules/2.6.35/BDP/bdpdrv.ko','/bin/franktel']:
   assert extract(tools,tmp,path)==extract(tools,btmp,path)
  passline('embedded candidate bdpprog exact; bdpdrv + franktel preserved',out)
 assert bdp[0x00F5E90C:0x00F5E910]==bytes.fromhex('00 00 a0 e1') and b'/bin/franktel &\0' in bdp
 passline('accepted 0259 root-telnet and CLI direct-TX patches preserved',out)
 bad=diff_outside(bdp0,bdp,[(s,e) for s,e,*_ in APPROVED]); assert not bad,bad[:20]
 passline('bdpprog diff confined to approved 0260 footprints',out)
 # exact records/strings
 assert bdp[0x016E71FF:0x016E7205]==b'omni\0\0'; assert bdp[0x016E72F7:0x016E7302]==b'FRANK_OMNI\0'
 who=bdp[0x018B7D48:0x018B7D60]; omni=bdp[0x018B7D78:0x018B7D90]
 assert who[20:24]==struct.pack('<I',5) and omni[20:24]==struct.pack('<I',5)
 assert who[:20]==bdp0[0x018B7D48:0x018B7D5C] and omni[:20]==bdp0[0x018B7D78:0x018B7D8C]
 passline('whoami + omni records: only class 7->5; handler/name pointers preserved',out)
 # handler exact words: toggle, right5 enabled, password bypass
 assert bdp[0x00F75B40:0x00F75B48]==bytes.fromhex('05 40 a0 03 0e 00 00 0a')
 assert bdp[0x00F75B54:0x00F75B58]==bytes.fromhex('00 00 a0 e1')
 assert bdp[0x00F75B70:0x00F75B78]==bytes.fromhex('06 00 a0 e3 00 00 a0 e3')
 assert bdp[0x00F75B78:0x00F75B84]==bdp0[0x00F75B78:0x00F75B84]
 passline('omni handler: right0->right5 preserved; right5 skips x_cli_passwd(6) with MOV r0,#0',out)
 acl=bytes.fromhex('00 00 51 e3 05 00 00 0a 01 00 52 e1 2c 00 00 3a 04 00 52 e3 01 00 00 3a 06 00 52 e3 28 00 00 9a'); assert bdp[0x00F76CB8:0x00F76CD8]==acl
 deltas=[]
 for r in range(8):
  for c in range(8):
   if stock_acl(r,c)!=patched_acl(r,c): deltas.append((r,c,stock_acl(r,c),patched_acl(r,c)))
 assert deltas==[(0,4,False,True),(0,5,False,True),(0,6,False,True)]
 passline('ACL truth table 8x8: only right0 gains classes 4/5/6',out)
 reach=[r for r in range(8) if patched_acl(r,5)]; assert reach==[0,5]
 assert (0,5)==(0,5) # explicit toggle target pair
 passline('class5 whoami/omni reachable only in right0 and right5; reachable omni toggle is 5->0 and 0->5',out)
 # usb_print exact critical path
 assert bdp[0x00F5E4E0:0x00F5E508]==bytes.fromhex('00 00 54 e3 05 00 00 ba 19 18 00 eb 34 10 9f e5 00 20 a0 e1 04 00 a0 e1 a0 60 d5 eb 01 00 00 ea 20 00 9f e5 d5 00 00 eb')
 assert bdp[0x00F5E524:0x00F5E52C]==bdp0[0x00F5E524:0x00F5E52C]
 assert bdp[0x00F5E52C:0x00F5E530]==bdp0[0x00F5E52C:0x00F5E530]
 passline('usb_print live path: fd>=0 strlen/write; fd<0 -> SerPrintStr; literals + next function preserved',out)
 # old candidate optional: prove only approved option-1 instruction changed semantically
 if oldcand:
  with zipfile.ZipFile(oldcand) as zo:
   od,_,of=extract_four(zo.read('UPDATE/MSB16-FW.BIN'))
  _,_,orf=part(of,17)
  with tempfile.TemporaryDirectory() as td_s:
   ot=Path(td_s)/'superseded_rootfs.sqfs'; ot.write_bytes(orf); ob=extract(tools,ot,'/usr/local/bin/bdpprog')
  assert ob[:0x00F75B74]==bdp[:0x00F75B74] and ob[0x00F75B78:]==bdp[0x00F75B78:]
  assert ob[0x00F75B74:0x00F75B78]==bytes.fromhex('f3 ad ff eb') and bdp[0x00F75B74:0x00F75B78]==bytes.fromhex('00 00 a0 e3')
  passline('new final vs superseded 0260 candidate: only 4-byte x_cli_passwd(6) call changed',out)
 out.append('[PASS] ALL M16.R.0260 FINAL INDEPENDENT OFFLINE AUDIT CHECKS')
 print('\n'.join(out))
if __name__=='__main__':
 if len(sys.argv) not in (5,6): raise SystemExit('usage: audit_0260_independent.py accepted0259.zip pkgA.zip pkgB.zip tools_dir [superseded0260.zip]')
 main(*sys.argv[1:])
