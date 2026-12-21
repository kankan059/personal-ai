import sys,time,wave
sys.path.insert(0,'deps')
import speaker as s, numpy as np, sounddevice as sd
msg="सुनो भाई, एक छोटा सा टेस्ट करते हैं। Can you hear me clearly? अगर ये आखिरी लाइन सुनाई दे रही है, तो पूरी बात पहुँच गई।"
assert s.lines(s.clean('A long sentence. '*75+'The final sentence.'))[-1]=='The final sentence.'
with wave.open('Mira-warm.wav','wb') as f:
    f.setparams((1,2,24000,0,'NONE',''))
    for buf in s.chunks(msg):
        f.writeframes((np.clip(buf,-1,1)*31000).astype(np.int16).tobytes())
        print('samples',len(buf),flush=True)
if '--play' in sys.argv:
    t=time.perf_counter()
    s.play(msg,lambda:print('started',time.perf_counter()-t,flush=True))
    print('drained',time.perf_counter()-t,flush=True)
