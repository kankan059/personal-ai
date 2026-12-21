import ctypes as c,uuid
p=c.c_void_p
def guid(s):return c.create_string_buffer(uuid.UUID(s).bytes_le)
def call(obj,n,*args):
    fn=c.cast(obj,c.POINTER(c.POINTER(p)))[0][n]
    hr=c.WINFUNCTYPE(c.c_long,p,*[type(x) for x in args])(fn)(obj,*args)
    if hr<0:raise RuntimeError(hex(hr&0xffffffff))
def ref(x):return c.pointer(x)
ole=c.windll.ole32
ole.CoInitialize(None)
enum=p()
assert ole.CoCreateInstance(guid('BCDE0395-E52F-467C-8E3D-C4579291692E'),None,1,guid('A95664D2-9614-4F35-A746-DE8DB63617E6'),ref(enum))==0
coll=p();call(enum,3,c.c_int(1),c.c_int(1),ref(coll))
num=c.c_uint();call(coll,3,ref(num))
for i in range(num.value):
    dev=p();call(coll,4,c.c_uint(i),ref(dev))
    id=c.c_wchar_p();call(dev,5,ref(id))
    import winreg
    path='SOFTWARE/Microsoft/Windows/CurrentVersion/MMDevices/Audio/Capture/'+id.value.split('.')[-1]+'/Properties'
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,path.replace('/',chr(92))) as key:
        print(winreg.QueryValueEx(key,'{a45c254e-df1c-4efd-8020-67d146a850e0},2')[0])
    vol=p();call(dev,3,c.cast(guid('5CDF2C82-841E-4546-9722-0CF74078229A'),p),c.c_int(23),p(),ref(vol))
    v=c.c_float();mute=c.c_int()
    call(vol,9,ref(v));call(vol,15,ref(mute))
    print('Volume %',round(100*v.value),'Muted',bool(mute.value))
