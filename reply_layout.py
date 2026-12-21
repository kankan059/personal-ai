import re

def mode(text,context):
    x=text.lower()
    if re.search(r'\b(?:one line|one sentence|briefly|short answer|just the answer|one word|paragraph only|quiz me|hint only)\b',x):return ''
    if re.search(r'\b(?:road\s*map|learning path|study plan|learning plan|study schedule|syllabus)\b',x):return 'roadmap'
    if re.search(r'\b(?:vs|versus|compare|comparison|difference between|farak|antar)\b',x):return 'comparison'
    if re.search(r'\b(?:how to|how do i|steps|step.by.step|setup|tutorial|kaise|install|guide me|day\s*\d+)\b',x):return 'guide'
    if re.search(r'\b(?:explain|teach|samjhao|samjha|detail|example|example do|lesson|what is|kya hota|kya hai|dry run|example code)\b',x):return 'lesson'
    if re.search(r'\b(?:debug|traceback|bug|fix this code|syntax error)\b',x):return 'debug'
    return 'adaptive'

def explicit_format(text):
    return re.search(r'\b(?:tables?|tabular|columns?|bullets?|headings?|code|snippets?|markdown|format|only|matrix|checklist|json|csv|lists?|chart|fenced|program|function)\b',text,re.I)

def choose(text,context,coach=False):
    m=mode(text,context)
    if explicit_format(text):
        return 'adaptive'
    if not m:return ''
    return 'adaptive' if coach or m in ('lesson','guide') else m

def instructions(m):
    if m=='teaching':
        return ' Fill all fields in order. Use clear short paragraphs, a concrete example, and a trace with 2 to 5 short steps. Use fenced code in the example when useful. Explain the result. No filler.'
    if m=='adaptive':
        return (
            ' Return JSON blocks in reading order. Match the requested format and length first.'
            ' For small talk or simple facts use one short paragraph only. For detailed answers start with the answer,'
            ' then use short descriptive heading blocks, one bullet per key point or one step per ordered action.'
            ' Use a table block for comparisons or tabular data, with | separated cells, header first, newline per row.'
            ' Use a code block for runnable examples or commands, raw code with real line breaks and indentation.'
            ' No markdown prefixes on headings or list items. Use only relevant blocks. Keep explanations concise.'
        )
    if m=='roadmap':
        return ' Build a progressive roadmap with 4 to 6 phases unless otherwise requested. Give one sentence per goal and exercise. Use self-contained offline exercises requiring no downloads, installations or system changes. Give an actionable first task.'
    if m:return ' Give a structured '+m+' with specific details. Fence code samples in Markdown.'
    return ' Respond briefly in the requested format.'

def structure(m):
    item={'type':'string'}
    if m=='teaching':
        props=dict(concept=item,why=item,example=item,trace=dict(type='array',items=item,minItems=2,maxItems=5),result=item,practice=item)
        return dict(type='object',properties=props,required=list(props))
    if not m:return dict(type='object',properties=dict(spoken_answer=item),required=['spoken_answer'])
    if m=='adaptive':
        kind=dict(type='string',enum=['paragraph','heading','bullet','step','code','table'])
        block=dict(type='object',properties=dict(kind=kind,text=item),required=['kind','text'])
        return dict(type='object',properties=dict(blocks=dict(type='array',items=block,minItems=1,maxItems=32)),required=['blocks'])
    if m=='roadmap':
        keys=['topic','goal','practice']
        phase=dict(type='object',properties=dict.fromkeys(keys,item),required=keys)
        return dict(type='object',properties=dict(summary=item,phases=dict(type='array',items=phase,minItems=2,maxItems=8),first_task=item),required=['summary','phases','first_task'])
    names={'guide':['summary','steps','example','check'],'lesson':['summary','key_points','example','practice'],'debug':['summary','cause','corrected_code','test'],'comparison':['summary','left_name','right_name','rows','recommendation']}[m]
    props=dict.fromkeys(names,item)
    for k in ('steps','key_points'):
        if k in props:props[k]=dict(type='array',items=item,minItems=2,maxItems=5)
    if 'rows' in props:
        keys=['feature','left','right']
        props['rows']=dict(type='array',minItems=2,maxItems=5,items=dict(type='object',properties=dict.fromkeys(keys,item),required=keys))
    return dict(type='object',properties=props,required=names)

def cell(x):return str(x).replace('\n',' ').replace('|','\\|').strip()

def table(text):
    rows=[re.split(r'(?<!\\)\s*\|\s*',line.strip().strip('|').strip())
          for line in text.splitlines() if line.strip()]
    if len(rows)<2 or len(rows[0])<2:return text
    if all(re.fullmatch(r':?-+:?',c) for c in rows[1]):rows.pop(1)
    width=max(map(len,rows))
    rows.insert(1,['---']*width)
    return '\n'.join('| '+' | '.join(row+['']*(width-len(row)))+' |' for row in rows)

