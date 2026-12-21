import re,sys,threading,os,winsound,functools
from pathlib import Path
sys.path.insert(1,str(Path(__file__).resolve().parent/'vocaldeps'))
laugh=re.compile(r'(?i)(?<!\w)(?:ha|he|hi|ह[ाी])(?:[\s,.-]*(?:ha|he|hi|ह[ाी]))+[ha!]*\b|[😂🤣😆😁]|\bha!+|(?:\*|\[)(?:laughs?|giggles?)(?:\*|\])')
symbols=re.compile('[\U0001F000-\U0001FAFF\u2600-\u27ff\u200d\ufe0f\u20e3]|(?i:smil(?:e|ey|ing)(?: face)? emoji|laughing emoji|:smile:|:joy:)')
def laughter_mode(msg,enabled,request,frequency):
    if not enabled or re.search(r"(?i)don't laugh|do not laugh|mat has|no laugh|hasna mat",request):return False
    if frequency=='each':return 'each'
    if frequency=='end':return True
    return should_laugh(msg,enabled,request)

def should_laugh(msg,enabled,request=''):
    if not enabled or mood(msg)=='gentle':return False
    if re.search(r"(?i)don't laugh|do not laugh|mat has|no laugh|hasna mat",request):return False
    return bool(laugh.search(msg) or re.search(r'(?i)\b(?:(?:give|tell) me (?:a |another )?joke|joke sunao|ek joke|make me laugh|hanso|haso)\b|जोक सुनाओ',request))

def clean(s):
    s=re.sub(r'(?m)^\s*\|[ :|-]+\|\s*$', ' ',s).replace('|',', ')
    s=symbols.sub(' ',laugh.sub(' ',s))
    s=re.sub(r'[*#_\x60~•]|https?://\S+',' ',s)
    return re.sub(r'\s+',' ',s).strip(' ,')

lock=threading.Lock()
engine=None
def load():
    global engine
    with lock:
        if engine is None:
            import espeakng_loader as es
            os.environ['PHONEMIZER_ESPEAK_LIBRARY']=es.get_library_path()
            os.environ['ESPEAK_DATA_PATH']=es.get_data_path()
            import onnxruntime as ort
            from kokoro_onnx import Kokoro
            opts=ort.SessionOptions()
            opts.intra_op_num_threads=4
            opts.add_session_config_entry('session.intra_op.allow_spinning','0')
            session=ort.InferenceSession('kokoro-v1.0.int8.onnx',sess_options=opts,providers=['CPUExecutionProvider'])
            engine=Kokoro.from_session(session,'voices-v1.0.bin')
    return engine

words=dict(zip('bhai kya hai hain nahi kyun tum tumhe tumhara mere mujhe ka ki ke mein main aur bhi ek abhi kitni hoon ho rahi raha kar karo karungi diya ye toh to kuch pehle se par kaise kab bol bolo yaad rakh liya apne kholo thoda kaam sunao chai thandi hui woh tha maine kaha bhejo ghar dono jaate pe ab lena naam tumhari behen taang kheenchungi na haan kis liye'.split(),
'भाई क्या है हैं नहीं क्यों तुम तुम्हें तुम्हारा मेरे मुझे का की के में मैं और भी एक अभी कितनी हूँ हो रही रहा कर करो करूँगी दिया ये तो तो कुछ पहले से पर कैसे कब बोल बोलो याद रख लिया अपने खोलो थोड़ा काम सुनाओ चाय ठंडी हुई वो था मैंने कहा भेजो घर दोनों जाते पे अब लेना नाम तुम्हारी बहन टांग खींचूँगी ना हाँ किस लिए'.split()))
@functools.lru_cache(maxsize=48)
def phones(lang,text):
    return load().tokenizer.phonemize(text,lang)
def mood(text):
    if re.search(r"(?i)\b(sorry|sad|upset|worry|stress\w*|difficult|loss|anxious|udaas|pareshan)\b|दुख|परेशान|चिंता",text):return 'gentle'
    if text.endswith('!') or re.search(r'(?i)\b(great|awesome|congrats|nice work|amazing|yay)\b|शाबाश|वाह',text):return 'bright'
    return 'warm'

