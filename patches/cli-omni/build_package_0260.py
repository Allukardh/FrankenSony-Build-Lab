#!/usr/bin/env python3
from pathlib import Path
import hashlib,struct,zipfile,sys
SUBST=bytes.fromhex(
"E8 4D 63 F4 F8 A9 21 9C C7 82 CD E3 C1 CE C0 FA E7 D6 96 46 12 03 14 33 ED 10 EC 69 16 E0 28 30 "
"77 0E 3D EF 36 4C 18 EB 41 89 64 8A 70 0C 23 A3 79 6D 75 7E 1A 2D 01 91 88 CB FC 8B FD 94 0A 39 "
"BC 98 87 BB C2 9B 81 1C 4B A6 58 59 45 57 8C 7B 5A 56 08 73 65 EE 2A 25 B0 5B 55 B2 B8 1E EA C5 "
"6A 40 86 5C 3C 54 BF F6 A8 F2 06 4A FE C4 32 8D F0 5D 35 53 D7 BD BA 20 2F CA E1 CC A4 44 85 DE "
"DB 5E 27 52 6E 38 04 66 D0 92 D3 C6 7D 71 DA 2C 9A 49 8E 80 13 5F 11 51 15 22 CF AC 0F D5 FF 3F "
"17 AD D8 D9 AB 02 6B 0D DF F1 84 3B 78 19 76 60 50 DC C3 B5 43 0B 95 97 67 D4 29 F7 E4 1B AE 48 "
"B1 8F 24 7A 74 FB 34 09 00 31 9F 61 4F B6 A0 A7 B4 9E 1D AA F9 BE 37 2E B9 6F A5 83 A1 93 07 E2 "
"7F 3E F3 99 62 4E E9 C8 6C 68 1F 47 42 26 9D E5 7C 72 3A 2B E6 F5 D2 90 05 D1 DD C9 AF B7 A2 B3")
INV=bytes([next(i for i,v in enumerate(SUBST) if v==b) for b in range(256)])
BASEVER=b'M16.R.0259'; NEWVER=b'M16.R.0260'; VER_OFF=16; VER_LEN=16; CHK_OFF=84; SIZE_OFF=92
BASE_ZIP_SHA='05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3'
BASE_MEMBERS={'UPDATE/MSB16-FW.BIN':'359799e243a9abff82a1e9f9d0327564be27ac58c8630b9119e2775729732241','UPDATE/MSB16-FW.ID':'e60b40505f8614a76f61bddd7c763f776178dd9facf1c018882c6d4475912e12','UPDATE/MSB16-FW_MB.BIN':'d6ae25e65e689d41ef438dcf94547d6bd20fcca7fae458f1a763d7504d2c82ce','UPDATE/MSB16-FW_MB.ID':'9962d5beb595c92a9b76ba722e6e4a552eea027646b2841154f370f83e947053'}
BASE_4_SHA='50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9'
NEW_4_SHA='cb360802134dfaefaffddf2399675490c64e4eb14e6af08e8f4b83ab212bfc85'
FINAL_ZIP_SHA='0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342'
FINAL_MEMBERS={'UPDATE/MSB16-FW.BIN':'1f3da9152baa4c5df1736f8c6ebd8531e2625290dc79cb1b6c959a07cb8b5f84','UPDATE/MSB16-FW.ID':'c6de0e942cb1ee5801cd915317b6d08e67e11541b9e2af0c24a14b5f41369d47','UPDATE/MSB16-FW_MB.BIN':'50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07','UPDATE/MSB16-FW_MB.ID':'c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13'}

