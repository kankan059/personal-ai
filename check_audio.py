import sys,wave,time
sys.path.insert(0,'deps')
import speaker as s,numpy as np,brain
from pathlib import Path
assert 'haha' not in s.clean('Haha, ha ha! 😂 smile emoji 😃').lower()
print(repr(s.clean('Hello! Ha ha! 😂 smile emoji 😃')))
samples=['अभी कितनी RAM free है?', 'What are you doing?', 'Python में list क्या होती है?']
if '--recognize' in sys.argv:
    from speech import Ear
    e=Ear()
    print(e.device,flush=True)
for x in samples+['मैं मीरा हूँ। बताओ भाई, आज क्या प्लान है?',brain.reply('joke')]:
    t=time.perf_counter()
    a,sr=s.render(s.clean(x))
    print(x,round(time.perf_counter()-t,2),len(a)/sr,flush=True)
    if '--recognize' in sys.argv and x in samples:
        t=time.perf_counter()
        audio=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a)
        print(e.options(audio,'mix'),round(time.perf_counter()-t,2),flush=True)
    if x.startswith('मैं'):
        with wave.open('giggle.wav') as g:
            end=np.frombuffer(g.readframes(g.getnframes()),np.int16)
        with wave.open('Mira-preview.wav','wb') as o:
            o.setparams((1,2,sr,0,'NONE',''))
            o.writeframes((np.clip(a,-1,1)*30000).astype(np.int16).tobytes()+end.tobytes())
