import json, sys, os, glob, time, collections, re
root = os.path.expanduser('~/.claude/projects')
days = float(sys.argv[1]) if len(sys.argv)>1 else 14
cut = time.time()-days*86400
rows=[]
for proj in glob.glob(root+'/-Users-ryankenny-Projects-FootballGame*'):
    for f in glob.glob(proj+'/*.jsonl')+glob.glob(proj+'/*/subagents/*.jsonl'):
        if os.path.getmtime(f)<cut: continue
        sub = '/subagents/' in f
        role='main'; model=None; desc=''
        if sub:
            m=f[:-6]+'.meta.json'
            try:
                mj=json.load(open(m)); role=mj.get('agentType','?'); desc=mj.get('description','')
            except: role='sub?'
        seen={}; first_user=None; ctx_peak=0; tool_res=collections.Counter(); tool_calls=collections.Counter()
        skill=None
        for line in open(f, errors='ignore'):
            try: e=json.loads(line)
            except: continue
            t=e.get('type')
            if t=='user' and first_user is None:
                c=e.get('message',{}).get('content')
                first_user = c if isinstance(c,str) else json.dumps(c)[:400]
            if t=='user':
                c=e.get('message',{}).get('content')
                if isinstance(c,list):
                    for b in c:
                        if b.get('type')=='tool_result':
                            cc=b.get('content'); s=len(json.dumps(cc)) if cc else 0
                            tool_res[b.get('tool_use_id')]=s
                if isinstance(c,str) and '<command-name>' in c and skill is None:
                    mm=re.search(r'<command-name>/?([^<]+)<',c); skill=mm.group(1) if mm else None
            if t=='assistant':
                msg=e.get('message',{}); mid=msg.get('id'); u=msg.get('usage') or {}
                model=msg.get('model',model)
                for b in msg.get('content') or []:
                    if b.get('type')=='tool_use':
                        nm=b['name']
                        if nm=='Skill' and skill is None: skill=b.get('input',{}).get('skill')
                        tool_calls[(b['id'],nm)]=1
                if mid: seen[mid]=u
        if not seen: continue
        tot=collections.Counter()
        for u in seen.values():
            tot['in']+=u.get('input_tokens',0); tot['cw']+=u.get('cache_creation_input_tokens',0)
            tot['cr']+=u.get('cache_read_input_tokens',0); tot['out']+=u.get('output_tokens',0)
            ctx=u.get('input_tokens',0)+u.get('cache_creation_input_tokens',0)+u.get('cache_read_input_tokens',0)
            ctx_peak=max(ctx_peak,ctx)
        # tool result bytes by tool name
        tb=collections.Counter()
        for (tid,nm) in tool_calls: tb[nm]+=tool_res.get(tid,0)
        rows.append(dict(f=f,proj=os.path.basename(proj),sub=sub,role=role,desc=desc,model=model,turns=len(seen),peak=ctx_peak,skill=skill,mtime=os.path.getmtime(f),first=(first_user or '')[:200],toolbytes=dict(tb),toolcount=dict(collections.Counter(nm for _,nm in tool_calls)),**tot))
json.dump(rows,open(os.path.dirname(__file__)+'/rows.json','w'))
print(len(rows))
