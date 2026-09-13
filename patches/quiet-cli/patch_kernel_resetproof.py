#!/usr/bin/env python3
from pathlib import Path
import binascii, gzip, hashlib, struct, sys, zlib

PITIT_MAGIC = bytes([0x69, 0x54, 0x49, 0x50]) * 2
PITIT_END = 0x69544950
BIT_END = 0x8530EFEF
KERNEL_ID = 14

EXPECTED_INPUT_4_SHA = "db9ccdae3c0678a6e2f9ed0468b286bcc1e23de5f7b43754abd7874d681ba343"
EXPECTED_BASE_KERNEL_SHA = "b059b3abf1a869552e3a66ec892395a9d4dbe971d57aab067503eef856b95b59"
EXPECTED_BASE_UNCOMP_SHA = "6dbd049f1c86e1954480385441b3852ace0366f7aa303e814ff748213cd179db"
EXPECTED_OUTPUT_KERNEL_SHA = "1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb"
EXPECTED_OUTPUT_4_SHA = "50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9"

KBASE = 0xC0008000
PATCHES = [
    (0xC0008734 - KBASE, bytes.fromhex("01 20 13 E2"), bytes.fromhex("01 20 B0 E3"),
     "ANDS r2,r3,#1 -> MOVS r2,#1 (force global log disabled)"),
    (0xC000875C - KBASE, bytes.fromhex("02 00 13 E3"), bytes.fromhex("00 00 13 E3"),
     "TST r3,#2 -> TST r3,#0 (force CLI input enabled)"),
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def bit_rows(four):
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
    bit = first[4]
    q = bit + 20
    out = []
    while u32(four, q) != BIT_END:
        out.append(struct.unpack_from("<IIIII", four, q))
        q += 20
    return out


def xor_u32_prefix(buf, end):
    if end % 4:
        raise ValueError("unaligned inner XOR range")
    x = 0
    for o in range(0, end, 4):
        x ^= struct.unpack_from("<I", buf, o)[0]
    return x


def patch_uimage(kern):
    if sha(kern) != EXPECTED_BASE_KERNEL_SHA:
        raise ValueError(f"unexpected base kernel sha256={sha(kern)}")

    magic, hcrc, ts, dsize, load, entry, dcrc = struct.unpack_from(">7I", kern, 0)
    if magic != 0x27051956 or len(kern) != 64 + dsize:
        raise ValueError("invalid uImage")

    hdr = bytearray(kern[:64])
    struct.pack_into(">I", hdr, 4, 0)
    if (binascii.crc32(hdr) & 0xFFFFFFFF) != hcrc:
        raise ValueError("base uImage header CRC mismatch")

    data = bytearray(kern[64:])
    if (binascii.crc32(data) & 0xFFFFFFFF) != dcrc:
        raise ValueError("base uImage data CRC mismatch")
    if u32(data, 0x24) != 0x016F2818 or u32(data, 0x2C) != len(data):
        raise ValueError("unexpected ARM zImage header")

    gzoff = data.find(b"\x1f\x8b\x08")
    if gzoff < 0:
        raise ValueError("gzip member not found")
    dobj = zlib.decompressobj(31)
    unc = dobj.decompress(bytes(data[gzoff:])) + dobj.flush()
    old_gz_len = len(data[gzoff:]) - len(dobj.unused_data)
    if sha(unc) != EXPECTED_BASE_UNCOMP_SHA:
        raise ValueError(f"unexpected decompressed kernel sha256={sha(unc)}")

    newunc = bytearray(unc)
    allowed = set()
    for off, pre, post, desc in PATCHES:
        if newunc[off:off+4] != pre:
            raise ValueError(f"preimage mismatch for {desc}: {newunc[off:off+4].hex()}")
        newunc[off:off+4] = post
        allowed.update(range(off, off + 4))
    changed = [i for i, (a, b) in enumerate(zip(unc, newunc)) if a != b]
    if not changed or not set(changed) <= allowed:
        raise ValueError("unexpected decompressed-kernel delta")

    mtime = struct.unpack_from("<I", data, gzoff + 4)[0]
    ngz = bytearray(gzip.compress(bytes(newunc), compresslevel=9, mtime=mtime))
    ngz[:10] = data[gzoff:gzoff+10]  # preserve exact original gzip header
    if len(ngz) > old_gz_len:
        raise ValueError(f"new gzip does not fit fixed input window: {len(ngz)} > {old_gz_len}")
    if zlib.decompress(bytes(ngz), 31) != bytes(newunc):
        raise ValueError("new gzip self-check failed")

    # Keep piggy_data_end / zImage linker tail at the original addresses.
    old_tail = bytes(data[gzoff + old_gz_len:])
    data[gzoff:gzoff + old_gz_len] = ngz + b"\x00" * (old_gz_len - len(ngz))
    if bytes(data[gzoff + old_gz_len:]) != old_tail:
        raise ValueError("zImage linker tail moved/changed")

    new_dcrc = binascii.crc32(data) & 0xFFFFFFFF
    oh = bytearray(kern[:64])
    struct.pack_into(">I", oh, 24, new_dcrc)
    struct.pack_into(">I", oh, 4, 0)
    new_hcrc = binascii.crc32(oh) & 0xFFFFFFFF
    struct.pack_into(">I", oh, 4, new_hcrc)
    out = bytes(oh) + bytes(data)

    if len(out) != len(kern) or sha(out) != EXPECTED_OUTPUT_KERNEL_SHA:
        raise ValueError(f"unexpected output kernel sha256={sha(out)}")

    return out, old_gz_len, len(ngz), new_hcrc, new_dcrc, changed


def main(inp, outp):
    src = bytearray(Path(inp).read_bytes())
    if sha(src) != EXPECTED_INPUT_4_SHA:
        raise SystemExit(f"wrong CLI-only 4.bin sha256={sha(src)}")

    rows = bit_rows(src)
    kr = [r for r in rows if r[0] == KERNEL_ID]
    if len(kr) != 1:
        raise ValueError(f"kernel BIT row count={len(kr)}")
    _, koff, ksize, _, _ = kr[0]
    kernel = bytes(src[koff:koff+ksize])
    newk, oldgz, newgz, hcrc, dcrc, changed = patch_uimage(kernel)
    src[koff:koff+ksize] = newk

    L = len(src)
    if src[L-16:L-12] != b"XoRS" or src[L-8:L-4] != b"SRoX":
        raise ValueError("4.bin XOR markers missing")
    inner = xor_u32_prefix(src, L - 64)
    struct.pack_into("<I", src, L - 12, inner)

    final = bytes(src)
    if sha(final) != EXPECTED_OUTPUT_4_SHA:
        raise ValueError(f"unexpected reset-proof 4.bin sha256={sha(final)}")
    Path(outp).write_bytes(final)

    print(f"kernel BIT id={KERNEL_ID} off=0x{koff:x} size={ksize}")
    print(f"kernel sha256={sha(newk)}")
    print(f"gzip fixed window={oldgz}; new member={newgz}; zero pad={oldgz-newgz}")
    print(f"uImage HCRC=0x{hcrc:08X} DCRC=0x{dcrc:08X}")
    print(f"changed decompressed byte offsets={[hex(x) for x in changed]}")
    print(f"4.bin inner XOR-u32=0x{inner:08X}")
    print(f"4.bin sha256={sha(final)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: patch_kernel_resetproof.py 4_0259_cli.bin 4_0259_resetproof.bin")
    main(sys.argv[1], sys.argv[2])
