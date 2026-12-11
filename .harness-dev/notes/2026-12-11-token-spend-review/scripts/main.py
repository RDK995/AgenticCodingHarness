import json, collections, re
rows=json.load(open('rows.json'))
def cost(r): return (r['in']*5+r['cw']*6.25+r['cr']*.5+r['out']*25)/1e6
ms=[r for r in rows if r['role']=='main' and 'opus' in str(r['model'])]
def kind(r):
    s=(r['skill'] or '')
    f=r['first']
    if 'implement-loop' in f or 'loop' in s: return 'implement-loop'
    if s: return s
    m=re.search(r'harness:[a-z-]+',f)
    if m: return m.group(0)
    if 'SYSTEM NOTIFICATION' in f or 'task-notification' in f: return 'notification'
    return 'interactive/other'
g=collections.defaultdict(list)
for r in ms: g[kind(r)].append(r)
T=sum(cost(r) for r in ms)
for k,v in sorted(g.items(), key=lambda kv:-sum(cost(r) for r in kv[1])):
    print(f"{k:34} n={len(v):4} {100*sum(cost(r) for r in v)/T:5.1f}%  turns={sum(r['turns'] for r in v)} medPeak={sorted(r['peak'] for r in v)[len(v)//2]/1e3:.0f}k imgs={sum(r['toolcount'].get('Read',0) for r in v)}")
print()
for r in sorted(ms,key=cost,reverse=True)[:12]:
    print(f"${cost(r):6.1f} turns={r['turns']:4} peak={r['peak']/1e3:4.0f}k {kind(r):22} {r['proj'][-25:]} reads={r['toolcount'].get('Read',0)} agents={r['toolcount'].get('Agent',0)} | {r['first'][:90]!r}")
