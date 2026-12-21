"""Local stream segmentation. One frame = 32 ms at 16 kHz."""
from collections import deque
from pathlib import Path
import re
import numpy as np
import onnxruntime as ort

def norm(text):
    return ' '.join(re.findall(r'\w+',text.casefold()))

def uncertain(text):
    return bool(re.fullmatch(r'(?:(?:thank you|thanks)(?: very much| so much| for watching| for listening)?\s*)+|subscribe to my channel|bye bye',norm(text)))

class Gate:
    def __init__(self):
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=1
        opts.inter_op_num_threads=1
        path=Path(__file__).parent/'vaddeps/silero_vad/data/silero_vad.onnx'
        self.model=ort.InferenceSession(str(path),opts,providers=['CPUExecutionProvider'])
        self.reset()
    def reset(self):
        self.state=np.zeros((2,1,128),np.float32)
        self.ctx=np.zeros(64,np.float32)
        self.pre=deque(maxlen=14)
        self.parts=[]
        self.votes=deque(maxlen=6)
        self.gain=8.
        self.quiet=self.voiced=0
    def push(self,frame,wake=False):
        frame=np.asarray(frame,dtype=np.float32).reshape(512)
        level=float(frame.std())
        # Smooth the detector input gain. Keep the original audio for Whisper.
        target=min(36.,.08/max(.0001,level))
        self.gain=min(target,.94*self.gain+.06*target)
        v=np.clip(frame*self.gain,-1,1)
        scores,self.state=self.model.run(None,{'input':np.concatenate((self.ctx,v))[None,:],
                    'state':self.state,'sr':np.array(16000,np.int64)})
        self.ctx=v[-64:].copy()
        p=float(scores.item()) if level>.00013 else 0.
        self.votes.append(p>.48)
        if not self.parts:
            self.pre.append(frame)
            if sum(self.votes)<3:return False
            self.parts=list(self.pre)
            self.voiced=sum(self.votes)
        else:
            self.parts.append(frame)
            if p>.32:self.voiced+=1
        self.quiet=self.quiet+1 if p<.28 else 0
        if self.quiet >= (15 if wake else 29) or len(self.parts)>=790:
            if self.voiced>=6:return True
            self.reset()
        return False
    def audio(self):
        return np.concatenate(self.parts[:len(self.parts)-max(0,self.quiet-8)])
