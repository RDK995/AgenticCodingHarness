import json,glob,os,time,collections,re
root=os.path.expanduser('~/.claude/projects'); cut=time.time()-14*86400
agg=collections.Counter(); cnt=collections.Counter(); sess=0; turns=[]; readp=collections.Counter()
for proj in glob.glob(root+'/-Users-ryankenny-Projects-FootballGame*'):
  for f in glob.glob(proj+'/*.jsonl'):
    if os.path.getmtime(f)<cut: continue
    txt=open(f,errors='ignore').read()
    if 'harness:roast-requirements' not in txt: continue
    sess+=1; calls={}; ids=set(); mids=set()
    for line in txt.splitlines():
        try:e=json.loads(line)
        except: continue
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        if e.get('type')=='assistant' and m.get('id'): mids.add(m['id'])
        c=m.get('content')
        if not isinstance(c,list): continue
        for b in c:
            if b.get('type')=='tool_use': calls[b['id']]=(b['name'],b.get('input',{}))
            if b.get('type')=='tool_result' and b.get('tool_use_id') in calls and b['tool_use_id'] not in ids:
                ids.add(b['tool_use_id']); nm,inp=calls[b['tool_use_id']]; s=len(json.dumps(b.get('content')))
                k=nm
                if nm=='Bash' and 'requirements_doc' in inp.get('command',''): k='Bash:requirements_doc'
                if nm=='Read':
                    p=str(inp.get('file_path','')); k='Read:'+('png' if p.endswith('.png') else re.sub(r'.*/','',p))
                agg[k]+=s; cnt[k]+=1
    turns.append(len(mids))
print('roast sessions',sess,'median turns',sorted(turns)[len(turns)//2])
for k,v in agg.most_common(14): print(f'{k:40}{cnt[k]:5}{v/1e6:7.2f}M')
