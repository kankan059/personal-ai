"""Local screenshot enhancement on Intel AI Boost with a CPU fallback."""
import numpy as np
from PIL import Image,ImageFilter
_filter=None
def enhance(im):
    global _filter
    if _filter is False:return im.filter(ImageFilter.UnsharpMask(1,60,3)),'CPU'
    try:
        if _filter is None:
            import openvino as ov
            from openvino import opset13 as op
            x=op.parameter([1,3,224,224],np.float16,name='pixels')
            w=np.zeros((3,3,3,3),np.float16)
            for i in range(3):w[i,i]=[[0,-.125,0],[-.125,1.5,-.125],[0,-.125,0]]
            y=op.convolution(x,op.constant(w),[1,1],[0,0],[0,0],[1,1])
            _filter=ov.Core().compile_model(ov.Model([y],[x],'MiraSharpen'),'NPU')
        a=np.asarray(im)
        src=np.pad(a,((1,224),(1,224),(0,0)),mode='edge')
        out=np.empty_like(a)
        for y in range(0,im.height,222):
            for x in range(0,im.width,222):
                tile=src[y:y+224,x:x+224]
                z=_filter([np.ascontiguousarray(tile.transpose(2,0,1)[None],dtype=np.float16)])[0][0].transpose(1,2,0)
                if not np.isfinite(z).all() or (not z.any() and tile[1:-1,1:-1].mean()>2):raise ValueError('invalid result')
                dest=out[y:y+222,x:x+222]
                dest[:]=z[:dest.shape[0],:dest.shape[1]].clip(0,255)
        return Image.fromarray(out),'NPU'
    except Exception:
        _filter=False
        return im.filter(ImageFilter.UnsharpMask(1,60,3)),'CPU'
