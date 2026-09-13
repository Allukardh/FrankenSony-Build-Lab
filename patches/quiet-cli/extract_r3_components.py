#!/usr/bin/env python3
from pathlib import Path
import hashlib, struct, sys, zipfile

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
BASE_ZIP_SHA = "54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0"
BASE_4_SHA = "06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53"
BASE_RF_SHA = "446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b"
PITIT_MAGIC = bytes([0x69, 0x54, 0x49, 0x50]) * 2
PITIT_END = 0x69544950
BIT_END = 0x8530EFEF
ROOTFS_ID = 17
SIZE_OFF = 92

def sha(b): return hashlib.sha256(b).hexdigest()
def u32(b, o): return struct.unpack_from("<I", b, o)[0]

def outer_entries(dec):
    if u32(dec, SIZE_OFF) != len(dec):
        raise ValueError("outer size mismatch")
    out = []
    for o in range(160, 300, 8):
        off, size = struct.unpack_from("<II", dec, o)
        if size:
            out.append((o, off, size))
    return out

def extract_rootfs(four):
    start = len(four) - len(four) // 20
    pitit = four.find(PITIT_MAGIC, start)
    if pitit < 0:
        raise ValueError("PITIT not found")
    q = pitit + 16
    first = None
    while u32(four, q) != PITIT_END:
        vals = struct.unpack_from("<IIIIIIII", four, q)
        if first is None:
            first = vals
        q += 32
    if first is None:
        raise ValueError("empty PITIT")
    bit = first[4]
    q = bit + 20
    while u32(four, q) != BIT_END:
        pid, off, size, oitp, binfo = struct.unpack_from("<IIIII", four, q)
        if pid == ROOTFS_ID:
            return off, four[off:off+size]
        q += 20
    raise ValueError("rootfs id17 not found")

def main(base_zip, outdir):
    base_zip = Path(base_zip)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rawzip = base_zip.read_bytes()
    if sha(rawzip) != BASE_ZIP_SHA:
        raise SystemExit(f"wrong R3 zip sha256={sha(rawzip)}")
    with zipfile.ZipFile(base_zip) as z:
        mainraw = z.read("UPDATE/MSB16-FW.BIN")
    dec = mainraw.translate(SUBST)
    tails = [e for e in outer_entries(dec) if e[1] + e[2] == len(dec)]
    if len(tails) != 1:
        raise ValueError(f"outer tail count={len(tails)}")
    _, off4, size4 = tails[0]
    four = dec[off4:off4+size4]
    if sha(four) != BASE_4_SHA:
        raise ValueError(f"4.bin sha mismatch {sha(four)}")
    rf_off, rootfs = extract_rootfs(four)
    if sha(rootfs) != BASE_RF_SHA:
        raise ValueError(f"rootfs sha mismatch {sha(rootfs)}")
    (outdir / "4_r3.bin").write_bytes(four)
    (outdir / "rootfs_r3.sqfs").write_bytes(rootfs)
    print(f"4.bin     size={len(four)} sha256={sha(four)}")
    print(f"rootfs    off=0x{rf_off:x} size={len(rootfs)} sha256={sha(rootfs)}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: extract_r3_components.py UPDATA_M16R0258_CLEAN_ROOT_R3.zip outdir")
    main(sys.argv[1], sys.argv[2])
