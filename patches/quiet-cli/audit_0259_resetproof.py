#!/usr/bin/env python3
from pathlib import Path
import binascii, hashlib, struct, subprocess, sys, tempfile, zipfile, zlib

SUBST=bytes.fromhex(
"E8 4D 63 F4 F8 A9 21 9C C7 82 CD E3 C1 CE C0 FA E7 D6 96 46 12 03 14 33 ED 10 EC 69 16 E0 28 30 "
"77 0E 3D EF 36 4C 18 EB 41 89 64 8A 70 0C 23 A3 79 6D 75 7E 1A 2D 01 91 88 CB FC 8B FD 94 0A 39 "
"BC 98 87 BB C2 9B 81 1C 4B A6 58 59 45 57 8C 7B 5A 56 08 73 65 EE 2A 25 B0 5B 55 B2 B8 1E EA C5 "
"6A 40 86 5C 3C 54 BF F6 A8 F2 06 4A FE C4 32 8D F0 5D 35 53 D7 BD BA 20 2F CA E1 CC A4 44 85 DE "
"DB 5E 27 52 6E 38 04 66 D0 92 D3 C6 7D 71 DA 2C 9A 49 8E 80 13 5F 11 51 15 22 CF AC 0F D5 FF 3F "
"17 AD D8 D9 AB 02 6B 0D DF F1 84 3B 78 19 76 60 50 DC C3 B5 43 0B 95 97 67 D4 29 F7 E4 1B AE 48 "
"B1 8F 24 7A 74 FB 34 09 00 31 9F 61 4F B6 A0 A7 B4 9E 1D AA F9 BE 37 2E B9 6F A5 83 A1 93 07 E2 "
"7F 3E F3 99 62 4E E9 C8 6C 68 1F 47 42 26 9D E5 7C 72 3A 2B E6 F5 D2 90 05 D1 DD C9 AF B7 A2 B3")
PITIT_MAGIC=bytes([0x69,0x54,0x49,0x50])*2
PITIT_END=0x69544950
BIT_END=0x8530EFEF
BASE_ZIP_SHA="54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0"
FINAL_ZIP_SHA="05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3"
FINAL_ZIP_MD5="497963adfac1c4645fc41dabe97c3a4f"
KBASE=0xC0008000
PATCHES=[
 (0x734,bytes.fromhex("01 20 13 E2"),bytes.fromhex("01 20 B0 E3")),
 (0x75C,bytes.fromhex("02 00 13 E3"),bytes.fromhex("00 00 13 E3")),
]

