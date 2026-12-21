"""Windows PDH counters. Per-adapter numbers show the busiest engine."""
import ctypes as c,winreg,re,time,threading,queue
from collections import defaultdict
class Value(c.Structure):
    _fields_=[('status',c.c_ulong),('value',c.c_double)]
class Item(c.Structure):
    _fields_=[('name',c.c_wchar_p),('data',Value)]
class Stats:
    def __init__(self):
        self.api=c.windll.pdh
        self.query=c.c_void_p()
        self.api.PdhOpenQueryW(None,0,c.byref(self.query))
        self.cpu=self.add(r'\Processor(_Total)\% Processor Time')
        self.eng=self.add(r'\GPU Engine(*)\Utilization Percentage')
        self.ids={}
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Microsoft\DirectX') as root:
            for i in range(winreg.QueryInfoKey(root)[0]):
                try:
                    with winreg.OpenKey(root,winreg.EnumKey(root,i)) as key:
                        self.ids[winreg.QueryValueEx(key,'AdapterLuid')[0]]=winreg.QueryValueEx(key,'Description')[0]
                except OSError:pass
        self.api.PdhCollectQueryData(self.query)
    def add(self,path):
        h=c.c_void_p()
        self.api.PdhAddEnglishCounterW(self.query,path,0,c.byref(h))
        return h
    def close(self):self.api.PdhCloseQuery(self.query)
    def read(self):
        self.api.PdhCollectQueryData(self.query)
        val=Value()
        cpu=None
        if not self.api.PdhGetFormattedCounterValue(self.cpu,512,None,c.byref(val)) and val.status<=1:cpu=val.value
        size,count=c.c_ulong(),c.c_ulong()
        def collect(buf):return self.api.PdhGetFormattedCounterArrayW(self.eng,512,c.byref(size),c.byref(count),buf)
        collect(None)
        data=defaultdict(lambda:defaultdict(float))
        if size.value:
            buf=c.create_string_buffer(size.value)
            if not collect(buf):
                items=c.cast(buf,c.POINTER(Item))
                for i in range(count.value):
                    v=items[i]
                    m=re.search(r'luid_0x([\da-f]+)_0x([\da-f]+)_phys_(\d+)_eng_(\d+)',v.name or '',re.I)
                    if m and v.data.status<=1:
                        luid=int(m[1],16)*2**32+int(m[2],16)
                        data[luid][(m[3],m[4])]+=v.data.value
        unknown=set(data)-self.ids.keys()
        gpu=next((k for k,name in self.ids.items() if 'Arc' in name),None)
        npu=next(iter(unknown)) if len(unknown)==1 and gpu in data else None
        def peak(k):return min(100.,max(data[k].values())) if k in data else None
        return cpu,peak(gpu),peak(npu)
if __name__=='__main__':
    s=Stats()
    print(s.ids)
    for _ in range(3):
        time.sleep(1);print(s.read())
    s.close()

def show(root,ram,route):
    import tkinter as tk
    win=tk.Toplevel(root)
    win.title('Mira 8.1   /   Hardware')
    win.configure(bg='#101622')
    def title(s,size=10,color='#a7b8cf'):
        w=tk.Label(win,text=s,font=('Segoe UI',size),fg=color,bg='#101622',anchor='w',justify='left')
        w.pack(fill='x',padx=22,pady=5)
        return w
    title('Live hardware usage',17,'#eff5ff')
    title('System-wide  /  updates every second  /  busiest engine per adapter')
    rows=[]
    for name,color in [('CPU','#83d3ff'),('Intel Arc GPU','#88ebd7'),('Intel AI Boost NPU','#cbb0ff'),('RAM','#ffce89')]:
        w=title(name,12,color)
        canvas=tk.Canvas(win,height=34,width=490,bg='#1a2335',highlightthickness=0)
        canvas.pack(fill='x',padx=22)
        rows.append((name,w,canvas,color,[]))
    status=title('',10)
    title('— means unavailable. Usage includes other apps.\nNPU uses the non-display engine identified on this laptop.')
    stop=threading.Event()
    results=queue.Queue()
    def collect():
        try:s=Stats()
        except OSError:s=None
        try:
            while not stop.wait(1):
                try:values=s.read() if s else (None,)*3
                except Exception:values=(None,)*3
                free,total=ram()
                results.put((*values,100*(total-free)/total))
        finally:
            if s:s.close()
    def draw():
        if stop.is_set():return
        status.config(text=route())
        while not results.empty():
            for (name,w,canvas,color,history),value in zip(rows,results.get()):
                w.config(text=name+'     '+('—' if value is None else f'{value:.1f}%'))
                history.append(value)
                del history[:-60]
                canvas.delete('all')
                dx=canvas.winfo_width()/60
                for j,v in enumerate(reversed(history)):
                    if v is None:continue
                    x=(60-j)*dx
                    canvas.create_rectangle(x-dx+1,34-v*.33,x,34,fill=color,outline='')
        win.after(450,draw)
    win.bind('<Destroy>',lambda e:stop.set() if e.widget==win else None)
    threading.Thread(target=collect,daemon=True).start()
    draw()
