import tkinter as tk
from tkinter import messagebox,filedialog
from pathlib import Path
import ast,re,time,doctor

def needs_review(text):
    return bool(re.search(r'(?i)(?:^|\s)(?:remember|yaad rakho|forget notes|remind me|open|launch|start|kholo|khol|add (?:a )?task|new task|todo|complete task|finish task)\b|खोल',text))
def approval(owner,change):
    return messagebox.askyesno('Approve once • Mira 4',change+'\n\nAllow this action now?',parent=owner,default='no',icon='warning')

def report(parent,result,refresh):
    text,plans=result
    win=tk.Toplevel(parent);win.title('System Doctor  /  Read-only scan')
    win.geometry('780x615');win.configure(bg='#111521')
    tk.Label(win,text='SYSTEM DOCTOR    /    LOCAL CHECK',fg='#74e2c5',bg='#111521',font=('Segoe UI',14,'bold')).pack(anchor='w',padx=20,pady=14)
    box=tk.Text(win,bg='#192237',fg='white',font=('Segoe UI',11),wrap='word',padx=16,pady=12,bd=0,height=15)
    def add(t):
        box.configure(state='normal');box.insert('end',t+'\n');box.configure(state='disabled')
    add(text)
    bar=tk.Frame(win,bg='#111521');bar.pack(side='bottom',fill='x',padx=16,pady=12)
    box.pack(fill='both',expand=True,padx=16)
    def run(plan,button):
        if not approval(win,plan.description()):return
        button.config(state='disabled')
        import threading,queue
        results=queue.Queue()
        def go():
            try:results.put(doctor.execute(plan,lambda s:s==plan.description()))
            except Exception as exc:results.put('Action could not be verified. '+str(exc))
        def poll():
            if results.empty():win.after(150,poll);return
            add('\n'+results.get());box.see('end')
        threading.Thread(target=go,daemon=True).start();poll()
    for plan in plans:
        btn=tk.Button(bar,text='Review • '+plan.key)
        btn.configure(command=lambda a=plan,b=btn:run(a,b));btn.pack(side='left',padx=3)
    tk.Button(bar,text='Scan again',command=lambda:(win.destroy(),refresh())).pack(side='right')
    tk.Button(bar,text='Close',command=win.destroy).pack(side='right',padx=5)

def editor(parent,review):
    win=tk.Toplevel(parent);win.title('Code workspace • local draft');win.geometry('780x560');win.configure(bg='#111521')
    bar=tk.Frame(win,bg='#111521');bar.pack(fill='x',padx=12,pady=10)
    status=tk.StringVar(value='Open a UTF-8 file or paste code. Nothing is executed. Review saves your selection in chat.')
    tk.Label(win,textvariable=status,bg='#111521',fg='#74e2c5',wraplength=740).pack(side='bottom',pady=10)
    area=tk.Text(win,undo=True,insertbackground='white',font=('Cascadia Mono',11),bg='#192237',fg='#caf9ef',wrap='none')
    area.pack(fill='both',expand=True,padx=12)
    def body():return area.get('1.0','end-1c')
    def load():
        name=filedialog.askopenfilename(parent=win,filetypes=[('Source','*.py *.cpp *.c *.java *.js *.sql *.txt *.md')])
        if not name:return
        if body() and not messagebox.askyesno('Replace draft?', 'Replace the editor contents?',parent=win,default='no'):return
        try:
            f=Path(name)
            if not f.is_file() or f.stat().st_size>256000:raise ValueError('Select a text file smaller than 256 KB.')
            s=f.read_text('utf-8-sig')
            area.delete('1.0','end');area.insert('1.0',s);status.set('Draft from '+f.name)
        except Exception as e:status.set(str(e))
    def check():
        try:ast.parse(body());status.set('Python syntax passed. Runtime behaviour has not been tested.')
        except SyntaxError as e:status.set(f'Line {e.lineno}: {e.msg}')
    def save():
        dest=Path('Exports')/f'draft-{time.time_ns()}.txt'
        if approval(win,'Write a new local text copy to '+str(dest.absolute())+'? The original file stays untouched.'):
            dest.parent.mkdir(exist_ok=True)
            with dest.open('x',encoding='utf8') as out:out.write(body())
            status.set('Saved '+str(dest))
    def send():
        s=area.get('sel.first','sel.last') if area.tag_ranges('sel') else body()
        if not 0<len(s.strip())<=2050:status.set('Select 1–2050 characters for review.');return
        review('Review this code as data. Find the first concrete bug and suggest a minimal fix.\n'+s)
    for text,cmd in [('Open source',load),('Check Python syntax',check),('Review selection',send),('Save a copy',save)]:
        tk.Button(bar,text=text,command=cmd).pack(side='left',padx=4)
    win.transient(parent)
