import json, collections, re
rows=json.load(open('rows.json'))
def fam(m): m=str(m); return 'opus' if 'opus' in m else 'sonnet' if 'sonnet' in m else 'haiku'
P={'haiku':(1,1.25,0.1,5),'sonnet':(3,3.75,.3,15),'opus':(5,6.25,.5,25)}
def cost(r):
    a,b,c,d=P[fam(r['model'])]; return (r['in']*a+r['cw']*b+r['cr']*c+r['out']*d)/1e6
orch=[r for r in rows if r['role']=='harness:orchestrator']
ph=collections.Counter(); phc=collections.Counter()
for r in orch:
    d=r['desc'].lower()
    k='fix' if 'fix' in d else 'impl' if 'impl' in d else 'plan' if 'plan' in d else 'other'
    ph[k]+=1; phc[k]+=cost(r)
print('orch phases', dict(ph), {k:round(v) for k,v in phc.items()})
print([r['desc'] for r in orch[:15]])
mil=collections.Counter()
for r in rows:
    m=re.search(r'\bM(\d+[a-z]?)',r['desc'])
    if m: mil[m.group(1)]+=cost(r)
print('milestones seen', len(mil), 'median $/milestone(subagents only)', sorted(mil.values())[len(mil)//2])
rv=[r for r in rows if r['role']=='harness:reviewer']
print('reviewer descs', collections.Counter(re.sub(r'M\d+[a-z]?','M',r['desc']) for r in rv).most_common(6))
w=[r for r in rows if r['role']=='harness:worker']
print('worker opus descs sample', [r['desc'] for r in w if fam(r['model'])=='opus'][:12])
