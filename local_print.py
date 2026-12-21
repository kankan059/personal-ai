"""Print escaped, self-contained HTML using a disposable offline browser profile."""
import subprocess,tempfile,os,re
from html import escape
from pathlib import Path
def inline(s):
    s=escape(s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
    return re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
def pdf(body):
    from note_export import blocks,table_rows
    browser=next((Path(os.environ[env])/name for env in ('ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA') if env in os.environ for name in ['Microsoft/Edge/Application/msedge.exe','Google/Chrome/Application/chrome.exe'] if (Path(os.environ[env])/name).is_file()),None)
    if not browser:raise RuntimeError('Local Edge or Chrome installation required for PDF.')
    doc="""<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'"><style>
    @page{size:A4;margin:19mm}body{font:11.5pt/1.45 "Segoe UI","Nirmala UI";color:#162839;overflow-wrap:anywhere;print-color-adjust:exact;-webkit-print-color-adjust:exact}
    h1,h2,h3{break-after:avoid;line-height:1.2}h1{font-size:22pt;border-bottom:2px solid #167369;padding-bottom:10px}
    h2{font-size:16pt;color:#104c59}h3{font-size:13pt}p{margin:.5em 0}pre,code{font:10pt/1.45 Consolas;background:#edf3f7}pre{padding:12px;white-space:pre-wrap;border-left:3px solid #167369;break-inside:avoid}
    table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:10pt;margin:1em 0}tr{break-inside:avoid}th,td{border:1px solid #b7ccd5;padding:6px;text-align:left;vertical-align:top}th{background:#20465a;color:white}th code{background:none}tbody tr:nth-child(odd){background:#f0f6f7}blockquote{border-left:3px solid #167369;margin:1em 0;padding-left:12px}</style>"""
    for k,v in blocks(body):
        if k=='table':
            rows=table_rows(v)
            doc+='<table>'
            for i,row in enumerate(rows):
                cell='td' if i else 'th'
                doc+=('<thead>' if not i else '')+'<tr>'+''.join(f'<{cell}>{inline(c)}</{cell}>' for c in row)+'</tr>'+('</thead><tbody>' if not i else '')
            doc+='</tbody></table>'
        elif k=='code':doc+='<pre>'+escape(v)+'</pre>'
        elif k=='bullet':doc+='<p>• '+inline(v)+'</p>'
        else:
            tag='blockquote' if k=='quote' else k
            doc+=f'<{tag}>{inline(v)}</{tag}>'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        t=Path(tmp);src=t/'notes.html';out=t/'notes.pdf'
        src.write_text(doc,'utf8')
        args=[str(browser),'--headless','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-component-update','--disable-sync','--disable-extensions','--disable-gpu','--host-resolver-rules=MAP * ~NOTFOUND','--user-data-dir='+str(t/'profile'),'--no-pdf-header-footer','--print-to-pdf='+str(out),src.as_uri()]
        subprocess.run(args,timeout=45,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        if not out.exists():raise RuntimeError('Browser did not produce a PDF.')
        return out.read_bytes()