def sha(b): return hashlib.sha256(b).hexdigest()
def md5(b): return hashlib.md5(b).hexdigest()
def de(b): return b.translate(SUBST)
def u32(b,o): return struct.unpack_from("<I",b,o)[0]
def xor64(b):
    x=0
    for o in range(0,len(b)//8*8,8): x ^= struct.unpack_from("<Q",b,o)[0]
    return x

def outer4(raw):
    d=de(raw)
    if struct.unpack_from("<I",d,92)[0]!=len(d): raise ValueError("outer size")
    e=[]
    for o in range(160,300,8):
        off,sz=struct.unpack_from("<II",d,o)
        if sz and off<len(d) and off+sz<=len(d): e.append((off,sz))
    t=[x for x in e if x[0]+x[1]==len(d)]
    if len(t)!=1: raise ValueError("outer tail")
    return d[t[0][0]:t[0][0]+t[0][1]]

def rows(four):
    p=four.find(PITIT_MAGIC,len(four)-len(four)//20)
    if p<0: raise ValueError("PITIT")
    q=p+16; first=None
    while u32(four,q)!=PITIT_END:
        v=struct.unpack_from("<IIIIIIII",four,q)
        if first is None: first=v
        q+=32
    q=first[4]+20; out=[]
    while u32(four,q)!=BIT_END:
        out.append(struct.unpack_from("<IIIII",four,q)); q+=20
    return out

def ungzip_kernel(k):
    magic,hcrc,ts,sz,load,entry,dcrc=struct.unpack_from(">7I",k,0)
    if magic!=0x27051956 or len(k)!=64+sz: raise ValueError("uImage")
    h=bytearray(k[:64]); struct.pack_into(">I",h,4,0)
    if (binascii.crc32(h)&0xffffffff)!=hcrc: raise ValueError("HCRC")
    data=k[64:]
    if (binascii.crc32(data)&0xffffffff)!=dcrc: raise ValueError("DCRC")
    if u32(data,0x24)!=0x016F2818 or u32(data,0x2C)!=len(data): raise ValueError("zImage header")
    go=data.find(b"\x1f\x8b\x08")
    z=zlib.decompressobj(31); unc=z.decompress(data[go:])+z.flush(); glen=len(data[go:])-len(z.unused_data)
    return unc,go,glen,data,(hcrc,dcrc,sz,load,entry)

def main(basezip,finalzip,tools):
    B=Path(basezip).read_bytes(); F=Path(finalzip).read_bytes(); tools=Path(tools)
    assert sha(B)==BASE_ZIP_SHA
    assert sha(F)==FINAL_ZIP_SHA and md5(F)==FINAL_ZIP_MD5
    with zipfile.ZipFile(basezip) as zb, zipfile.ZipFile(finalzip) as zf:
        assert zf.namelist()==zb.namelist()
        b={n:zb.read(n) for n in zb.namelist()}; f={n:zf.read(n) for n in zf.namelist()}
    for bn,ident in [("UPDATE/MSB16-FW.BIN","UPDATE/MSB16-FW.ID"),("UPDATE/MSB16-FW_MB.BIN","UPDATE/MSB16-FW_MB.ID")]:
        bd=de(f[bn]); idd=de(f[ident])
        assert bd[16:26]==b"M16.R.0259" and idd[16:26]==b"M16.R.0259"
        assert struct.unpack_from("<I",bd,92)[0]==len(bd)
        assert struct.unpack_from("<I",idd,92)[0]==len(f[bn])
        assert struct.unpack_from("<Q",idd,84)[0]==xor64(f[bn])
    b4=outer4(b["UPDATE/MSB16-FW.BIN"]); f4=outer4(f["UPDATE/MSB16-FW.BIN"])
    assert len(b4)==len(f4)==80972848
    rb,rf=rows(b4),rows(f4); assert rb==rf
    bm={r[0]:b4[r[1]:r[1]+r[2]] for r in rb}; fm={r[0]:f4[r[1]:r[1]+r[2]] for r in rf}
    assert [pid for pid in sorted(bm) if bm[pid]!=fm[pid]]==[14,17]
    L=len(f4); assert f4[L-16:L-12]==b"XoRS" and f4[L-8:L-4]==b"SRoX"
    x=0
    for o in range(0,L-64,4): x ^= struct.unpack_from("<I",f4,o)[0]
    assert u32(f4,L-12)==x==0xEA71A1B1
    with tempfile.TemporaryDirectory() as td:
        a=Path(td)/"a.sqfs"; c=Path(td)/"c.sqfs"; a.write_bytes(bm[17]); c.write_bytes(fm[17])
        p=subprocess.run([str(tools/"sqfsdiff"),"-a",str(a),"-b",str(c)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        assert p.returncode==1 and p.stdout.strip()=="regular file /usr/local/bin/bdpprog differs"
        ob=subprocess.run([str(tools/"rdsquashfs"),"-c","/usr/local/bin/bdpprog",str(a)],stdout=subprocess.PIPE,check=True).stdout
        nb=subprocess.run([str(tools/"rdsquashfs"),"-c","/usr/local/bin/bdpprog",str(c)],stdout=subprocess.PIPE,check=True).stdout
        assert ob[0xF5E90C:0xF5E910]==bytes.fromhex("01 00 00 0A")
        assert nb[0xF5E90C:0xF5E910]==bytes.fromhex("00 00 A0 E1")
    bu,bo,bg,bd,bmeta=ungzip_kernel(bm[14]); fu,fo,fg,fd,fmeta=ungzip_kernel(fm[14])
    assert bmeta[2:]==fmeta[2:] and bo==fo
    fixed_end=bo+bg
    assert fo+fg<=fixed_end and set(fd[fo+fg:fixed_end])=={0}
    assert bd[fixed_end:]==fd[fixed_end:]
    dif=[i for i,(a,c) in enumerate(zip(bu,fu)) if a!=c]
    allow=set()
    for off,pre,post in PATCHES:
        allow.update(range(off,off+4)); assert bu[off:off+4]==pre and fu[off:off+4]==post
    assert dif and set(dif)<=allow
    assert sha(fm[14])=="1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb"
    assert sha(f4)=="50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9"
    print("PASS final ZIP",sha(F),md5(F),len(F))
    print("PASS main+MB version/size/XOR")
    print("PASS fixed 4.bin layout; changed BIT payloads only kernel(14)+rootfs(17)")
    print("PASS rootfs semantic diff only bdpprog; direct CLI TX opcode exact")
    print("PASS uImage HCRC/DCRC, gzip decompression, fixed zImage tail")
    print("PASS decompressed kernel delta confined to VA 0xC0008734 and 0xC000875C")
    print("OFFLINE PASS / PHYSICAL FACTORY-RESET ACCEPTANCE PENDING")

if __name__=="__main__":
    if len(sys.argv)!=4: raise SystemExit("usage: audit_0259_resetproof.py base_r3.zip final_0259.zip squashfs_tools_dir")
    main(*sys.argv[1:])
