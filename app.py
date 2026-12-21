import sys,os,threading,queue,time,re,math,subprocess as sp
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'deps'))
import tkinter as tk
from tkinter import ttk
from tkinter import simpledialog
import brain as b
import speaker
root=tk.Tk()
root.title('Behen AI   /   Local assistant')
root.geometry('630x760')
root.minsize(520,620)
bg='#10111c';panel='#1c2032';ink='#f5f4ff';mint='#75ead0';muted='#abb2ce';purple='#beabff'
root.configure(bg=bg)
def row():
    f=tk.Frame(root,bg=bg);f.pack(fill='x',padx=22,pady=6);return f
def label(f,s,color=ink,size=10):
    return tk.Label(f,text=s,bg=bg,fg=color,font=('Segoe UI',size,'bold'))
def button(f,s,fn,bright=False):
    w=tk.Button(f,text=s,command=fn,font=('Segoe UI',10,'bold'),bg=mint if bright else panel,fg=bg if bright else ink,bd=0,padx=12,pady=8,cursor='hand2',activebackground=purple)
    w.pack(side='left',padx=3);return w
def toggle(f,s,var):
    tk.Checkbutton(f,text=s,variable=var,bg=bg,fg=ink,activebackground=bg,activeforeground=mint,selectcolor=panel,font=('Segoe UI',10)).pack(side='left',padx=5)
def rename():
    if busy:return
    n=simpledialog.askstring('Assistant name','Name and wake phrase (1–24 letters)',initialvalue=b.data['name'],parent=root)
    if n and re.fullmatch(r'[A-Za-z][A-Za-z ]{0,23}',n.strip()):
        b.data['name']=n.strip();b.save();title.config(text=n.strip());b.history.clear()
        add(n.strip(),'Naya naam, wahi nautanki! Say “Hey '+n.strip()+', open calculator”.')
top=row()
label(top,'B E H E N    /    A I',mint).pack(side='left')
label(top,'●   LOCAL',muted).pack(side='right')
orb=tk.Canvas(root,width=148,height=115,bg=bg,highlightthickness=0);orb.pack()
title=label(root,b.data['name'],ink,23);title.pack()
status=label(root,'Ready  •  '+b.memory(),muted);status.pack()
bottom=tk.Frame(root,bg=bg);bottom.pack(side='bottom',fill='x',padx=18,pady=12)
inputs=tk.Frame(bottom,bg=bg);inputs.pack(fill='x',padx=4)
label(inputs,'Mic',muted).pack(side='left')
devices=ttk.Combobox(inputs,state='readonly',width=34)
devices.pack(side='left',padx=8)
meter=ttk.Progressbar(inputs,maximum=100);meter.pack(side='left',fill='x',expand=True)
def discover():
    try:
        import sounddevice as sd
        options=[f"{i} • {d['name']}" for i,d in enumerate(sd.query_devices()) if d['max_input_channels'] and d['hostapi']==0 and i]
        devices['values']=options
        if options:devices.set(next((v for v in options if 'Microphone Array' in v),options[0]))
    except Exception:pass
discover()
controls=tk.Frame(bottom,bg=bg);controls.pack(fill='x',pady=6)
voice=tk.BooleanVar(value=True);hands=tk.BooleanVar();hindi=tk.BooleanVar()
toggle(controls,'Voice',voice);toggle(controls,'Hands-free',hands);toggle(controls,'Hinglish',hindi)
hindi.set(True)
button(controls,'Rename',rename)
button(controls,'Help',lambda:send('help'))
line=tk.Frame(bottom,bg=bg);line.pack(fill='x')
entry=tk.Entry(line,bg=panel,fg=ink,insertbackground=mint,font=('Segoe UI',12),relief='flat',width=15)
entry.pack(side='left',expand=True,fill='both',padx=4);entry.focus()
mic=button(line,'Talk',lambda:listen(False))
button(line,'Send',lambda:send(entry.get()),True)
entry.bind('<Return>',lambda e:send(entry.get()))
chips=row()
for s in ('RAM','Joke','Open calculator','My notes'):
    button(chips,s,lambda x=s:send(x))
log=tk.Text(root,bg=panel,fg=ink,font=('Segoe UI',12),wrap='word',bd=0,padx=17,pady=14,state='disabled',height=8)
log.pack(fill='both',expand=True,padx=22,pady=6)
for tag,c in [('me',muted),('ai',mint)]:log.tag_configure(tag,foreground=c,font=('Segoe UI',9,'bold'))
def add(who,msg):
    log.config(state='normal');log.insert('end',who.upper()+'\n','me' if who=='You' else 'ai');log.insert('end',msg+'\n\n');log.see('end');log.config(state='disabled')