def sha(b): return hashlib.sha256(b).hexdigest()
def dec(b): return b.translate(SUBST)
def enc(b): return b.translate(INV)
def xor64(raw):
 x=0
 for o in range(0,len(raw)//8*8,8): x^=struct.unpack_from('<Q',raw,o)[0]
 return x
def getver(d): return d[VER_OFF:VER_OFF+VER_LEN].split(b'\0',1)[0]
def setver(d): d[VER_OFF:VER_OFF+VER_LEN]=b'\0'*VER_LEN; d[VER_OFF:VER_OFF+len(NEWVER)]=NEWVER
def entries(d):
 if struct.unpack_from('<I',d,SIZE_OFF)[0]!=len(d): raise ValueError('outer size')
 return [(o,*struct.unpack_from('<II',d,o)) for o in range(160,300,8) if struct.unpack_from('<II',d,o)[1]]
def clone(i):
 z=zipfile.ZipInfo(i.filename,i.date_time); z.compress_type=i.compress_type; z.comment=i.comment; z.extra=i.extra; z.create_system=i.create_system; z.create_version=i.create_version; z.extract_version=i.extract_version; z.reserved=i.reserved; z.flag_bits=i.flag_bits & ~0x08; z.volume=i.volume; z.internal_attr=i.internal_attr; z.external_attr=i.external_attr; return z
def patch_pair(binraw,idraw,new4=None):
 d=bytearray(dec(binraw)); ident=bytearray(dec(idraw))
 if getver(d)!=BASEVER or getver(ident)!=BASEVER: raise ValueError('base version')
 if new4 is not None:
  tails=[e for e in entries(d) if e[1]+e[2]==len(d)]
  if len(tails)!=1: raise ValueError('tail')
  ep,off,sz=tails[0]; old=bytes(d[off:off+sz])
  if sha(old)!=BASE_4_SHA: raise ValueError('base 4')
  d=bytearray(d[:off])+bytearray(new4); struct.pack_into('<I',d,ep+4,len(new4)); struct.pack_into('<I',d,SIZE_OFF,len(d))
 setver(d); bout=enc(bytes(d)); chk=xor64(bout)
 setver(ident); struct.pack_into('<Q',ident,CHK_OFF,chk); struct.pack_into('<I',ident,SIZE_OFF,len(d)); iout=enc(bytes(ident))
 return bout,iout,chk
def validate(b,i):
 d=dec(b); di=dec(i)
 if getver(d)!=NEWVER or getver(di)!=NEWVER: raise ValueError('new version')
 if struct.unpack_from('<I',d,SIZE_OFF)[0]!=len(d): raise ValueError('bin size')
 if struct.unpack_from('<I',di,SIZE_OFF)[0]!=len(b): raise ValueError('id size')
 if xor64(b)!=struct.unpack_from('<Q',di,CHK_OFF)[0]: raise ValueError('xor')
def main(basezip,new4p,outdir):
 basezip=Path(basezip); outdir=Path(outdir); outdir.mkdir(parents=True,exist_ok=True)
 if sha(basezip.read_bytes())!=BASE_ZIP_SHA: raise SystemExit(f'wrong accepted-0259 zip sha={sha(basezip.read_bytes())}')
 new4=Path(new4p).read_bytes()
 if sha(new4)!=NEW_4_SHA: raise SystemExit(f'wrong final 4.bin sha256={sha(new4)}')
 with zipfile.ZipFile(basezip) as z: names=z.namelist(); orig={n:z.read(n) for n in names}; infos={n:z.getinfo(n) for n in names}
 if names!=list(BASE_MEMBERS): raise ValueError('member order')
 for n,h in BASE_MEMBERS.items():
  if sha(orig[n])!=h: raise ValueError(f'{n} base hash')
 mb,mi,cmain=patch_pair(orig['UPDATE/MSB16-FW.BIN'],orig['UPDATE/MSB16-FW.ID'],new4)
 bb,bi,cmb=patch_pair(orig['UPDATE/MSB16-FW_MB.BIN'],orig['UPDATE/MSB16-FW_MB.ID'])
 validate(mb,mi); validate(bb,bi)
 final={'UPDATE/MSB16-FW.BIN':mb,'UPDATE/MSB16-FW.ID':mi,'UPDATE/MSB16-FW_MB.BIN':bb,'UPDATE/MSB16-FW_MB.ID':bi}
 for n,h in FINAL_MEMBERS.items():
  if sha(final[n])!=h: raise SystemExit(f'non-canonical final member {n} sha256={sha(final[n])}')
 outzip=outdir/'UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip'
 with zipfile.ZipFile(outzip,'w') as zo:
  for n in names:
   zi=clone(infos[n]); zo.writestr(zi,final[n],compress_type=zi.compress_type,compresslevel=6)
 with zipfile.ZipFile(outzip) as z:
  if z.namelist()!=names: raise ValueError('zip order')
  for n in names:
   if z.read(n)!=final[n]: raise ValueError('zip readback')
 outzip_hash=sha(outzip.read_bytes())
 if outzip_hash!=FINAL_ZIP_SHA: raise SystemExit(f'non-canonical final zip sha256={outzip_hash}')
 lines=[f'base_0259_zip_sha256={BASE_ZIP_SHA}',f'new_4_sha256={sha(new4)}',f'main_xor_u64=0x{cmain:016x}',f'mb_xor_u64=0x{cmb:016x}']
 for n,b in final.items(): lines.append(f'{sha(b)}  {n}  {len(b)}')
 lines.append(f'{outzip_hash}  {outzip.name}  {outzip.stat().st_size}')
 (outdir/'MANIFEST_0260.txt').write_text('\n'.join(lines)+'\n')
 print('\n'.join(lines))
if __name__=='__main__':
 if len(sys.argv)!=4: raise SystemExit('usage: build_package_0260.py accepted_0259.zip final_4.bin outdir')
 main(*sys.argv[1:])
