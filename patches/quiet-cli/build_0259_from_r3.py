#!/usr/bin/env python3
from pathlib import Path
import hashlib, struct, zipfile, sys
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
BASEVER=b'M16.R.0258'; NEWVER=b'M16.R.0259'; VER_OFF=16; VER_LEN=16; CHK_OFF=84; SIZE_OFF=92
BASE_ZIP_SHA='54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0'
BASE_MEMBERS={
 'UPDATE/MSB16-FW.BIN':'49c731872ab4ca2d96148b8ce2d18d2cce51505d58510b0e38b4615c23af0002',
 'UPDATE/MSB16-FW.ID':'3e59083637bdeb7b44e974f424c15b610ec409638845f0054f536c6b405397a0',
 'UPDATE/MSB16-FW_MB.BIN':'303c85b29bd99f61a9e4759cc2fe8c8db2ebf8529e4bb56c7411452b68a23706',
 'UPDATE/MSB16-FW_MB.ID':'52c23ad3db47c72469935b20bb180f90295bf47e9009f088387379f01931374c',
}
BASE_4_SHA='06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53'
def sha(b): return hashlib.sha256(b).hexdigest()
def de_subst(b): return b.translate(SUBST)
def subst(b): return b.translate(INV)
def xor_u64(raw):
    x=0
    for o in range(0,len(raw)//8*8,8): x ^= struct.unpack_from('<Q',raw,o)[0]
    return x
def getver(dec): return dec[VER_OFF:VER_OFF+VER_LEN].split(b'\0',1)[0]
def setver(dec):
    dec[VER_OFF:VER_OFF+VER_LEN]=b'\0'*VER_LEN
    dec[VER_OFF:VER_OFF+len(NEWVER)]=NEWVER
def outer_entries(dec):
    fs=struct.unpack_from('<I',dec,SIZE_OFF)[0]
    if fs!=len(dec): raise ValueError(f'header size {fs} != {len(dec)}')
    out=[]
    for o in range(160,300,8):
        eoff,esz=struct.unpack_from('<II',dec,o)
        if esz: out.append((o,eoff,esz))
    return out
def clone_info(src):
    z=zipfile.ZipInfo(src.filename,src.date_time); z.compress_type=src.compress_type; z.comment=src.comment; z.extra=src.extra
    z.create_system=src.create_system; z.create_version=src.create_version; z.extract_version=src.extract_version; z.reserved=src.reserved
    z.flag_bits=src.flag_bits & ~0x08; z.volume=src.volume; z.internal_attr=src.internal_attr; z.external_attr=src.external_attr
    return z
def patch_pair(binraw,idraw,new4=None):
    dec=bytearray(de_subst(binraw)); idec=bytearray(de_subst(idraw))
    if getver(dec)!=BASEVER or getver(idec)!=BASEVER: raise ValueError(f'base version mismatch {getver(dec)} {getver(idec)}')
    if new4 is not None:
        entries=outer_entries(dec); tails=[e for e in entries if e[1]+e[2]==len(dec)]
        if len(tails)!=1: raise ValueError(f'tail count {len(tails)}')
        ep,eo,es=tails[0]
        old4=bytes(dec[eo:eo+es])
        if sha(old4)!=BASE_4_SHA: raise ValueError(f'base 4 sha {sha(old4)}')
        dec=bytearray(dec[:eo])+bytearray(new4)
        struct.pack_into('<I',dec,ep+4,len(new4)); struct.pack_into('<I',dec,SIZE_OFF,len(dec))
    setver(dec); nbin=subst(bytes(dec)); chk=xor_u64(nbin)
    setver(idec); struct.pack_into('<Q',idec,CHK_OFF,chk); struct.pack_into('<I',idec,SIZE_OFF,len(dec)); nid=subst(bytes(idec))
    return nbin,nid,chk
def validate_pair(binraw,idraw,label):
    dec=de_subst(binraw); idec=de_subst(idraw)
    if getver(dec)!=NEWVER or getver(idec)!=NEWVER: raise ValueError(f'{label} version mismatch')
    if struct.unpack_from('<I',dec,SIZE_OFF)[0]!=len(dec): raise ValueError(f'{label} bin size hdr')
    if struct.unpack_from('<I',idec,SIZE_OFF)[0]!=len(binraw): raise ValueError(f'{label} id size')
    chk=xor_u64(binraw); stored=struct.unpack_from('<Q',idec,CHK_OFF)[0]
    if chk!=stored: raise ValueError(f'{label} xor mismatch')
    return chk

def main(basezip,new4path,outdir):
    basezip=Path(basezip); outdir=Path(outdir); outdir.mkdir(parents=True,exist_ok=True)
    if sha(basezip.read_bytes())!=BASE_ZIP_SHA: raise ValueError('wrong base R3 zip')
    new4=Path(new4path).read_bytes()
    with zipfile.ZipFile(basezip,'r') as z:
        names=z.namelist(); orig={n:z.read(n) for n in names}; infos={n:z.getinfo(n) for n in names}
    if names!=list(BASE_MEMBERS): raise ValueError(f'member/order mismatch {names}')
    for n,h in BASE_MEMBERS.items():
        if sha(orig[n])!=h: raise ValueError(f'{n} base hash mismatch')
    mainbin,mainid,cmain=patch_pair(orig['UPDATE/MSB16-FW.BIN'],orig['UPDATE/MSB16-FW.ID'],new4)
    mbbin,mbid,cmb=patch_pair(orig['UPDATE/MSB16-FW_MB.BIN'],orig['UPDATE/MSB16-FW_MB.ID'])
    final={'UPDATE/MSB16-FW.BIN':mainbin,'UPDATE/MSB16-FW.ID':mainid,'UPDATE/MSB16-FW_MB.BIN':mbbin,'UPDATE/MSB16-FW_MB.ID':mbid}
    validate_pair(mainbin,mainid,'main'); validate_pair(mbbin,mbid,'MB')
    d=de_subst(mainbin); tails=[e for e in outer_entries(d) if e[1]+e[2]==len(d)]
    if len(tails)!=1: raise ValueError('final tail count')
    _,o,s=tails[0]
    if d[o:o+s]!=new4: raise ValueError('embedded 4 mismatch')
    for n,b in final.items():
        path=outdir/n; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(b)
    outzip=outdir/'UPDATA_M16R0259_FRANK_ROOT_CLI_QUIET.zip'
    with zipfile.ZipFile(outzip,'w') as zo:
        for n in names:
            zi=clone_info(infos[n]); zo.writestr(zi,final[n],compress_type=zi.compress_type,compresslevel=6)
    with zipfile.ZipFile(outzip,'r') as zr:
        if zr.namelist()!=names: raise ValueError('zip order changed')
        for n in names:
            if zr.read(n)!=final[n]: raise ValueError(f'zip readback {n}')
    lines=['FrankenSony M16.R.0259 root + quiet persistent service CLI build manifest',
           'base: canonical physical-pass M16.R.0258 r3 package',
           'intentional new functional delta: bdpprog cli_boot_print_str always uses SerPrintStr/direct UART path (4-byte ARM instruction patch; 3 byte values differ)',
           'persistent fast-init state is NOT written by this package',
           '',f'new 4.bin sha256 {sha(new4)} size {len(new4)}',f'main XOR-u64 0x{cmain:016x}',f'MB XOR-u64 0x{cmb:016x}','']
    for n,b in final.items(): lines.append(f'{sha(b)}  {n}  {len(b)}')
    lines+=['',f'{sha(outzip.read_bytes())}  {outzip.name}  {outzip.stat().st_size}']
    (outdir/'MANIFEST_0259.txt').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))
if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit('usage: build_0259_from_r3.py base_r3.zip new4.bin outdir')
    main(*sys.argv[1:])
