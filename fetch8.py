from pathlib import Path
import urllib.request as u,concurrent.futures as cf,time,hashlib,json
def get(url,headers={}):
 for i in range(7):
    try:
        with u.urlopen(u.Request(url,headers=headers),timeout=75) as r:
            if headers and (r.status!=206 or not r.headers.get('Content-Range','').startswith(headers['Range'].replace('=',' ')+'/')):raise ValueError('range error')
            return r.read()
    except Exception as e:
        if i==6:raise
        time.sleep(1+i)
for folder,model in [('vision8q','Qwen3-VL-2B-Instruct-int4-ov'),('vision8i','InternVL2-1B-int4-ov')]:
 base='https://huggingface.co/OpenVINO/'+model
 info=json.loads(get(base.replace('.co/','.co/api/models/')+'?blobs=true'))
 for file in info['siblings']:
    name=file['rfilename']
    if not name.endswith('.bin') or '/' in name:continue
    path=Path(folder)/name
    if path.exists() and path.stat().st_size==file['size']:continue
    size=file['size']
    print(name,size,flush=True)
    url=base+'/resolve/main/'+name+'?download=true'
    def part(start):
        end=min(size,start+16*1024**2)-1
        data=get(url,{'Range':f'bytes={start}-{end}'})
        assert len(data)==end-start+1
        with tmp.open('r+b') as f:f.seek(start);f.write(data)
    tmp=path.with_suffix('.chunks')
    tmp.touch()
    with cf.ThreadPoolExecutor(6) as pool:list(pool.map(part,range(0,size,16*1024**2)))
    with tmp.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==file['lfs']['sha256']
    if not path.exists():tmp.rename(path)
    else:tmp.unlink()
    print('verified',flush=True)
