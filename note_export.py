"""Local document generation. No links, macros or user-supplied commands."""
from pathlib import Path
import sys,re,tempfile,subprocess,time,io
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'docdeps'))
def table_rows(text):
    rows=[]
    for s in text.splitlines():
        if not s.strip():continue
        cols=[v.strip().replace(r'\|','|') for v in re.split(r'(?<!\\)\|',s.strip().strip('|'))]
        if all(re.fullmatch(':?-{2,}:?',v) for v in cols):continue
        rows.append(cols)
    if not rows:return []
    width=max(map(len,rows))
    return [r+['']*(width-len(r)) for r in rows]

def blocks(md):
    for i,part in enumerate(md.split('```')):
        if i%2:
            first,sep,rest=part.partition('\n')
            yield 'code',rest.rstrip('\n') if sep and re.fullmatch(r'[\w+.#-]*',first.strip()) else part
            continue
        rows=[]
        for line in part.splitlines()+['']:
            line=line.strip()
            if line.startswith('|') and line.count('|')>=2:
                rows.append(line);continue
            if rows:
                yield 'table','\n'.join(rows);rows=[]
            if not line:continue
            if line.startswith('#'):yield 'h'+str(min(3,len(line)-len(line.lstrip('#')))),line.lstrip('# ')
            elif line.startswith(('- ','* ','• ')):yield 'bullet',line[2:]
            elif line.startswith('> '):yield 'quote',line[2:]
            else:yield 'p',line

def document(md):
    from docx import Document
    from docx.shared import Pt, Inches,RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    def mark(node,tag,**attrs):
        child=OxmlElement('w:'+tag)
        for k,v in attrs.items():child.set(qn('w:'+k),v)
        node.append(child)
    def write(p,s,header=False):
        for t in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)',s):
            if not t:continue
            code=t.startswith('`') and t.endswith('`')
            bold=t.startswith('**') and t.endswith('**')
            r=p.add_run(t[2:-2] if bold else t[1:-1] if code else t)
            if bold or header:r.bold=True
            if code:r.font.name='Consolas';r.font.size=Pt(10)
            if header:r.font.color.rgb=RGBColor.from_string('FFFFFF')
    d=Document()
    sect=d.sections[0];sect.page_width=Inches(8.5);sect.page_height=Inches(11)
    sect.left_margin=sect.right_margin=sect.top_margin=sect.bottom_margin=Inches(1)
    normal=d.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(12)
    normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.1
    for style,size in [('Title',19),('Heading 1',16),('Heading 2',14),('Heading 3',13)]:
        st=d.styles[style];st.font.name='Times New Roman';st.font.bold=True;st.font.size=Pt(size)
        st.font.color.rgb=RGBColor.from_string('142A3E')
        st.paragraph_format.keep_with_next=True;st.paragraph_format.space_before=Pt(10)
    footer=sect.footer.paragraphs[0];footer.alignment=2
    r=footer.add_run('MIRA    /    STUDY NOTES      •      ');r.font.size=Pt(9)
    mark(footer._p,'fldSimple',instr='PAGE')
    for idx,(kind,val) in enumerate(blocks(md)):
        if kind=='table':
            rows=table_rows(val)
            if not rows:continue
            if len(rows[0])>20:raise ValueError('Split tables wider than 20 columns.')
            t=d.add_table(rows=0,cols=len(rows[0]));t.style='Table Grid'
            for j,row in enumerate(rows):
                tr=t.add_row()
                if not j:mark(tr._tr.get_or_add_trPr(),'tblHeader')
                for c,s in zip(tr.cells,row):
                    mark(c._tc.get_or_add_tcPr(),'shd',fill='20465A' if not j else ('ECF4F6' if j%2 else 'FFFFFF'))
                    p=c.paragraphs[0];p.paragraph_format.space_before=Pt(4)
                    write(p,s,not j)
                    for r in p.runs:r.font.size=Pt(10.5)
            continue
        if kind=='code':
            p=d.add_paragraph()
            mark(p._p.get_or_add_pPr(),'shd',fill='EDF2F7')
            p.paragraph_format.left_indent=Pt(8)
            p.paragraph_format.line_spacing=1.12
            p.paragraph_format.keep_together=len(val)<650
            r=p.add_run(val.expandtabs(4));r.font.name='Consolas';r.font.size=Pt(10)
            r.font.color.rgb=RGBColor.from_string('153F49');continue
        style={'h1':'Title' if not idx else 'Heading 1','h2':'Heading 1','h3':'Heading 2','bullet':'List Bullet','quote':'Quote'}.get(kind,'Normal')
        write(d.add_paragraph(style=style),val)
    return d

def save(body,title,ext,folder):
    if ext not in ('pdf','docx') or not body.strip():raise ValueError('Choose a non-empty note.')
    folder.mkdir(exist_ok=True)
    base=time.strftime('%Y-%m-%d-')+(re.sub(r'[^\w-]+','-',title).strip('-')[:64] or 'Study-note')
    d=document(body)
    if ext=='docx':
        buf=io.BytesIO();d.save(buf);data=buf.getvalue()
    else:
        from local_print import pdf as render_pdf
        try:
            data=render_pdf(body)
            if not data.startswith(b'%PDF'):raise RuntimeError('Invalid PDF')
        except (OSError,RuntimeError,subprocess.TimeoutExpired):
            with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
                src=Path(tmp)/'note.docx';pdf=src.with_suffix('.pdf')
                d.save(src)
                r=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-File',str(ROOT/'print_note.ps1'),str(src),str(pdf)],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=70)
                if r.returncode or not pdf.exists():raise RuntimeError('Local Word PDF export failed. Check desktop Word or save DOCX instead. '+r.stderr.decode(errors='replace')[:150])
                data=pdf.read_bytes()
                if not data.startswith(b'%PDF'):raise ValueError('Invalid PDF output.')
    for i in range(1,10000):
        p=folder/(base+('' if i==1 else '-'+str(i))+'.'+ext)
        try:
            with p.open('xb') as f:f.write(data)
            return p
        except FileExistsError:continue
    raise FileExistsError('Please choose another name.')
