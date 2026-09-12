#!/usr/bin/env python3
from pathlib import Path
import hashlib, struct, zipfile, sys

SUBST = bytes.fromhex(
    "E8 4D 63 F4 F8 A9 21 9C C7 82 CD E3 C1 CE C0 FA E7 D6 96 46 12 03 14 33 ED 10 EC 69 16 E0 28 30 "
    "77 0E 3D EF 36 4C 18 EB 41 89 64 8A 70 0C 23 A3 79 6D 75 7E 1A 2D 01 91 88 CB FC 8B FD 94 0A 39 "
    "BC 98 87 BB C2 9B 81 1C 4B A6 58 59 45 57 8C 7B 5A 56 08 73 65 EE 2A 25 B0 5B 55 B2 B8 1E EA C5 "
    "6A 40 86 5C 3C 54 BF F6 A8 F2 06 4A FE C4 32 8D F0 5D 35 53 D7 BD BA 20 2F CA E1 CC A4 44 85 DE "
    "DB 5E 27 52 6E 38 04 66 D0 92 D3 C6 7D 71 DA 2C 9A 49 8E 80 13 5F 11 51 15 22 CF AC 0F D5 FF 3F "
    "17 AD D8 D9 AB 02 6B 0D DF F1 84 3B 78 19 76 60 50 DC C3 B5 43 0B 95 97 67 D4 29 F7 E4 1B AE 48 "
    "B1 8F 24 7A 74 FB 34 09 00 31 9F 61 4F B6 A0 A7 B4 9E 1D AA F9 BE 37 2E B9 6F A5 83 A1 93 07 E2 "
    "7F 3E F3 99 62 4E E9 C8 6C 68 1F 47 42 26 9D E5 7C 72 3A 2B E6 F5 D2 90 05 D1 DD C9 AF B7 A2 B3"
)
INV = bytes([next(i for i,v in enumerate(SUBST) if v==b) for b in range(256)])

OFFICIAL = {
 'UPDATE/MSB16-FW.BIN':'8a32910973e39ebaa43801e2804a67ab084bbf01dbc4f9601dde87edb3614c8f',
 'UPDATE/MSB16-FW.ID':'7ef7d0a6420649dffb897713199046f444c413e7824cd084f8c66dbf5178e461',
 'UPDATE/MSB16-FW_MB.BIN':'003fc9287528967b3330814ba215d76a3fbffc056d1175810b7f67c52b0ae8dc',
 'UPDATE/MSB16-FW_MB.ID':'8c8d446a03d3b6cf5c57b7a627546f5b245b06a9139a6b0dbd71c430a660574f',
}
EXPECTED_4='31fc6d35a9323ac6bc81e86ee027a3082bff327ed0676db29ed6265bc9edccf4'
NEWVER=b'M16.R.0258'
VER_OFF=16; VER_LEN=16; CHK_OFF=84; SIZE_OFF=92

def sha(b): return hashlib.sha256(b).hexdigest()
def de_subst(b): return b.translate(SUBST)
def subst(b): return b.translate(INV)
def xor_u64(raw):
    n=len(raw)//8*8
    x=0
    for o in range(0,n,8): x ^= struct.unpack_from('<Q',raw,o)[0]
    return x

def ver(dec): return dec[VER_OFF:VER_OFF+VER_LEN].split(b'\0',1)[0]
def setver(dec):
    dec[VER_OFF:VER_OFF+VER_LEN]=b'\0'*VER_LEN
    dec[VER_OFF:VER_OFF+len(NEWVER)]=NEWVER

def validate_outer(raw, label):
    dec=de_subst(raw)
    fs=struct.unpack_from('<I',dec,SIZE_OFF)[0]
    if fs != len(dec): raise ValueError(f'{label}: header size {fs} != {len(dec)}')
    entries=[]
    for o in range(160,300,8):
        eoff,esz=struct.unpack_from('<II',dec,o)
        if esz: entries.append((o,eoff,esz))
    return dec, entries

def build_main(raw, idraw, new4):
    dec, entries=validate_outer(raw,'main official')
    if ver(dec)!=b'M16.R.0257': raise ValueError('main official version mismatch')
    fs=len(dec)
    tails=[e for e in entries if e[1]+e[2]==fs]
    if len(tails)!=1: raise ValueError(f'main tail entry count {len(tails)}')
    ep,eo,es=tails[0]
    old4=dec[eo:eo+es]
    if sha(old4)!=EXPECTED_4: raise ValueError(f'old 4 mismatch {sha(old4)}')
    nd=bytearray(dec[:eo])+bytearray(new4)
    struct.pack_into('<I',nd,ep+4,len(new4))
    struct.pack_into('<I',nd,SIZE_OFF,len(nd))
    setver(nd)
    nraw=subst(bytes(nd))
    chk=xor_u64(nraw)
    idec=bytearray(de_subst(idraw))
    if ver(idec)!=b'M16.R.0257': raise ValueError('main ID official version mismatch')
    setver(idec)
    struct.pack_into('<Q',idec,CHK_OFF,chk)
    struct.pack_into('<I',idec,SIZE_OFF,len(nd))
    nid=subst(bytes(idec))
    return nraw,nid,chk,eo,es

