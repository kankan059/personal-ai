import brain as b,sys,time,json
cases=[('A stack starts empty. Push 3 then 8 then pop once. What remains? Just the number.','3'),('SQL COUNT(column) counts NULL values. True or false? One word.','false'),('Python: what is len([1,2,3][1:])? Just the number.','2'),('Mere paas 14 pens the, maine 6 de diye. Kitne bache? Sirf digit likho.','8')]
for model in sys.argv[1:]:
 for q,expected in cases:
    start=time.monotonic()
    r=b.request('generate',dict(model=model,stream=False,raw=True,format={'type':'object','properties':{'answer':{'type':'string'}},'required':['answer']},prompt='<|im_start|>system\nReturn the final answer in JSON without explanation. /no_think<|im_end|>\n<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\nHere is my answer in JSON:\n',options=dict(num_thread=6,num_ctx=4096,num_predict=48,temperature=0)))
    try:ans=json.loads(r['response'])['answer'].strip().lower().strip(':.* ')
    except (KeyError,ValueError):ans='incomplete'
    print(model,expected,repr(ans[:70]),ans==expected,round(time.monotonic()-start,2),r.get('eval_count'),round(r['eval_count']*1e9/max(1,r['eval_duration']),1),flush=True)
