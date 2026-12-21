import sys,wave
sys.path[:0]=['deps','vocaldeps']
import numpy as np
from voice_gate import Gate,uncertain
g=Gate()
def feed(data):
    g.reset()
    data=np.concatenate([np.zeros(8000),data,np.zeros(20000)])
    for i in range(0,len(data)-511,512):
        if g.push(data[i:i+512]):return g.audio()
assert uncertain('Thank you.') and uncertain('Thanks for watching!') and not uncertain('Thank you for the book.')
for data in (np.zeros(64000),np.random.default_rng(42).normal(0,.005,64000),.01*np.sin(np.arange(64000)*2*np.pi*60/16000)):
    assert feed(data) is None
print('Silence, noise, hum rejected')
with wave.open('sample.wav') as f:
    x=np.frombuffer(f.readframes(f.getnframes()),np.int16)/32768
for gain in (.01,1):
    assert feed(x*gain) is not None
print('Soft and normal speech detected')
if '--voice' in sys.argv:
    import speaker
    from speech import Ear
    ear=Ear()
    with wave.open('Mira-English.wav','wb') as out:
        out.setparams((1,2,24000,0,'NONE',''))
        for text in ['My bag is red.', 'What colour is my bag?', 'I bought a blue notebook for my sister.']:
            a,sr=speaker.render(text)
            out.writeframes((np.clip(a,-1,1)*31000).astype(np.int16).tobytes()+bytes(18000))
            audio=feed(np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a)*.025)
            print(ear.device,ear.options(audio,'en'),flush=True)
