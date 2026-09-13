#!/usr/bin/env python3
from pathlib import Path
import hashlib, subprocess, sys, tarfile, tempfile

R3_RF_SHA = "446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b"
R3_BDP_SHA = "b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b"
OUT_BDP_SHA = "0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503"
OUT_RF_SHA = "fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08"
PATCH_OFF = 0x00F5E90C
PRE = bytes.fromhex("01 00 00 0A")
POST = bytes.fromhex("00 00 A0 E1")

def sha(b): return hashlib.sha256(b).hexdigest()

def run(cmd, **kw):
    p = subprocess.run(cmd, **kw)
    if p.returncode != 0:
        raise SystemExit(f"command failed rc={p.returncode}: {' '.join(map(str, cmd))}")
    return p

def main(r3_rootfs, tools_dir, out_rootfs):
    r3_rootfs = Path(r3_rootfs)
    tools = Path(tools_dir)
    out_rootfs = Path(out_rootfs)
    src = r3_rootfs.read_bytes()
    if sha(src) != R3_RF_SHA:
        raise SystemExit(f"wrong R3 rootfs sha256={sha(src)}")

    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        tar_path = td / "r3.tar"
        with tar_path.open("wb") as f:
            run([str(tools/"sqfs2tar"), "-r", ".", str(r3_rootfs)], stdout=f)

        # Preserve the tar's metadata/hardlink representation and patch only the
        # equal-size 4-byte ARM instruction inside the existing bdpprog member.
        tar_bytes = bytearray(tar_path.read_bytes())
        with tarfile.open(tar_path, "r:") as tf:
            members = [m for m in tf.getmembers() if m.name.lstrip("./") == "usr/local/bin/bdpprog"]
            if len(members) != 1:
                raise SystemExit(f"bdpprog tar member count={len(members)}")
            m = members[0]
            bdp = bytes(tar_bytes[m.offset_data:m.offset_data+m.size])
            if sha(bdp) != R3_BDP_SHA:
                raise SystemExit(f"wrong R3 bdpprog sha256={sha(bdp)}")
            if bdp[PATCH_OFF:PATCH_OFF+4] != PRE:
                raise SystemExit(f"patch preimage mismatch: {bdp[PATCH_OFF:PATCH_OFF+4].hex()}")
            tar_bytes[m.offset_data+PATCH_OFF:m.offset_data+PATCH_OFF+4] = POST
            patched = bytes(tar_bytes[m.offset_data:m.offset_data+m.size])
            if sha(patched) != OUT_BDP_SHA:
                raise SystemExit(f"patched bdpprog sha256={sha(patched)}")
        tar_path.write_bytes(tar_bytes)

        with tar_path.open("rb") as f:
            run([str(tools/"tar2sqfs"), "-f", "-c", "gzip", "-b", "131072", str(out_rootfs)], stdin=f)

        out = out_rootfs.read_bytes()
        if sha(out) != OUT_RF_SHA:
            raise SystemExit(f"0259 rootfs sha256={sha(out)}")

        p = subprocess.run([str(tools/"sqfsdiff"), "-a", str(r3_rootfs), "-b", str(out_rootfs)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        expected = "regular file /usr/local/bin/bdpprog differs"
        if p.returncode != 1 or p.stdout.strip() != expected:
            raise SystemExit(f"unexpected sqfsdiff rc={p.returncode}\nstdout={p.stdout}\nstderr={p.stderr}")

        p = run([str(tools/"rdsquashfs"), "-c", "/usr/local/bin/bdpprog", str(out_rootfs)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if sha(p.stdout) != OUT_BDP_SHA:
            raise SystemExit("embedded patched bdpprog identity mismatch")

    print(f"rootfs size={out_rootfs.stat().st_size} sha256={sha(out_rootfs.read_bytes())}")
    print(f"bdpprog sha256={OUT_BDP_SHA}")
    print("sqfsdiff: regular file /usr/local/bin/bdpprog differs")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: build_rootfs_0259.py rootfs_r3.sqfs squashfs-tools-ng-dir rootfs_0259.sqfs")
    main(*sys.argv[1:])
