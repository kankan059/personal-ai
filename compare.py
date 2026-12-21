import sys,threading,time,queue,contextlib
sys.path.insert(0,'deps')
import tkinter as tk
import sounddevice as sd,numpy as np
from speech import Ear
window=tk.Tk()
window.title('Mira | Microphone comparison')
window.geometry('700x525')
bg='#10111c'
window.configure(bg=bg)
def line(text,size=12,color='#dddff5'):
    w=tk.Label(window,text=text,bg=bg,fg=color,font=('Segoe UI',size),wraplength=650)
    w.pack(pady=6)
    return w
line('MIRA    /    MIC CHECK',12,'#74eed4')
line('Both microphones • 8 seconds • No recording saved')
line('“Mira, laptop ki battery kitni hai?”',19)
line('“Python mein list kaise banate hain?”',19)
label=line('Loading local speech model…',14,'#74eed4')
q=queue.Queue()
devices={i:d['name'] for i,d in enumerate(sd.query_devices()) if d['hostapi']==0 and d['max_input_channels'] and i and ('Microphone Array' in d['name'] or 'TRIGGR' in d['name'])}
rows={i:line(n) for i,n in devices.items()}
def init():
    global ear
    ear=Ear()
    q.put(('done','Press Start, then wait for SPEAK NOW'))
def compare():
    clips={i:[] for i in devices}
    def callback(i):
        def take(data,frames,stamp,status):clips[i].append(data[:,0].copy())
        return take
    with contextlib.ExitStack() as stack:
        for i in devices:
            try:stack.enter_context(sd.InputStream(device=i,samplerate=16000,channels=1,callback=callback(i)))
            except Exception as ex:q.put((i,str(ex)))
        time.sleep(1.2)
        for c in clips.values():c.clear()
        for count in range(8,0,-1):
            q.put(('state',f'SPEAK NOW   •   {count} s'))
            time.sleep(1)
    q.put(('state','Mic off • comparing transcripts…'))
    for i,c in clips.items():
        if not c:q.put((i,'No input'));continue
        a=np.concatenate(c)
        levels=np.sqrt(np.mean(a[:len(a)//800*800].reshape(-1,800)**2,axis=1))
        floor,peak=20*np.log10(np.percentile(levels,[15,95])+1e-8)
        words=ear.options(a,'mix') if peak>-63 else ['No clear signal']
        q.put((i,f'Voice {peak:.0f} dBFS • quiet {floor:.0f} dBFS • '+ ' / '.join(words)))
    q.put(('done','Finished • compare with the two lines above'))
def run(f):
    btn.config(state='disabled')
    label.config(text='Preparing…')
    def task():
        try:f()
        except Exception as ex:q.put(('done',str(ex)))
    threading.Thread(target=task,daemon=True).start()
btn=tk.Button(window,text='Start mic test',bg='#74eed4',font=('Segoe UI',13),command=lambda:run(compare))
btn.pack(pady=10)
def tick():
    while not q.empty():
        k,v=q.get()
        if k in rows:
            rows[k].config(text=devices[k]+'   '+v)
            print(devices[k],v,flush=True)
        else:label.config(text=v)
        if k=='done':btn.config(state='normal');print(v,flush=True)
    window.after(40,tick)
window.attributes('-topmost',True)
window.after(2200,lambda:window.attributes('-topmost',False))
run(init);tick();window.mainloop()