def render(text,mode='Natural'):
    tone=mood(text)
    e=load()
    hi=bool(re.search(r'[\u0900-\u097f]|\b(?:bhai|hai|hoon|tum|abhi|kya|kaam|ki|mein|kar|karo|maine|diya|dono|ho|yaad)\b',text,re.I))
    if hi:text=re.sub(r'[a-zA-Z]+',lambda m:words.get(m[0].lower(),m[0]),text)
    text=re.sub(r'\bGB\b','gigabytes',text)
    parts=re.findall(r'[^\s]+',text)
    spans=[]
    for word in parts:
        lang='hi' if re.search(r'[\u0900-\u097f]',word) else 'en-us'
        if spans and spans[-1][0]==lang:spans[-1][1]+=' '+word
        else:spans.append([lang,word])
    tokens=' '.join(phones(lang,part) for lang,part in spans)
    # Use a consistent English voice instead of applying Hindi prosody to English.
    a,b=('hf_beta','hf_alpha') if hi else ('af_heart','af_bella')
    if mode=='Fast':
        style=e.get_voice_style(a)
        rate=1.12
    else:
        mix={'gentle':.15,'bright':.42,'warm':.28}[tone]
        style=(1-mix)*e.get_voice_style(a)+mix*e.get_voice_style(b)
        rate={'gentle':.91,'bright':1.035,'warm':.98}[tone]
        if text.endswith('?'):rate-=.035
    return e.create(tokens,voice=style,speed=rate,is_phonemes=True)
def lines(text,mode='Natural'):
    import textwrap
    return [chunk for line in re.split(r'(?<=[.!?।])\s+',text)
            for chunk in textwrap.wrap(line,85 if mode=="Fast" else 145,break_on_hyphens=False) if re.search(r'\w',chunk)]
def cached(line):
    import hashlib
    return Path('phrases',hashlib.sha256(('warm3:'+line).encode()).hexdigest()+'.npy')
def chunks(text,mode='Natural',with_laugh=False,voice='F1',cancel=None):
    global engine
    import numpy as np
    import voice5_engine as v5
    modern=mode in v5.MODES
    if modern:
        with lock:engine=None
    else:v5.release()
    rate=44100 if modern else 24000
    parts=lines(text,mode)
    for index,line in enumerate(parts):
        if cancel and cancel.is_set():return
        if modern:
            audio,sr=v5.synth(line,mode,mood(line),words,voice)
        else:
            f=cached(line)
            audio,sr=(np.load(f,allow_pickle=False),24000) if mode=="Natural" and mood(line)=="warm" and f.exists() else render(line,mode)
        if sr!=rate or len(audio)<1200 or not np.isfinite(audio).all():raise ValueError('Invalid voice audio')
        audio=audio.astype(np.float32,copy=True)
        audio[:96]*=np.linspace(0,1,96)
        audio[-144:]*=np.linspace(1,0,144)
        yield audio
        pause=100 if mode=='Fast' else (330 if mood(line)=='gentle' else 255 if line.endswith('?') else 155 if line.endswith(('.','!','।')) else 75)
        yield np.zeros(rate*pause//1000,np.float32)
        if with_laugh=='each' and (index==len(parts)-1 or re.search(r'[.!?।]["”]?$',line)):
            yield from v5.chuckle(rate)
            yield np.zeros(rate//8,np.float32)
    if with_laugh and (with_laugh!='each' or not parts):yield from v5.chuckle(rate)

def play(text,on_start,with_laugh=False,cancel=None,mode='Natural',voice='F1'):
    import voice5_engine as v5
    rate=44100 if mode in v5.MODES else 24000
    import sounddevice as sd
    import numpy as np,queue,wave
    buffers=queue.Queue()
    def produce():
        try:
            for part in chunks(text,mode,with_laugh,voice,cancel):
                if cancel and cancel.is_set():return
                buffers.put(part)
        except Exception as exc:buffers.put(exc)
        finally:buffers.put(None)
    threading.Thread(target=produce,daemon=True).start()
    while True:
        if cancel and cancel.is_set():return
        try:part=buffers.get(timeout=.08);break
        except queue.Empty:pass
    if part is None:return
    if isinstance(part,Exception):raise part
    # One output stream per reply keeps Bluetooth from reconnecting between phrases.
    with sd.OutputStream(samplerate=rate,channels=1,dtype='float32',latency='high') as stream:
        stream.write(np.zeros(7200,np.float32))
        on_start()
        while part is not None:
            if isinstance(part,Exception):raise part
            for offset in range(0,len(part),1920):
                if cancel and cancel.is_set():
                    stream.abort()
                    return
                stream.write(part[offset:offset+1920])
            try:part=buffers.get_nowait()
            except queue.Empty:part=np.zeros(960,np.float32)
        stream.write(np.zeros(10800,np.float32))
def giggle():
    winsound.PlaySound('giggle.wav',winsound.SND_FILENAME|winsound.SND_NODEFAULT)
