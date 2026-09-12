#!/usr/bin/env python3
from pathlib import Path
import hashlib,struct,zipfile,sys,subprocess,tempfile

SUBST=bytes.fromhex(
'E8 4D 63 F4 F8 A9 21 9C C7 82 CD E3 C1 CE C0 FA E7 D6 96 46 12 03 14 33 ED 10 EC 69 16 E0 28 30 '
'77 0E 3D EF 36 4C 18 EB 41 89 64 8A 70 0C 23 A3 79 6D 75 7E 1A 2D 01 91 88 CB FC 8B FD 94 0A 39 '
'BC 98 87 BB C2 9B 81 1C 4B A6 58 59 45 57 8C 7B 5A 56 08 73 65 EE 2A 25 B0 5B 55 B2 B8 1E EA C5 '
'6A 40 86 5C 3C 54 BF F6 A8 F2 06 4A FE C4 32 8D F0 5D 35 53 D7 BD BA 20 2F CA E1 CC A4 44 85 DE '
'DB 5E 27 52 6E 38 04 66 D0 92 D3 C6 7D 71 DA 2C 9A 49 8E 80 13 5F 11 51 15 22 CF AC 0F D5 FF 3F '
'17 AD D8 D9 AB 02 6B 0D DF F1 84 3B 78 19 76 60 50 DC C3 B5 43 0B 95 97 67 D4 29 F7 E4 1B AE 48 '
'B1 8F 24 7A 74 FB 34 09 00 31 9F 61 4F B6 A0 A7 B4 9E 1D AA F9 BE 37 2E B9 6F A5 83 A1 93 07 E2 '
'7F 3E F3 99 62 4E E9 C8 6C 68 1F 47 42 26 9D E5 7C 72 3A 2B E6 F5 D2 90 05 D1 DD C9 AF B7 A2 B3')
PITIT_MAGIC=bytes([0x69,0x54,0x49,0x50])*2; PITIT_END=0x69544950; BIT_MAGIC=struct.pack('<I',0x8530ABCD)*5; BIT_END=0x8530EFEF
VER=b'M16.R.0258'
WRAPPER=b'#!/bin/sh\nexec /usr/sbin/telnetd -l /bin/sh\n'
OFFICIAL_TELNETD_SHA256='d84cd07f50c84a3538fff1aeb3f64aa355b8cfaf015de230e2756a9968c42e24'
OFFICIAL_BDPDRV_SHA256='d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905'
HEARTILY_SHA256='595235b694dd941105f2415e991c2b9c26913bc5952394603f12e2ebd0f93b53'

