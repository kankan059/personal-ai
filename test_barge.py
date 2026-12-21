import unittest,sys,threading,wave
sys.path[:0]=['deps','vocaldeps']
import numpy as np
from voice_gate import Gate
from barge import run

class Input:
    def __init__(self):
        with wave.open('sample.wav') as f:
            speech=np.frombuffer(f.readframes(f.getnframes()),np.int16)/32768
        self.x=np.concatenate([np.zeros(6000),speech,np.zeros(24000)]).astype('float32')
        self.i=0
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def read(self,n):
        self.i+=n
        if self.i>len(self.x):raise AssertionError('Speech missed')
        return self.x[self.i-n:self.i,None],False

class TestBarge(unittest.TestCase):
    def test_speech(self):
        cancel=threading.Event()
        states=[]
        def play(signal):
            self.assertTrue(signal.cut.wait(3))
            self.assertTrue(signal.is_set())
        mic=Input()
        audio=run(play,cancel,lambda:False,lambda:mic,Gate(),states.append)
        self.assertFalse(cancel.is_set())
        self.assertEqual(states[-1],'Listening')
        self.assertGreater(len(audio),4096)
        self.assertIn(audio[:512].tobytes(),mic.x.tobytes())
    def test_muted(self):
        mic=Input()
        self.assertIsNone(run(lambda s:None,threading.Event(),lambda:True,lambda:mic,Gate(),lambda s:None))
        self.assertEqual(mic.i,0)
