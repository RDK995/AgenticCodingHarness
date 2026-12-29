import json, collections, re
rows=json.load(open('rows.json'))
for role in ('harness:orchestrator','main','harness:reviewer'):
    files=collections.Counter(); sizes=collections.Counter(); img=0; txt=0; lim=0
    for r in [r for r in rows if r['role']==role]:
        calls={}
        for line in open(r['f'],errors='ignore'):
            try: e=json.loads(line)
            except: continue
            c=e.get('message',{}).get('content') if isinstance(e.get('message'),dict) else None
            if not isinstance(c,list): continue
            for b in c:
                if b.get('type')=='tool_use' and b['name']=='Read': calls[b['id']]=b['input']
                if b.get('type')=='tool_result' and b.get('tool_use_id') in calls:
                    inp=calls[b['tool_use_id']]; p=inp.get('file_path','')
                    p=re.sub(r'.*/(Projects|Tools)/[^/]+/','',p)
                    cc=b.get('content'); s=json.dumps(cc)
                    if '"image"' in s[:200]: img+=1; key='[image] '+p.rsplit('.',1)[-1]
                    else:
                        txt+=len(s); key=re.sub(r'\d+','N',p)
                    if inp.get('limit') or inp.get('offset'): lim+=1
                    files[key]+=1; sizes[key]+=0 if '"image"' in s[:200] else len(s)
    print(f"\n{role}: image reads={img}, text read chars={txt/1e6:.1f}M, ranged reads={lim}")
    for k,v in sizes.most_common(12): print(f"   {v/1e6:6.2f}M chars  x{files[k]:4}  {k}")
