import json, collections, re
rows=json.load(open('rows.json'))
cat=collections.Counter(); size=collections.Counter()
for r in [r for r in rows if r['role']=='harness:orchestrator']:
    calls={}
    for line in open(r['f'],errors='ignore'):
        try: e=json.loads(line)
        except: continue
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        c=m.get('content')
        if not isinstance(c,list): continue
        for b in c:
            if b.get('type')=='tool_use' and b['name']=='Bash': calls[b['id']]=b['input'].get('command','')
            if b.get('type')=='tool_result' and b.get('tool_use_id') in calls:
                cmd=calls[b['tool_use_id']].strip()
                first=re.split(r'[\s;|&]',re.sub(r'^(cd [^;&]+(&&|;)\s*)','',cmd))[0]
                k=first
                if first=='git': k='git '+cmd.split('git',1)[1].split()[0] if len(cmd.split('git',1)[1].split()) else 'git'
                if 'harness' in cmd and ('.sh' in cmd or '.py' in cmd or 'node ' in cmd): k='harness script'
                cat[k]+=1; size[k]+=len(json.dumps(b.get('content')))
for k,v in cat.most_common(18): print(f"{k:28} {v:5}  {size[k]/1e6:5.2f}M chars")
