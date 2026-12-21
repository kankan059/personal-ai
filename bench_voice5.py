import sys,time
sys.path[:0]=['deps','voice5deps','vocaldeps']
import speaker, numpy as np
from ctypes import *
def peak():
    m=(c_size_t*12)()
    windll.psapi.GetProcessMemoryInfo(c_void_p(-1),byref(m),sizeof(m))
    return round(m[1]/1048576)
line='अरे भाई, आज का coding challenge पूरा हुआ?'
start=time.perf_counter()
if sys.argv[1]=='Kokoro':
    def run(n):return speaker.render(line)
    runs=[0,0,0]
else:
    from supertonic import TTS
    t=TTS(model_dir='voice5',auto_download=False,intra_op_num_threads=4,inter_op_num_threads=1)
    style=t.get_voice_style(voice_name='F1')
    def run(n):return t.synthesize(line,voice_style=style,lang='hi',total_steps=n)[0],t.sample_rate
    runs=[5,5,5,12,12]
for n in runs:
    a,s=run(n)
    assert np.isfinite(a).all() and np.max(abs(a))>.001
    print(sys.argv[1],n,round(time.perf_counter()-start,2),round(a.size/s,2),s,peak(),flush=True)
    start=time.perf_counter()
