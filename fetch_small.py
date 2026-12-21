import urllib.request as u,json,pathlib,time,hashlib
from concurrent.futures import ThreadPoolExecutor
repo='OpenVINO/whisper-small-fp16-ov'
r=json.load(u.urlopen('https://huggingface.co/api/models/'+repo+'?blobs=true'))
def get(f):
 n=f['rfilename']
 if not n.endswith(('.json','.bin','.xml','.txt')):return
 p=pathlib.Path('whisper-small',n)
 for i in range(6):
  try:
   b=p.read_bytes() if p.exists() and p.stat().st_size==f['size'] else u.urlopen(f"https://huggingface.co/{repo}/resolve/{r['sha']}/{n}?download=true&retry={i}",timeout=180).read()
   assert len(b)==f['size']
   if 'lfs' in f:assert hashlib.sha256(b).hexdigest()==f['lfs']['sha256']
   p.write_bytes(b)
   return
  except Exception as e:print(n,e,flush=True);time.sleep(1)
 raise RuntimeError(n)
list(ThreadPoolExecutor(2).map(get,r['siblings']))