add(b.data['name'],'Haan bhai, kya plan hai? Type a message or tap Talk. Hands-free listens for “Hey '+b.data['name']+', …”.')
events=queue.Queue();busy=False;ear=None;stop=threading.Event()
live='--live-test' in sys.argv
pending=None
samples=0
if live:
    hindi.set(True)
    root.title('Mira 4 • Mic level test')
    add('Mic test','Tap Talk for each line. Wait for Listening, then say:\n1. Abhi kitni RAM free hai?\n2. What are you doing?\n3. Python mein list kya hoti hai?\nFirst 3 mic transcripts and timings go to this test session. No audio saved.')
    root.lift()
    root.attributes('-topmost',True)
    root.after(1500,lambda:root.attributes('-topmost',False))
def run(fn):
    def work():
        try:fn()
        except Exception as e:events.put(('error',str(e)[:320]))
    threading.Thread(target=work,daemon=True).start()
def speak(msg,origin):
    text=speaker.clean(msg)
    try:
        speaker.play(text,lambda:events.put(('audio',time.perf_counter()-origin)),bool(speaker.laugh.search(msg)))
    except Exception as exc:
        events.put(('notice','Using Windows voice: '+str(exc)[:100]))
        p=sp.run(['powershell.exe','-NoProfile','-File','voice.ps1'],input=text.encode('utf8'),creationflags=sp.CREATE_NO_WINDOW,capture_output=True)
        if p.returncode:raise RuntimeError('Voice unavailable. Check Windows speech settings.')
        if speaker.laugh.search(msg):speaker.giggle()
    events.put(('done',''))
ear_lock=threading.Lock()
def prepare_ear():
    global ear
    with ear_lock:
        if ear is None:
            from speech import Ear
            try:ear=Ear()
            except Exception as exc:
                ear=Ear('whisper')
                events.put(('notice','Using Whisper Tiny: '+str(exc)[:90]))
def warm():
    events.put(('notice','Preparing speech. Wait for Kokoro ready before tapping Talk.'))
    try:
        prepare_ear()
        speaker.render('Hello.')
        events.put(('notice',ear.device+' • Kokoro ready'))
    except Exception as exc:events.put(('notice',str(exc)[:140]))
    if not busy:
        try:b.preload()
        except OSError:pass
def send(x):
    global busy,sent_at
    if busy or not x.strip():return
    if x==entry.get():entry.delete(0,'end')
    sent_at=time.perf_counter()
    busy=True;add('You',x);status.config(text='Thinking…')
    run(lambda:events.put(('answer',b.reply(x))))
def record(auto,lang,device):
    global ear
    import sounddevice as sd,numpy as np
    prepare_ear()
    chunks=[];quiet=0;heard=False;last=None
    floor=.002
    with sd.InputStream(samplerate=16000,channels=1,dtype='float32',device=device) as stream:
        events.put(('record',ear.device))
        for _ in range(125):
            if stop.is_set():break
            audio=stream.read(1600)[0][:,0].copy();chunks.append(audio)
            level=float(np.sqrt(np.mean(audio**2)))
            events.put(('level',min(100,max(0,20*math.log10(level+1e-8)+80)*1.6)))
            if len(chunks)<=3:floor=min(.002,max(.00045,min(float(np.std(z)) for z in chunks)*2.4))
            if level>floor:heard=True;quiet=0;last=time.perf_counter()
            else:quiet+=1
            if (heard and quiet>=10 and len(chunks)>=16) or (not heard and quiet>=75):break
    events.put(('level',0))
    events.put(('processing',''))
    start=time.perf_counter()
    texts=ear.options(np.concatenate(chunks),lang) if heard else ['']
    events.put(('wake' if auto else 'heard',(texts,last,start,time.perf_counter())))
def listen(auto):
    global busy
    if busy:
        if mic['text']=='Stop':stop.set()
        return
    busy=True;stop.clear();status.config(text='Preparing microphone…')
    lang='mix' if hindi.get() else 'en'
    device=int(devices.get().split()[0]) if devices.get() else None
    run(lambda:record(auto,lang,device))
def ready():
    global busy
    busy=False;mic.config(text='Talk');status.config(text='Ready'+('  •  Speech: '+ear.device+' + CPU' if ear else ''))
