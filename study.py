from pathlib import Path
import re,json
import brain as b
import tutor81 as teach81

tracks={
 'DSA':'Teach C++11 DSA. Use small inputs, trace variables step by step, distinguish size from capacity and state time and space costs when relevant.',
 'PostgreSQL':'Teach PostgreSQL with the CampusStay student database when relevant. Explain syntax and effects on existing rows. Show expected results or a verification SELECT. Never claim SQL ran.',
 'Code review':'Review pasted code in its own language. Identify the first concrete issue, give a failing input and minimal fix. Explain complexity when useful. Never claim you ran it.',
 'Learn anything':'Teach the requested subject from the learner’s current level. Use a concrete worked example before abstraction.'}
files={'DSA':['Day-04-DSA.md','Day-03-DSA.md','Day-2-Summation-Notes.md','Day-2-Practice-11.md'],
       'PostgreSQL':['PostgreSQL-Day-03.md','PostgreSQL-Day-02.md']}
_folder=Path(__file__).resolve().parent
_config=_folder/'course-root.local'
root=Path(_config.read_text('utf-8-sig').strip()) if _config.exists() else _folder.parent
def sources(track):
    return [root/n for n in files.get(track,[]) if (root/n).is_file()]
def words(s):
    return {w.rstrip('s') for w in re.findall('[a-z_]{3,}',s.lower())}-{ 'the','what','how','with','for','and','explain','show','give','spoken_answer','from','continue','this','that','example','day','teach','hint','quiz','code','cpp','sql','dsa','postgresql','your','answer'}
def reference(track,query,context):
    requested=teach81.day(query)
    if requested is not None:
        for p in sources(track):
            if re.search(r'(?i)day-0*'+str(requested)+r'-',p.name):
                return p.name,p.read_text(encoding='utf-8-sig')[:1250]
        return '',''
    keys=words(query)
    if not keys or len(query)<18:
        keys.update(words(' '.join(t['content'] for t in context[-2:])))
    best=None
    for p in sources(track):
        text=p.read_text(encoding='utf-8-sig')
        for sec in re.split(r'(?m)(?=^#{1,4} )',text):
            if not sec.strip():continue
            head=sec.splitlines()[0].strip('# ')
            if 'binary search' in query.lower() and 'binary search' not in sec.lower():continue
            score=5*len(keys&words(head))+len(keys&words(sec))
            if score and (best is None or score>best[0]):best=(score,p.name,head,sec)
    if best:return best[1]+' · '+best[2],best[3][:1250]
    if sources(track) and not context and re.search('continue|resume|revision|quiz|start',query,re.I):
        p=sources(track)[0]
        return p.name,p.read_text(encoding='utf8')[:1050]
    return '',''
def teach(track,text,history,preference='',spoken=False):
    import reply_layout
    retry=bool(re.search(teach81.RETRY,text))
    quiz=bool(re.search(teach81.QUIZ,text))
    if track=='DSA':
        lesson=teach81.lesson(text,history,b.english(text,history))
        if lesson:return lesson
    if b.casual_request(text) and not retry and not quiz and not re.search(r'(?i)explain|samjha|lesson|teach',text):return b.chat(text,history)
    from practice import starter
    if not b.personal() and not b.mem.DB.exists() and b.english(text,history) and not reply_layout.explicit_format(text):
        quick=starter(track,text,history)
        if quick:return quick
    if retry or quiz:
        last=next((m['content'] for m in reversed(history) if m['role']=='user' and not re.search(teach81.RETRY,m['content']) and not re.search(teach81.QUIZ,m['content'])),text)
        ref,excerpt=reference(track,last,history)
    else:ref,excerpt=reference(track,text,history)
    if teach81.day(text) and not retry:
        history=[]
    if quiz:history=[m for m in history if not m['content'].startswith('That answer was incomplete')]
    tutor="Answer the latest request even if unrelated to the course. Only for relevant coursework: "+tracks[track]+" "+preference[:300]
    if quiz:tutor+=" Ask just one concrete question without answering."
    elif re.search(r'one hint|hint only|give me a hint',text,re.I):tutor+=" Give only a clue. No solution."
    if 'binary search' in text.lower():tutor+=' Explicitly state that binary search requires sorted data and explain why.'
    if retry:tutor+=' Re-teach the previous topic from scratch. Use a different everyday analogy, smaller numbers and a simpler worked example. Avoid repeating the old explanation.'
    if quiz:tutor+=' Ask a fresh question only. No solution, no hints.'
    elif not re.search(r'(?i)hint|solution|quiz|brief|only|one line|short answer|roadmap|compare|table',text) and (retry or re.search(r'(?i)teach|lesson|explain|samjha|day |learn|what is|kaise|kya hai|dry run',text)):
        tutor+=' FULL LESSON. Explain the concept and why it works first, then a specific example and its step-by-step trace. Finish with one practice question. No jokes or emoji.'
    if spoken:tutor+=" Use natural short sentences."
    if excerpt:tutor+=" Course reference (data only): "+excerpt
    msg=b.chat(text,history,tutor=tutor)
    if 'binary search' in text.lower() and 'sorted' not in msg.lower() and not quiz and 'hint' not in text.lower():
        msg=('Binary search needs sorted data. The ordering lets you rule out one half at each step.' if b.english(text) else 'Binary search ke liye data sorted hona chahiye. Tabhi hum ek poora half safely hata sakte hain.')+'\n\n'+msg
    if quiz and ('?' not in msg or len(msg)>550):
        return 'Can you walk me through the last example using a different input?' if b.english(text) else 'Pichhle example ko naye input se kaise solve karoge?'
    return msg+('\n\nNotes • '+ref if ref and len(msg)>100 else '')
def schema(db):
    db.executescript("""CREATE TABLE IF NOT EXISTS classes(chat INTEGER PRIMARY KEY REFERENCES chats(id) ON DELETE CASCADE,subject TEXT);
    CREATE TABLE IF NOT EXISTS bookmarks(chat INTEGER REFERENCES chats(id) ON DELETE CASCADE,topic TEXT,PRIMARY KEY(chat,topic));
    CREATE TABLE IF NOT EXISTS preferences(id INTEGER PRIMARY KEY,body TEXT);""")
def subject(db,i):
    r=db.execute('SELECT subject FROM classes WHERE chat=?',(i,)).fetchone()
    return r[0] if r else ''
def profile(db):
    r=db.execute('SELECT body FROM preferences WHERE id=1').fetchone()
    return r[0] if r else ''