def blocks(items):
    out=[]
    last=None
    step=0
    for item in items:
        kind=item['kind']
        s=item['text'].strip('\r\n') if kind=='code' else item['text'].strip()
        if not s:continue
        if kind=='heading':s='## '+s.lstrip('# ').strip('*')
        elif kind in ('bullet','step'):
            step=step+1 if last=='step' else 1
            s=(f'{step}. ' if kind=='step' else '- ')+re.sub(r'^(?:\d+[.)]|[-*•])\s+','',s)
        elif kind=='table':s=table(s)
        elif kind=='code' and not s.startswith('```'):s='```\n'+s+'\n```'
        elif kind=='paragraph':s=paragraphs(s)
        if last==kind and kind in ('bullet','step'):out[-1]+='\n'+s
        else:out.append(s)
        last=kind
    return '\n\n'.join(out)

def compose(m,obj):
    if m=='teaching':
        trace='\n'.join(str(i)+'. '+step.strip() for i,step in enumerate(obj['trace'],1))
        return '\n\n'.join([obj['concept'].strip(),'## Why it works\n'+obj['why'].strip(),'## Worked example\n'+obj['example'].strip(),'## Step by step\n'+trace,'**Result**  '+obj['result'].strip(),'## Your turn\n'+obj['practice'].strip()])
    if not m:return paragraphs(obj['spoken_answer'].strip())
    if m=='adaptive':return blocks(obj['blocks'])
    out=[obj['summary'].strip()]
    if m=='roadmap':
        for i,p in enumerate(obj['phases'],1):
            topic=re.sub(r'^(?:phase\s*)?\d+[.): -]+','',p['topic'].strip(),flags=re.I)
            out.append(f"## {i}. {topic}\n{p['goal'].strip()}\n\n**Practice:** {p['practice'].strip()}")
        out.append('## Start today\n'+obj['first_task'].strip())
        return '\n\n'.join(out)
    if m=='guide' and 'git init' in str(obj) and '.git' in obj.get('check','') and ('dir' in obj['check'] or 'ls' in obj['check']):
        obj['check']='Run '+chr(96)+'git status'+chr(96)+' from the project folder. In PowerShell, '+chr(96)+'Get-ChildItem -Force'+chr(96)+' also shows the hidden .git folder.'
    if m=='comparison':
        out+=['| Feature | '+cell(obj['left_name'])+' | '+cell(obj['right_name'])+' |\n| --- | --- | --- |\n'+'\n'.join('| '+' | '.join(cell(r[k]) for k in ['feature','left','right'])+' |' for r in obj['rows'])]
    for k,title in [('steps','Steps'),('key_points','Key points'),('cause','Why it happens'),('example','Example'),('corrected_code','Correction'),('test','How to test'),('check','Check your work'),('practice','Try it'),('recommendation','When to use each')]:
        s=obj.get(k)
        if not s:continue
        if isinstance(s,list):s='\n'.join((str(i)+'. ' if k=='steps' else '- ')+re.sub(r'^(?:\d+[.)]|[-*])\s*','',v.strip()) for i,v in enumerate(s,1))
        if (k=='corrected_code' or (k=='example' and re.match(r'(?i)^(git |def |SELECT |#include|print\(|const |class |CREATE TABLE )',s.strip()))) and '```' not in s:s='```\n'+s.strip()+'\n```'
        out.append('## '+title+'\n'+s.strip())
    return '\n\n'.join(out)

def split_lists(text):
    """Repair inline list runs while leaving unrelated numbers and code alone."""
    marker=re.compile(r'(?<!\S)(?:\*\*)?(\d{1,2})[.)]:?(?:\*\*)?[ \t]+(?=\S)')
    result=[]
    for line in text.split('\n'):
        if line.lstrip().startswith(('|','#','    ')) or line.startswith(('    ','\t')):
            result.append(line);continue
        matches=[m for m in marker.finditer(line) if line[:m.start()].count(chr(96))%2==0]
        nums=[int(m[1]) for m in matches]
        for j in reversed(range(len(matches))):
            m=matches[j]
            if not ((j and nums[j-1]+1==nums[j]) or (j+1<len(nums) and nums[j]+1==nums[j+1])):continue
            prefix=line[:m.start()].rstrip()
            sep=('\n\n' if j==0 else '\n') if prefix else ''
            bold='**' if m[0].count('**')==1 else ''
            line=prefix+sep+str(nums[j])+'. '+bold+line[m.end():]
        line=re.sub(r'(?<=\S)[ \t]+(?=[-*] \*\*[^*]+\*\*)','\n',line)
        result.append(line)
    return '\n'.join(result)

def paragraphs(msg):
    if len(msg)<240 or '\n' in msg or '```' in msg:return msg
    chunks=re.split(r'(?<=[.!?।]) +(?=[A-Z\u0900-\u097f])',msg)
    return '\n\n'.join(' '.join(chunks[i:i+2]) for i in range(0,len(chunks),2))
