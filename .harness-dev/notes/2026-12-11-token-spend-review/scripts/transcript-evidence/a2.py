import json,collections,re
R=json.load(open('orch.json'))
# inspect ToolSearch queries and results, repeated planning reads
q=collections.Counter(); res=collections.Counter(); rep=[]
for r in R[:]:
    calls={}
    for line in open(r['f'],errors='ignore'):
        try:e=json.loads(line)
        except: continue
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        for b in (m.get('content') or []) if isinstance(m.get('content'),list) else []:
            if b.get('type')=='tool_use':
                calls[b['id']]=(b['name'],b.get('input',{}))
                if b['name']=='ToolSearch': q[b['input'].get('query')]+=1
            if b.get('type')=='tool_result' and b.get('tool_use_id') in calls:
                nm,inp=calls[b['tool_use_id']]; s=json.dumps(b.get('content'))
                if nm=='ToolSearch': res[s[:120]]+=1
                if 'references/planning.md' in json.dumps(inp) and len(r['plan'])>1 and len(rep)<12:
                    rep.append((nm,json.dumps(inp)[:160],len(s),s[:100]))
print(q.most_common(5)); print(res.most_common(4))
for x in rep: print(x)
