import numpy as np, openvino as ov, json
from pathlib import Path

def features(audio):
    x=np.zeros(480000,np.float32)
    x[:len(audio)]=audio
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,200,mode='reflect'),400)[::160][:-1]
    power=abs(np.fft.rfft(frames*np.hanning(401)[:-1]))**2
    m=np.linspace(0,15+np.log(8)*27/np.log(6.4),82)
    hz=np.where(m<15,m*200/3,1000*np.exp((m-15)*np.log(6.4)/27))
    slopes=(hz[:,None]-np.arange(201)*40)
    d=np.diff(hz)[:,None]
    filters=np.maximum(0,np.minimum(-slopes[:-2]/d[:-1],slopes[2:]/d[1:]))*2/(hz[2:]-hz[:-2])[:,None]
    y=np.log10(np.maximum(1e-10,filters@power.T))
    return ((np.maximum(y,y.max()-8)+4)/4)[None].astype('float32')

class Ear:
    def __init__(self,folder='whisper-small'):
        folder=Path(folder)
        core=ov.Core()
        model=core.read_model(folder/'openvino_encoder_model.xml')
        model.reshape([1,80,3000])
        try:
            self.enc=core.compile_model(model,'NPU')
            self.device='NPU'
        except RuntimeError as e:
            print(e)
            self.enc=core.compile_model(model,'CPU')
            self.device='CPU'
        self.folder=folder
        self.device=folder.name+' / '+self.device
        self.dec=core.compile_model(str(folder/'openvino_decoder_model.xml'),'CPU',{'INFERENCE_NUM_THREADS':4,'INFERENCE_PRECISION_HINT':'f32'}).create_infer_request()
        self.vocab={v:k for k,v in json.loads((folder/'vocab.json').read_text(encoding='utf8')).items()}
        b=list(range(33,127))+list(range(161,173))+list(range(174,256))
        missing=[i for i in range(256) if i not in b]
        self.mapping={chr(i):i for i in b}|{chr(i+256):n for i,n in enumerate(missing)}
        self.cfg=json.loads((folder/'generation_config.json').read_text())
    def encode(self,x):
        data=features(x)
        try:
            out=self.enc([data])[0]
            if not np.isfinite(out).all() or out.std()==0:raise RuntimeError('Invalid speech features')
            return out
        except RuntimeError:
            if 'NPU' not in self.device:raise
            core=ov.Core()
            model=core.read_model(self.folder/'openvino_encoder_model.xml')
            model.reshape([1,80,3000])
            self.enc=core.compile_model(model,'CPU',{'INFERENCE_NUM_THREADS':4})
            self.device=self.folder.name+' / CPU fallback'
            return self.enc([data])[0]
    def hear(self,x,lang='en'):
        return self.options(x,lang)[0]
    def options(self,x,lang):
        if len(x)<800:return ['']
        x=x-x.mean()
        rms=np.sqrt(np.mean(x[:len(x)//400*400].reshape(-1,400)**2,axis=1))
        peak=np.percentile(rms,96)
        if peak<.00018:return ['']
        active=np.flatnonzero(rms>max(peak*.065,.0001))
        x=x[max(0,active[0]-10)*400:(active[-1]+12)*400]
        x=np.clip(x*min(150,.13/peak),-1,1)
        h=self.encode(x)
        def transcript(language):
            first=self.decode(h,language)
            original=self.confidence
            if 'NPU' in self.device and first and original<-.35 and len(x)<475000:
                # Recheck unclear speech with shifted audio framing, retaining the original.
                alt=self.decode(self.encode(np.pad(x,(1990,0))),language)
                self.confidence=original
                if alt and alt!=first:return [first,alt]
            return [first]
        if lang!='mix':return transcript(lang)
        self.dec.reset_state()
        logits=self.dec.infer({'input_ids':np.array([[50258]],np.int64),'encoder_hidden_states':h,'beam_idx':np.array([0],np.int32)})[0][0,-1]
        langs=self.cfg['lang_to_id']
        gap=float(logits[langs['<|hi|>']]-logits[langs['<|en|>']])
        first,other=('hi','en') if gap>-.6 else ('en','hi')
        readings=transcript(first)
        if not readings[0] or self.confidence<-.18 or abs(gap)<2:
            readings.append(self.decode(h,other))
        return list(dict.fromkeys(r for r in readings if r)) or ['']
    def decode(self,h,lang):
        self.dec.reset_state()
        ids=[50258,self.cfg['lang_to_id']['<|'+lang+'|>'],50359,50363]
        logp=[]
        out=[]
        for i in range(80):
            scores=self.dec.infer({'input_ids':np.array([ids],np.int64),'encoder_hidden_states':h,'beam_idx':np.array([0],np.int32)})[0][0,-1]
            scores[self.cfg['suppress_tokens']]=-np.inf
            if not i:scores[[220,50257]]=-np.inf
            t=int(scores[:50258].argmax())
            if t==50257:break
            logp.append(-np.log(np.exp(scores[:50258]-scores[t]).sum()))
            ids=[t]
            out.append(self.vocab[t])
        self.confidence=float(np.mean(logp)) if logp else -100
        result=bytes(self.mapping[c] for c in ''.join(out)).decode(errors='replace').strip()
        words=result.lower().split()
        if len(words)>5 and len(set(words))<len(words)*.38:return ''
        return result
