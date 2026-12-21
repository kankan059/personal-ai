"""Warm up GPU vocoder without delaying first speech. Keep CPU for fallback."""
import threading
import numpy as np
class Arc:
    def __init__(self,cpu,path):
        self.cpu=cpu
        self.path=path
        self.gpu=None
        self.device='CPU · warming GPU'
        threading.Thread(target=self.load,daemon=True).start()
    def load(self):
        try:
            import openvino as ov
            core=ov.Core()
            model=core.read_model(str(self.path))
            model.reshape([1,144,64])
            compiled=core.compile_model(model,'GPU')
            compiled([np.zeros((1,144,64),np.float32)])
            self.gpu=compiled
            self.device='GPU · validating'
        except Exception:self.device='CPU fallback'
    def run(self,outputs,inputs):
        n=inputs['latent'].shape[-1]
        if self.gpu is None:return self.cpu.run(outputs,inputs)
        if n>64:
            self.device='CPU · long phrase'
            return self.cpu.run(outputs,inputs)
        try:
            x=np.pad(inputs['latent'],((0,0),(0,0),(0,64-n)),mode='edge')
            y=self.gpu([x])[0][...,:n*3072].copy()
            if not np.isfinite(y).all() or y.std()<1e-6:raise ValueError()
            if self.device!='GPU':
                ref=self.cpu.run(outputs,inputs)[0]
                if y.shape!=ref.shape or not np.corrcoef(ref.flatten(),y.flatten())[0,1]>.98:raise ValueError()
                self.device='GPU'
            return [y]
        except Exception:
            self.gpu=None
            self.device='CPU fallback'
            return self.cpu.run(outputs,inputs)
