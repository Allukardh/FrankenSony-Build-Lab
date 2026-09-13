#!/usr/bin/env python3
from pathlib import Path
import zipfile, struct, hashlib, subprocess, tempfile, sys
SUBST=bytes.fromhex(
"E8 4D 63 F4 F8 A9 21 9C C7 82 CD E3 C1 CE C0 FA E7 D6 96 46 12 03 14 33 ED 10 EC 69 16 E0 28 30 "
"77 0E 3D EF 36 4C 18 EB 41 89 64 8A 70 0C 23 A3 79 6D 75 7E 1A 2D 01 91 88 CB FC 8B FD 94 0A 39 "
"BC 98 87 BB C2 9B 81 1C 4B A6 58 59 45 57 8C 7B 5A 56 08 73 65 EE 2A 25 B0 5B 55 B2 B8 1E EA C5 "
"6A 40 86 5C 3C 54 BF F6 A8 F2 06 4A FE C4 32 8D F0 5D 35 53 D7 BD BA 20 2F CA E1 CC A4 44 85 DE "
"DB 5E 27 52 6E 38 04 66 D0 92 D3 C6 7D 71 DA 2C 9A 49 8E 80 13 5F 11 51 15 22 CF AC 0F D5 FF 3F "
"17 AD D8 D9 AB 02 6B 0D DF F1 84 3B 78 19 76 60 50 DC C3 B5 43 0B 95 97 67 D4 29 F7 E4 1B AE 48 "
"B1 8F 24 7A 74 FB 34 09 00 31 9F 61 4F B6 A0 A7 B4 9E 1D AA F9 BE 37 2E B9 6F A5 83 A1 93 07 E2 "
"7F 3E F3 99 62 4E E9 C8 6C 68 1F 47 42 26 9D E5 7C 72 3A 2B E6 F5 D2 90 05 D1 DD C9 AF B7 A2 B3")
VER_OFF=16; VER_LEN=16; CHK_OFF=84; SIZE_OFF=92; NEWVER=b'M16.R.0259'
PITIT_MAGIC=bytes([0x69,0x54,0x49,0x50])*2; PITIT_END=0x69544950; BIT_END=0x8530EFEF; ROOTFS_ID=17
EXPECTED={
'zip':'804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582',
'4':'db9ccdae3c0678a6e2f9ed0468b286bcc1e23de5f7b43754abd7874d681ba343',
'rootfs':'fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08',
'bdpprog':'0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503',
'bdpdrv':'d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905',
'franktel':'a1215a45a32618c3adfb3806d1e5f7160bcf40453f908ab215b0a3247b89e754',
}
def sha(b): return hashlib.sha256(b).hexdigest()
def xor_u64(b):
    x=0
    for o in range(0,len(b)//8*8,8): x ^= struct.unpack_from('<Q',b,o)[0]
    return x
def ver(d): return d[VER_OFF:VER_OFF+VER_LEN].split(b'\0',1)[0]
def entries(d):
    e=[]
    for o in range(160,300,8):
        a,s=struct.unpack_from('<II',d,o)
        if s:e.append((o,a,s))
    return e
def extract4(mainraw):
    d=mainraw.translate(SUBST)
    tails=[x for x in entries(d) if x[1]+x[2]==len(d)]
    assert len(tails)==1
    _,o,s=tails[0]
    return d[o:o+s]
def parse_rf(f):
    pit=f.find(PITIT_MAGIC,len(f)-len(f)//20); assert pit>=0
    q=pit+16; first=None
    while struct.unpack_from('<I',f,q)[0]!=PITIT_END:
        vals=struct.unpack_from('<IIIIIIII',f,q)
        if first is None:first=vals
        q+=32
    bit=first[4]; q=bit+20
    while struct.unpack_from('<I',f,q)[0]!=BIT_END:
        vals=struct.unpack_from('<IIIII',f,q)
        if vals[0]==ROOTFS_ID:
            _,o,s,_,_=vals; return o,s,f[o:o+s]
        q+=20
    raise AssertionError('rootfs id17 missing')
def xor32prefix(f,end):
    x=0
    for o in range(0,end,4): x^=struct.unpack_from('<I',f,o)[0]
    return x

def main(zpath,r3rf,tools):
    zpath=Path(zpath); assert sha(zpath.read_bytes())==EXPECTED['zip']
    with zipfile.ZipFile(zpath) as z:
        names=z.namelist(); assert names==['UPDATE/MSB16-FW.BIN','UPDATE/MSB16-FW.ID','UPDATE/MSB16-FW_MB.BIN','UPDATE/MSB16-FW_MB.ID']
        raw={n:z.read(n) for n in names}
    for bp,ip,label in [('UPDATE/MSB16-FW.BIN','UPDATE/MSB16-FW.ID','main'),('UPDATE/MSB16-FW_MB.BIN','UPDATE/MSB16-FW_MB.ID','MB')]:
        d=raw[bp].translate(SUBST); i=raw[ip].translate(SUBST)
        assert ver(d)==NEWVER and ver(i)==NEWVER
        assert struct.unpack_from('<I',d,SIZE_OFF)[0]==len(d)
        assert struct.unpack_from('<I',i,SIZE_OFF)[0]==len(raw[bp])
        assert xor_u64(raw[bp])==struct.unpack_from('<Q',i,CHK_OFF)[0]
        print(f'[PASS] {label} version/size/XOR')
    f=extract4(raw['UPDATE/MSB16-FW.BIN']); assert sha(f)==EXPECTED['4']; print('[PASS] embedded 4 exact')
    L=len(f); assert f[L-16:L-12]==b'XoRS' and f[L-8:L-4]==b'SRoX'
    assert struct.unpack_from('<I',f,L-12)[0]==xor32prefix(f,L-64); print('[PASS] inner 4 XOR')
    ro,rs,rf=parse_rf(f); assert sha(rf)==EXPECTED['rootfs']; print(f'[PASS] rootfs id17 off=0x{ro:x} size={rs}')
    with tempfile.TemporaryDirectory() as td:
        td=Path(td); (td/'rf.sqfs').write_bytes(rf)
        for path,key,outname in [('/usr/local/bin/bdpprog','bdpprog','bdpprog'),('/lib/modules/2.6.35/BDP/bdpdrv.ko','bdpdrv','bdpdrv.ko'),('/bin/franktel','franktel','franktel')]:
            p=subprocess.run([str(Path(tools)/'rdsquashfs'),'-c',path,str(td/'rf.sqfs')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
            assert sha(p.stdout)==EXPECTED[key],(key,sha(p.stdout)); (td/outname).write_bytes(p.stdout); print(f'[PASS] {key} identity')
        bdp=(td/'bdpprog').read_bytes(); assert bdp[0xF5E90C:0xF5E910]==bytes.fromhex('00 00 A0 E1'); print('[PASS] CLI direct-TX ARM NOP preimage/postimage')
        p=subprocess.run([str(Path(tools)/'sqfsdiff'),'-a',str(r3rf),'-b',str(td/'rf.sqfs')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        assert p.returncode==1 and p.stdout.strip()=='regular file /usr/local/bin/bdpprog differs',(p.returncode,p.stdout,p.stderr)
        print('[PASS] SquashFS semantic diff only bdpprog')
    print('[PASS] ALL OFFLINE AUDIT CHECKS')
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
