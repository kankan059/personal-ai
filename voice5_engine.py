"""Mira V5 offline speech. No model downloads at runtime."""
import re,sys,threading
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'voice5deps'))
MODES={'Balanced':5,'Quality':12}
_lock=threading.Lock()
_model=None
_styles={}

def release():
    global _model
    with _lock:
        _styles.clear()
        _model=None

def synth(line,mode,tone,words,voice):
    global _model
    from supertonic import TTS
    with _lock:
        if _model is None:
            _model=TTS(model_dir=ROOT/'voice5',auto_download=False,
                       intra_op_num_threads=4,inter_op_num_threads=1)
            from arc81 import Arc
            _model.model.vocoder_ort=Arc(_model.model.vocoder_ort,ROOT/'voice5/onnx/vocoder.onnx')
        if voice not in _styles:
            _styles[voice]=_model.get_voice_style(voice_name=voice)
        if re.search(r'(?i)\b(bhai|kya|hoon|tum|hain|kaise|mujhe|raha|karo|yaad|mein)\b',line):
            line=re.sub('[a-zA-Z]+',lambda m:words.get(m[0].lower(),m[0]),line)
        lang='hi' if re.search(r'[\u0900-\u097f]',line) else 'en'
        speed={'gentle':.94,'bright':1.06,'warm':1.0}[tone]
        audio,_=_model.synthesize(line,voice_style=_styles[voice],lang=lang,
                total_steps=MODES[mode],speed=speed)
        return audio.flatten(),_model.sample_rate

from itertools import cycle
_clips=cycle((2,1))

def chuckle(sr):
    import soundfile as sf
    index=next(_clips)
    path=ROOT/f'voice5/laugh{index}.mp3'
    if not path.exists():return
    a,rate=sf.read(path,dtype='float32',always_2d=True)
    if index==1:a=a[int(rate*1.60):int(rate*2.86)]
    a=a.mean(axis=1)
    a*=.32/max(.01,np.max(abs(a)))
    if rate!=sr:
        a=np.interp(np.arange(0,len(a),rate/sr),np.arange(len(a)),a).astype('float32')
    n=min(len(a)//2,sr//20)
    if n:
        a[:n]*=np.linspace(0,1,n)
        a[-n:]*=np.linspace(1,0,n)
        yield a
