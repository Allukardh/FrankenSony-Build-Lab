#!/usr/bin/env python3
from pathlib import Path
import hashlib,subprocess,sys,tarfile,tempfile
BASE_RF_SHA='fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08'
BASE_BDP_SHA='0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503'
NEW_BDP_SHA='2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186'
OUT_RF_SHA='5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755'
def sha(b): return hashlib.sha256(b).hexdigest()
def run(cmd,**kw):
 p=subprocess.run(cmd,**kw)
 if p.returncode!=0: raise SystemExit(f'command failed rc={p.returncode}: {cmd}')
 return p
def main(base_rf,new_bdp,tools_dir,out_rf):
 base_rf=Path(base_rf); new_bdp=Path(new_bdp); tools=Path(tools_dir); out_rf=Path(out_rf)
 if sha(base_rf.read_bytes())!=BASE_RF_SHA: raise SystemExit('wrong accepted-0259 rootfs')
 nb=new_bdp.read_bytes()
 if sha(nb)!=NEW_BDP_SHA: raise SystemExit('wrong corrected 0260 bdpprog')
 with tempfile.TemporaryDirectory() as td_s:
  td=Path(td_s); tar=td/'base.tar'
  with tar.open('wb') as f: run([str(tools/'sqfs2tar'),'-r','.',str(base_rf)],stdout=f)
  tb=bytearray(tar.read_bytes())
  with tarfile.open(tar,'r:') as tf:
   ms=[m for m in tf.getmembers() if m.name.lstrip('./')=='usr/local/bin/bdpprog']
   if len(ms)!=1: raise SystemExit(f'bdpprog members={len(ms)}')
   m=ms[0]; old=bytes(tb[m.offset_data:m.offset_data+m.size])
   if sha(old)!=BASE_BDP_SHA: raise SystemExit('embedded accepted-0259 bdpprog mismatch')
   if len(nb)!=m.size: raise SystemExit('bdpprog size changed')
   tb[m.offset_data:m.offset_data+m.size]=nb
  tar.write_bytes(tb)
  with tar.open('rb') as f: run([str(tools/'tar2sqfs'),'-f','-c','gzip','-b','131072',str(out_rf)],stdin=f)
  p=subprocess.run([str(tools/'sqfsdiff'),'-a',str(base_rf),'-b',str(out_rf)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  exp='regular file /usr/local/bin/bdpprog differs'
  if p.returncode!=1 or p.stdout.strip()!=exp: raise SystemExit(f'unexpected sqfsdiff rc={p.returncode}\n{p.stdout}\n{p.stderr}')
  p=run([str(tools/'rdsquashfs'),'-c','/usr/local/bin/bdpprog',str(out_rf)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  if sha(p.stdout)!=NEW_BDP_SHA: raise SystemExit('embedded corrected bdpprog mismatch')
 out_hash=sha(out_rf.read_bytes())
 if out_hash!=OUT_RF_SHA: raise SystemExit(f'non-canonical corrected rootfs sha256={out_hash}')
 print(f'rootfs size={out_rf.stat().st_size} sha256={out_hash}')
 print('sqfsdiff: regular file /usr/local/bin/bdpprog differs')
if __name__=='__main__':
 if len(sys.argv)!=5: raise SystemExit('usage: build_rootfs_0260.py accepted_0259_rootfs corrected_0260_bdpprog tools_dir out_rootfs')
 main(*sys.argv[1:])
