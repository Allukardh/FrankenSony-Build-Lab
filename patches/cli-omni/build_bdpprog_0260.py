#!/usr/bin/env python3
from pathlib import Path
import hashlib,sys
BASE_SHA='0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503'
OUT_SHA='2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186'
PATCHES=[
('usb_print',0x00F5E4B8,bytes.fromhex('0f 00 2d e9 13 40 2d e9 5c 40 9f e5 14 30 8d e2 00 10 94 e5 10 20 9d e5 00 00 51 e3 04 30 8d e5 0a 00 00 ba 01 1a a0 e3 40 00 9f e5 84 18 00 eb 38 00 9f e5 00 40 94 e5 17 18 00 eb 2c 10 9f e5 00 20 a0 e1 04 00 a0 e1 9e 60 d5 eb 03 00 00 ea 02 10 a0 e1 00 00 a0 e3 03 20 a0 e1'),bytes.fromhex('0f 00 2d e9 13 40 2d e9 5c 40 9f e5 14 30 8d e2 10 20 9d e5 01 1a a0 e3 50 00 9f e5 88 18 00 eb 48 00 9f e5 00 40 94 e5 00 00 54 e3 05 00 00 ba 19 18 00 eb 34 10 9f e5 00 20 a0 e1 04 00 a0 e1 a0 60 d5 eb 01 00 00 ea 20 00 9f e5 d5 00 00 eb 1c 40 bd e8 10 d0 8d e2 1e ff 2f e1')),
('omni_toggle',0x00F75B40,bytes.fromhex('54 00 9f 05 10 00 00 0a'),bytes.fromhex('05 40 a0 03 0e 00 00 0a')),
('omni_right5_enable',0x00F75B54,bytes.fromhex('01 00 00 0a'),bytes.fromhex('00 00 a0 e1')),
('omni_direct_elevate',0x00F75B74,bytes.fromhex('f3 ad ff eb'),bytes.fromhex('00 00 a0 e3')),
('acl_early_right0_universal',0x00F76A08,bytes.fromhex('02 00 53 e1 3a 00 00 3a 04 00 53 e3 38 00 00 0a 05 00 53 e3 36 00 00 0a 06 00 53 e3 34 00 00 0a'),bytes.fromhex('00 00 52 e3 05 00 00 0a 02 00 53 e1 38 00 00 3a 04 00 53 e3 01 00 00 3a 06 00 53 e3 34 00 00 9a')),
('acl_late_right0_universal',0x00F76CB8,bytes.fromhex('01 00 52 e1 2e 00 00 3a 04 00 52 e3 2c 00 00 0a 05 00 52 e3 2a 00 00 0a 06 00 52 e3 28 00 00 0a'),bytes.fromhex('00 00 51 e3 05 00 00 0a 01 00 52 e1 2c 00 00 3a 04 00 52 e3 01 00 00 3a 06 00 52 e3 28 00 00 9a')),
('omni_name',0x016E71FF,b'sumtk\0',b'omni\0\0'),
('frank_omni_name',0x016E72F7,b'supervisor\0',b'FRANK_OMNI\0'),
('whoami_class5',0x018B7D5C,(7).to_bytes(4,'little'),(5).to_bytes(4,'little')),
('omni_class5',0x018B7D8C,(7).to_bytes(4,'little'),(5).to_bytes(4,'little')),
]
def sha(b): return hashlib.sha256(b).hexdigest()
def main(inp,outp):
    b=bytearray(Path(inp).read_bytes())
    if sha(b)!=BASE_SHA: raise SystemExit(f'wrong accepted-0259 bdpprog sha256={sha(b)}')
    for name,off,pre,post in PATCHES:
        got=bytes(b[off:off+len(pre)])
        if got!=pre: raise SystemExit(f'{name} preimage mismatch at 0x{off:x}: {got.hex()} != {pre.hex()}')
        if len(pre)!=len(post): raise SystemExit(f'{name}: unequal patch length')
        b[off:off+len(post)]=post
    if sha(b)!=OUT_SHA: raise SystemExit(f'final bdpprog sha256={sha(b)} expected={OUT_SHA}')
    Path(outp).write_bytes(b)
    print(f'bdpprog size={len(b)} sha256={sha(b)}')
    for name,off,pre,post in PATCHES: print(f'{name}: 0x{off:08x} len={len(pre)}')
if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('usage: build_bdpprog_0260.py accepted_0259_bdpprog out_bdpprog')
    main(*sys.argv[1:])
