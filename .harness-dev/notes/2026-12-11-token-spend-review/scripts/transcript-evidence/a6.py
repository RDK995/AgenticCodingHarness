import json,glob,os,time,collections,re
root=os.path.expanduser('~/.claude/projects'); cut=time.time()-14*86400
img=collections.Counter(); imgsrc=collections.Counter(); skills_seq=collections.Counter(); peaks=[]
for proj in glob.glob(root+'/-Users-ryankenny-Projects-FootballGame*'):
  for f in glob.glob(proj+'/*.jsonl'):
    if os.path.getmtime(f)<cut: continue
    cur='(none)'; calls={}; n=0; seq=[]; ids=set(); peak=0
    for line in open(f,errors='ignore'):
        try:e=json.loads(line)
        except: continue
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        c=m.get('content')
        if isinstance(c,str) and '<command-name>' in c:
            mm=re.search(r'<command-name>/?([^<]+)<',c)
            if mm: cur=mm.group(1); seq.append(cur)
        if e.get('type')=='assistant':
            u=m.get('usage') or {}; peak=max(peak,u.get('input_tokens',0)+u.get('cache_read_input_tokens',0)+u.get('cache_creation_input_tokens',0))
        if not isinstance(c,list): continue
        for b in c:
            if b.get('type')=='tool_use': calls[b['id']]=(b['name'],b.get('input',{}))
            if b.get('type')=='tool_result' and b.get('tool_use_id') in calls and b['tool_use_id'] not in ids:
                ids.add(b['tool_use_id'])
                s=json.dumps(b.get('content'))
                if '"type": "image"' in s:
                    nm,inp=calls[b['tool_use_id']]; img[cur]+=1; imgsrc[nm+':'+os.path.basename(str(inp.get('file_path','')))[-25:]]+=0; imgsrc[nm]+=1
    if '/harness:implement' not in seq or len(set(seq))>1: pass
    skills_seq[len(set(x for x in seq if x.startswith('harness')))]+=1
    peaks.append((peak,seq[:8]))
print('image results by active skill',img.most_common(10)); print('by tool',[x for x in imgsrc.most_common(8) if x[1]])
print('distinct harness skills per main session',sorted(skills_seq.items()))
for p,s in sorted(peaks,reverse=True)[:8]: print(p,s)
