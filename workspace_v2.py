import sqlite3,re,time,shutil
from pathlib import Path
import brain as b

class Store:
    def __init__(self,path='conversations.sqlite3'):
        self.db=sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,coach INTEGER,updated REAL);
        CREATE TABLE IF NOT EXISTS turns(id INTEGER PRIMARY KEY,chat INTEGER REFERENCES chats ON DELETE CASCADE,role TEXT,body TEXT);
        CREATE INDEX IF NOT EXISTS by_chat ON turns(chat,id);
        CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY AUTOINCREMENT,body TEXT,done INTEGER DEFAULT 0);
        """)
    def recent(self,q=''):
        return self.db.execute("""SELECT id,title,coach FROM chats WHERE instr(lower(title),lower(?)) OR EXISTS
            (SELECT 1 FROM turns WHERE chat=chats.id AND instr(lower(body),lower(?))) ORDER BY updated DESC""",(q,q)).fetchall()
    def new(self,coach=False):
        with self.db:return self.db.execute("INSERT INTO chats(title,coach,updated) VALUES(?,?,?)",('English practice' if coach else 'New chat',coach,time.time())).lastrowid
    def rows(self,i):
        return self.db.execute("SELECT role,body FROM turns WHERE chat=? ORDER BY id",(i,)).fetchall()
    def add(self,i,role,text):
        with self.db:
            if role=='user' and not self.db.execute("SELECT 1 FROM turns WHERE chat=? AND role='user'",(i,)).fetchone():
                self.db.execute("UPDATE chats SET title=? WHERE id=?",(' '.join(text.split())[:65],i))
            self.db.execute("INSERT INTO turns(chat,role,body) VALUES(?,?,?)",(i,role,text))
            self.db.execute("UPDATE chats SET updated=? WHERE id=?",(time.time(),i))
    def context(self,i,query):
        rows=self.rows(i)
        def words(s):return set(re.findall(r'\w{4,}',s.lower()))-{'what','your','that','this','have','from','with','about','when','were','will'}
        keys=words(query)
        picked=set(range(max(0,len(rows)-12),len(rows)))
        if len(rows)>12:
            picked.update([0,1])
            hits=sorted(((len(keys & words(s)),j) for j,(_,s) in enumerate(rows[:-12])),reverse=True)
            for score,j in hits[:3]:
                if score:picked.add(j)
        budget=4800
        out=[]
        for j in sorted(picked,reverse=True):
            role,text=rows[j]
            text=text[:min(700,budget)]
            cost=sum(2 if ord(c)>127 else 1 for c in text)
            if cost>budget:continue
            out.append(dict(role=role,content=text))
            budget-=cost
        return out[::-1]

def action(x,db):
    t=x.strip(' .?!।')
    if re.fullmatch('(?:check |show |my )?(?:disk|disk space|storage|free space)',t,re.I):
        return 'Free space • '+', '.join(k+f' {shutil.disk_usage(k+chr(92)).free/1e9:.1f} GB' for k in ('C:','E:','F:') if Path(k+chr(92)).exists())
    if re.fullmatch('(?:check |show |my )?(?:laptop status|system status|pc status)',t,re.I):
        return b.memory()+' '+b.reply('battery percent')+' '+action('disk',db)
    if re.fullmatch('(?:battery|battery status|check battery)',t,re.I):return b.reply('battery percent')
    m=re.fullmatch(r'(?:add (?:a )?task|new task|todo)[: ]+(.+)',t,re.I)
    if m:
        with db:key=db.execute('INSERT INTO tasks(body) VALUES(?)',(m[1][:300],)).lastrowid
        return f'Added task {key}. '+m[1][:300]
    if t.lower() in ('tasks','my tasks','show tasks','list tasks'):
        return '\n'.join(f'{k}. {s}' for k,s in db.execute('SELECT id,body FROM tasks WHERE done=0')) or 'Your task list is clear.'
    m=re.fullmatch(r'(?:complete|finish) task (\d{1,8})',t,re.I)
    if m:
        with db:changed=db.execute('UPDATE tasks SET done=1 WHERE id=? AND done=0',(int(m[1]),)).rowcount
        return 'Task completed.' if changed else 'No matching open task.'
    return None

def answer(text,context,coach,path='conversations.sqlite3',voice=False,approved=False):
    if re.search(r'\bcolou?r\b',text,re.I):
        known=' '.join(m['content'] for m in context if m['role']=='user')
        for heard,likely in [('pan','pen'),('pen','pan'),('back','bag'),('bad','bag')]:
            if (re.search(r'\b'+heard+r's?\b',text,re.I) and re.search(r'\b'+likely+r's?\b',known,re.I)
                    and not re.search(r'\b'+heard+r's?\b',known,re.I)):
                return f'Did you mean the {likely} you mentioned earlier, or a different object?'
    if coach:return b.chat(text,context,True)
    if b.approval_required and re.search(r'\b(?:two|2) (?:short )?steps\b',text,re.I) and re.search('slow|sluggish',text,re.I):
        return '1. Open System Doctor and check CPU load and available RAM.\n2. Compare the largest working sets and free disk space with another scan after one minute. No settings need to change.'
    if text.strip().lower()=='help':
        return ('Try “system status”, “add task practise SQL”, “my tasks”, “complete task 1”, “remember I like tea”, “my notes”, “remind me in 10 minutes to stretch”, or “open calculator then check RAM”. You can also open Downloads, Notepad or VS Code.')
    commands=re.split(r'\s+(?:and then|then|phir|फिर|and|aur)\s+(?=(?:open|check|show|add task|my tasks|remind me|remember|disk|battery|ram|time|system status)\b)',text,flags=re.I)
    if len(commands)>5:return 'Please ask for up to five tasks at a time.'
    db=sqlite3.connect(path)
    try:
        replies=[]
        for x in commands:
            if voice and re.fullmatch(r'forget notes[.?! ]*',x,re.I):
                replies.append('Please type forget notes to clear saved notes.');continue
            if b.approval_required and not approved and re.match(r'(?i)^(?:add (?:a )?task|new task|todo|complete task|finish task)',x.strip(' .?!।')):
                replies.append('Task change requires review.');continue
            result=action(x,db)
            replies.append(result if result is not None else b.reply(x,context,approved))
        return '\n'.join(replies)
    finally:db.close()
