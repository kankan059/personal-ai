import urllib.request as u,time,pathlib
for name,size in [('kokoro-v1.0.int8.onnx',92361271),('voices-v1.0.bin',28214398)]:
 for i in range(6):
  try:
   b=u.urlopen('https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+name+'?x='+str(i),timeout=120).read()
   assert len(b)==size
   pathlib.Path(name).write_bytes(b)
   break
  except Exception as e: print(e,flush=True);time.sleep(1)
 else: raise RuntimeError(name)