def sha(b):return hashlib.sha256(b).hexdigest()
def de(b): return b.translate(SUBST)
def xu64(b):
 x=0
 for o in range(0,len(b)//8*8,8):x^=struct.unpack_from('<Q',b,o)[0]
 return x
def cver(b): return b[16:32].split(b'\0',1)[0]
def outer(raw):
 d=de(raw); sz=struct.unpack_from('<I',d,92)[0]; assert sz==len(d)
 ent=[]
 for o in range(160,300,8):
  a,s=struct.unpack_from('<II',d,o)
  if s:ent.append((o,a,s))
 return d,ent
def parse4(f):
 start=len(f)-len(f)//20; hits=[]; p=start
 while True:
  p=f.find(PITIT_MAGIC,p)
  if p<0:break
  hits.append(p);p+=1
 assert len(hits)==1,hits
 po=hits[0]; q=po+16; pit=[]
 while struct.unpack_from('<I',f,q)[0]!=PITIT_END:
  pit.append(struct.unpack_from('<IIIIIIII',f,q));q+=32;assert len(pit)<33
 bitoff=pit[0][4];assert f[bitoff:bitoff+20]==BIT_MAGIC
 q=bitoff+20; bit=[]
 while struct.unpack_from('<I',f,q)[0]!=BIT_END:
  bit.append(struct.unpack_from('<IIIII',f,q));q+=20;assert len(bit)<129
 root=[x for x in bit if x[0]==17];assert len(root)==1
 return po,pit,bit,root[0]
def main(zpath, expected_rootfs, expected_bdpprog, rdsquashfs='/mnt/data/sqfs100/rdsquashfs'):
 zpath=Path(zpath); er=Path(expected_rootfs).read_bytes(); eb=Path(expected_bdpprog).read_bytes()
 with zipfile.ZipFile(zpath) as z:
  names=z.namelist(); exp=['UPDATE/MSB16-FW.BIN','UPDATE/MSB16-FW.ID','UPDATE/MSB16-FW_MB.BIN','UPDATE/MSB16-FW_MB.ID'];assert names==exp
  print('ZIP entries/order: PASS')
  for i in z.infolist(): print(f'  {i.filename}: method={i.compress_type} date={i.date_time} size={i.file_size}')
  m=z.read(exp[0]);mi=z.read(exp[1]);mb=z.read(exp[2]);mbi=z.read(exp[3])
 for label,raw,idr in [('MAIN',m,mi),('MB',mb,mbi)]:
  d,e=outer(raw); idd=de(idr)
  assert cver(d)==VER and cver(idd)==VER
  assert struct.unpack_from('<Q',idd,84)[0]==xu64(raw)
  assert struct.unpack_from('<I',idd,92)[0]==len(raw)
  print(f'{label}: version/checksum/size PASS xor=0x{xu64(raw):016x}')
 d,e=outer(m); tails=[x for x in e if x[1]+x[2]==len(d)];assert len(tails)==1
 _,o,s=tails[0];f=d[o:o+s];print('embedded 4 SHA',sha(f),'size',len(f))
 L=len(f);assert f[L-16:L-12]==b'XoRS' and f[L-8:L-4]==b'SRoX'
 x=0
 for q in range(0,L-64,4):x^=struct.unpack_from('<I',f,q)[0]
 assert x==struct.unpack_from('<I',f,L-12)[0];print(f'inner XOR: PASS 0x{x:08x}')
 po,pit,bit,rf=parse4(f); pid,ro,rs,_,_=rf
 root=f[ro:ro+rs]; assert root==er
 print(f'BIT/PITIT/rootfs: PASS rootfs_off=0x{ro:x} rootfs_size={rs} rootfs_sha={sha(root)}')
 with tempfile.TemporaryDirectory() as td:
  rp=Path(td)/'rootfs.bin';rp.write_bytes(root)
  def cat(path): return subprocess.check_output([rdsquashfs,'-c',path,str(rp)])
  bdp=cat('usr/local/bin/bdpprog'); assert bdp==eb
  print('final bdpprog exact candidate: PASS',sha(bdp))
  wrapper=cat('bin/franktel'); assert wrapper==WRAPPER
  print('/bin/franktel wrapper exact: PASS')
  tel=cat('usr/sbin/telnetd'); assert sha(tel)==OFFICIAL_TELNETD_SHA256
  print('original Sony/BusyBox telnetd unchanged: PASS',sha(tel))
  drv=cat('lib/modules/2.6.35/BDP/bdpdrv.ko'); assert sha(drv)==OFFICIAL_BDPDRV_SHA256
  heart=cat('res/demo_sound/Heartily Demo.mp3'); assert sha(heart)==HEARTILY_SHA256
  print('official bdpdrv.ko + Heartily Demo: PASS')
  desc=subprocess.check_output([rdsquashfs,'-d','-p','/tmp/root',str(rp)],text=True)
  assert 'file bin/franktel 0755 0 0 ' in desc
  assert 'slink telnetd 0777 0 0 /usr/sbin/telnetd' not in desc
  assert 'slink bin/t 0777 0 0 /usr/sbin/telnetd' not in desc
  # Exact patch boundary safety: known 16-byte hook, wrapper command wholly inside
  # Sony's original 19-byte allocation, adjacent diagnostic string untouched.
  assert bdp[0x00A9F9B0:0x00A9F9BC].hex()=='1f402de9b6d115eb9afa12ea'
  assert bdp[0x00F5E424:0x00F5E428].hex()=='6105edea'
  p=0x01715C26
  assert bdp[p:p+15]==b'/bin/franktel &'
  assert bdp[p+15:p+20]==b'\0'*5
  assert bdp[p+20:p+39]==b'telnetd invoked ok\0'
  print('hook/string-slot/adjacent-log boundary: PASS')
 print('ZIP SHA',sha(zpath.read_bytes()),'size',zpath.stat().st_size)
 print('INDEPENDENT AUDIT: PASS')
if __name__=='__main__':
 if len(sys.argv) not in (4,5): raise SystemExit('usage: audit_final_independent.py FINAL_ZIP EXPECTED_ROOTFS EXPECTED_BDPPROG [RDSQUASHFS]')
 main(*sys.argv[1:])