def tick():
    global busy,pending,samples,sent_at
    while not events.empty():
        k,v=events.get()
        if k=='level':meter['value']=v
        elif k=='notice':
            add('Local audio',v)
            if live:print(v,flush=True)
        elif k=='audio':
            status.config(text=f'Speaking • Playback started in {v:.2f}s')
            if live:print(f'Playback started in {v:.2f}s',flush=True)
        elif k=='record':mic.config(text='Stop');status.config(text='Listening  •  '+v+' + CPU')
        elif k=='processing':mic.config(text='Talk');status.config(text='Transcribing…')
        elif k in ('heard','wake'):
            ready()
            texts,last,start,end=v
            name=re.escape(b.data['name'])
            if name.lower()=='mira':name='(?:Mira|Meera|मीरा|मिरा)'
            prefix=re.compile(r'^(?:(?:hey|हे|हाय)[ ,]+)?'+name+r'(?=[ ,.!?।]|$)[ ,.!?।]*',re.I)
            v=next((s for s in texts if prefix.match(s)),texts[0])
            wake=prefix.match(v)
            if k=='wake' and (not hands.get() or not wake):continue
            if k=='heard' and len(texts)>1:
                if live and samples<3:print('Candidates',texts,round(end-start,2),flush=True)
                busy=True
                popup=tk.Toplevel(root);popup.title('Check Hinglish');popup.transient(root)
                popup.configure(bg=bg);popup.grab_set()
                label(popup,'Choose a transcript, then edit or send',mint).pack(padx=15,pady=8)
                edit=tk.Entry(popup,width=48,font=('Segoe UI',12))
                def choose(s):
                    edit.delete(0,'end');edit.insert(0,s);edit.focus()
                for s in texts:
                    tk.Button(popup,text=s,wraplength=440,command=lambda val=s:choose(val)).pack(fill='x',padx=10,pady=3)
                edit.pack(padx=10,pady=10);choose(v)
                def accept(ok):
                    global pending
                    val=edit.get().strip();popup.destroy();ready()
                    if ok and val:
                        review=time.perf_counter()-end
                        pending=(val+' (reviewed, manual pause excluded)',last+review,start+review,end+review)
                        add('Transcription',f'{end-start:.2f}s • reviewed before sending')
                        send(val)
                popup.protocol('WM_DELETE_WINDOW',lambda:accept(False))
                tk.Button(popup,text='Send',command=lambda:accept(True)).pack(pady=8)
                edit.bind('<Return>',lambda e:accept(True))
                status.config(text='Check the two readings')
                continue
            if v:
                pending=(v,last,start,end)
                send((v[wake.end():] or b.data['name']) if wake else v)
            else:
                status.config(text='No speech detected. Try Talk again.')
                if live and samples<3:print('No speech detected',flush=True)
        elif k=='answer':
            origin=pending[1] if pending else sent_at or time.perf_counter()
            if not pending and sent_at:add('Reply time',f'{time.perf_counter()-sent_at:.2f}s from send to text')
            sent_at=None
            add(b.data['name'],v)
            if pending:
                heard,last,start,end=pending
                now=time.perf_counter()
                stats=f'Pause {start-last:.2f}s • Transcription {end-start:.2f}s • Reply {now-end:.2f}s • Total to text {now-last:.2f}s'
                add('Timing',stats)
                if live and samples<3:
                    print(heard,'=>',v,stats,flush=True)
                    samples+=1
                pending=None
            if voice.get():status.config(text='Speaking…');run(lambda msg=v,ts=origin:speak(msg,ts))
            else:ready()
        elif k=='error':
            pending=None
            if live and samples<3:print('Test error',v,flush=True)
            hands.set(False);ready();add('Local assistant','Could not finish. '+v)
        else:ready()
    if not busy:
        for timer in b.data['timers']:
            if timer[0]<=time.time():
                b.data['timers'].remove(timer);b.save();busy=True;root.bell();events.put(('answer','Reminder! '+timer[1]));break
        if not busy and hands.get():listen(True)
    root.after(45,tick)
def animate():
    orb.delete('all');t=time.time()*(4 if busy else 1.3)
    for i in range(14):
        r=43+6*math.sin(t+i*.21)
        d=8*math.cos(t+i*.21)
        orb.create_oval(74-r+d,58-r,74+r+d,58+r,outline='#%02x%02x%02x'%(177-6*i,132+8*i,253-2*i))
    for i in range(-3,4):
        h=4+abs(math.cos(t+i*.7))*(18 if busy else 9)
        orb.create_line(74+i*6,58-h,74+i*6,58+h,fill=ink,width=3,capstyle='round')
    root.after(60,animate)
def close():
    stop.set()
    if b.server and b.server.poll() is None:b.server.terminate()
    root.destroy()
root.protocol('WM_DELETE_WINDOW',close)
sent_at=None
animate();tick()
if '--test' in sys.argv:root.after(500,close)
else:run(warm)
root.mainloop()