def build_mb(raw,idraw):
    dec,_=validate_outer(raw,'MB official')
    if ver(dec)!=b'M16.R.0257': raise ValueError('MB official version mismatch')
    nd=bytearray(dec); setver(nd)
    nraw=subst(bytes(nd)); chk=xor_u64(nraw)
    idec=bytearray(de_subst(idraw))
    if ver(idec)!=b'M16.R.0257': raise ValueError('MB ID official version mismatch')
    setver(idec)
    struct.pack_into('<Q',idec,CHK_OFF,chk)
    struct.pack_into('<I',idec,SIZE_OFF,len(nd))
    nid=subst(bytes(idec))
    return nraw,nid,chk

def validate_pair(raw,idraw,label):
    dec,entries=validate_outer(raw,label)
    idec=de_subst(idraw)
    if ver(dec)!=NEWVER or ver(idec)!=NEWVER: raise ValueError(f'{label}: version mismatch')
    c=xor_u64(raw); ci=struct.unpack_from('<Q',idec,CHK_OFF)[0]
    sz=struct.unpack_from('<I',idec,SIZE_OFF)[0]
    if c!=ci: raise ValueError(f'{label}: checksum mismatch {c:x} != {ci:x}')
    if sz!=len(raw): raise ValueError(f'{label}: ID size mismatch {sz} != {len(raw)}')
    return c,entries

def clone_info(src):
    zi=zipfile.ZipInfo(src.filename, src.date_time)
    zi.compress_type=src.compress_type
    zi.comment=src.comment
    zi.extra=src.extra
    zi.create_system=src.create_system
    zi.create_version=src.create_version
    zi.extract_version=src.extract_version
    zi.reserved=src.reserved
    zi.flag_bits=src.flag_bits & ~0x08
    zi.volume=src.volume
    zi.internal_attr=src.internal_attr
    zi.external_attr=src.external_attr
    return zi

def main(zip_path,new4_path,outdir):
    outdir=Path(outdir); outdir.mkdir(parents=True,exist_ok=True)
    new4=Path(new4_path).read_bytes()
    with zipfile.ZipFile(zip_path,'r') as z:
        names=z.namelist()
        if names != list(OFFICIAL): raise ValueError(f'official zip members unexpected: {names}')
        orig={n:z.read(n) for n in names}
        infos={n:z.getinfo(n) for n in names}
    for n,h in OFFICIAL.items():
        if sha(orig[n])!=h: raise ValueError(f'{n}: wrong official sha {sha(orig[n])}')
    mainbin,mainid,cmain,old4off,old4size=build_main(orig['UPDATE/MSB16-FW.BIN'],orig['UPDATE/MSB16-FW.ID'],new4)
    mbbin,mbid,cmb=build_mb(orig['UPDATE/MSB16-FW_MB.BIN'],orig['UPDATE/MSB16-FW_MB.ID'])
    final={
      'UPDATE/MSB16-FW.BIN':mainbin,
      'UPDATE/MSB16-FW.ID':mainid,
      'UPDATE/MSB16-FW_MB.BIN':mbbin,
      'UPDATE/MSB16-FW_MB.ID':mbid,
    }
    validate_pair(mainbin,mainid,'main final'); validate_pair(mbbin,mbid,'MB final')
    d,e=validate_outer(mainbin,'main final')
    t=[x for x in e if x[1]+x[2]==len(d)]
    if len(t)!=1: raise ValueError('final tail count')
    _,o,s=t[0]; f=d[o:o+s]
    if f!=new4: raise ValueError('final embedded 4 not exact')
    L=len(f)
    if f[L-16:L-12]!=b'XoRS' or f[L-8:L-4]!=b'SRoX': raise ValueError('inner XOR markers')
    x=0
    for q in range(0,L-64,4): x ^= struct.unpack_from('<I',f,q)[0]
    st=struct.unpack_from('<I',f,L-12)[0]
    if x!=st: raise ValueError('inner XOR mismatch')
    upd=outdir/'UPDATE'; upd.mkdir(exist_ok=True)
    for n,b in final.items(): (outdir/n).write_bytes(b)
    outzip=outdir/'UPDATA_M16R0258_CLEAN_ROOT.zip'
    with zipfile.ZipFile(outzip,'w') as zo:
        for n in names:
            zi=clone_info(infos[n])
            zo.writestr(zi,final[n],compress_type=zi.compress_type,compresslevel=6)
    with zipfile.ZipFile(outzip,'r') as zr:
        if zr.namelist()!=names: raise ValueError('zip order changed')
        for n in names:
            if zr.read(n)!=final[n]: raise ValueError(f'zip readback mismatch {n}')
    lines=[
      'FrankenSony clean baseline build manifest',
      'target updater metadata version: M16.R.0258',
      'runtime firmware identity remains Sony M16.R.0257-derived',
      '',
      f'new 4.bin sha256 {sha(new4)} size {len(new4)}',
      f'main old 4 offset 0x{old4off:x} old size {old4size} new size {len(new4)}',
      f'main XOR-u64 0x{cmain:016x}',
      f'MB   XOR-u64 0x{cmb:016x}',
      '',
    ]
    for n,b in final.items(): lines.append(f'{sha(b)}  {n}  {len(b)}')
    lines += ['', f'{sha(outzip.read_bytes())}  {outzip.name}  {outzip.stat().st_size}']
    (outdir/'MANIFEST.txt').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))

if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit('usage: build_clean_sony.py official.zip new4.bin outdir')
    main(*sys.argv[1:])
