import sys,time
sys.path.insert(0,'deps')
import openvino as ov,openvino_genai as gen,numpy as np
from PIL import Image,ImageDraw,ImageFont

def samples():
    im=Image.new('RGB',(576,384),'white')
    d=ImageDraw.Draw(im)
    d.rectangle((48,90,220,260),fill='blue')
    d.ellipse((330,90,500,260),fill='red')
    yield im,'Which shape is red and what is on the left? Answer in one sentence.'
    im=Image.new('RGB',(640,320),'#122139')
    d=ImageDraw.Draw(im)
    for i,t in enumerate(['Build failed','Error E742','Line 38: missing bracket']):
        d.text((24,28+78*i),t,font=ImageFont.truetype('consola.ttf',36),fill='white')
    yield im,'Read the exact error code and line number. Only those two items.'
if __name__=='__main__':
    t=time.monotonic()
    pipe=gen.VLMPipeline(sys.argv[1],sys.argv[2])
    print('load',time.monotonic()-t,flush=True)
    for im,q in samples():
        t=time.monotonic()
        a=pipe.generate(q,images=[ov.Tensor(np.array(im)[None])],max_new_tokens=56,do_sample=False)
        print(time.monotonic()-t,a.texts,flush=True)
