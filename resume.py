import urllib.request as u,hashlib,pathlib,json,time,concurrent.futures as cf
repo='OpenVINO/whisper-small-fp16-ov'
base=pathlib.Path('whisper-small')
def retry(fn):
 for i in range(12):
  try:return fn()
  except Exception as e:
   if i in (1,6):print(e,flush=True)
   time.sleep(1)
 raise IOError('Network failure')
r=retry(lambda:json.load(u.urlopen('https://huggingface.co/api/models/'+repo+'?blobs=true',timeout=20)))
def fetch(item):
 f,start,end=item
 name=f['rfilename']
 p=base/(name+'.part'+str(start))
 if p.exists() and p.stat().st_size==end-start+1:return
 def load():
  headers={'Range':f'bytes={start}-{end}'} if f['size']>chunk else {}
  req=u.Request(f"https://huggingface.co/{repo}/resolve/{r['sha']}/{name}?part={start}&x={time.time_ns()}",headers=headers)
  with u.urlopen(req,timeout=35) as res:
   if headers and res.status!=206:raise IOError('No range support')
   data=res.read()
   assert len(data)==end-start+1
   p.write_bytes(data)
 retry(load)
chunk=6000000
files=[f for f in r['siblings'] if f['rfilename'].endswith(('.bin','.xml','.json','.txt'))]
jobs=[]
for f in files:
 name=f['rfilename']
 p=base/name
 if p.exists() and p.stat().st_size==f['size']:continue
 for start in range(0,f['size'],chunk):jobs.append((f,start,min(f['size'],start+chunk)-1))
with cf.ThreadPoolExecutor(5) as pool:
 for i,_ in enumerate(pool.map(fetch,jobs)):
  if i%10==0:print(i+1,'/',len(jobs),flush=True)
for f in files:
 name=f['rfilename']
 p=base/name
 parts=[base/(name+'.part'+str(n)) for n in range(0,f['size'],chunk)]
 if all(z.exists() for z in parts):
  with p.open('wb') as stream:
   for z in parts:stream.write(z.read_bytes())
 assert p.stat().st_size==f['size']
 if 'lfs' in f:
  with p.open('rb') as h:assert hashlib.file_digest(h,'sha256').hexdigest()==f['lfs']['sha256']
 for z in parts:z.unlink(missing_ok=True)
print('verified')
