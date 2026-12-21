import sys,time,statistics
sys.path.insert(0,'deps')
import openvino as ov,numpy as np
c=ov.Core()
for device in ('CPU','GPU','NPU'):
 try:
    m=c.read_model('voice5/onnx/vocoder.onnx')
    m.reshape([1,144,64])
    t=time.monotonic()
    p=c.compile_model(m,device,{'INFERENCE_NUM_THREADS':4} if device=='CPU' else {})
    print(device,'load',time.monotonic()-t,flush=True)
    x=np.random.default_rng(3).normal(size=(1,144,64)).astype('float32')
    times=[]
    for i in range(6):
        t=time.monotonic()
        y=p([x])[0].copy()
        times.append(time.monotonic()-t)
    if device=='CPU':base=y
    print(device,y.shape,statistics.median(times[1:]),np.corrcoef(base.flatten(),y.flatten())[0,1],flush=True)
 except Exception as e:print(str(e)[:250])
