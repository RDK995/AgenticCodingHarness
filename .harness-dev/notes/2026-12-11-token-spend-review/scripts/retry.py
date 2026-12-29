import json, collections, re
rows=json.load(open('rows.json'))
def fam(m): m=str(m); return 'opus' if 'opus' in m else 'sonnet' if 'sonnet' in m else 'haiku'
P={'haiku':(1,1.25,0.1,5),'sonnet':(3,3.75,.3,15),'opus':(5,6.25,.5,25)}
def cost(r):
    a,b,c,d=P[fam(r['model'])]; return (r['in']*a+r['cw']*b+r['cr']*c+r['out']*d)/1e6
T=sum(cost(r) for r in rows if fam(r['model']))
w=[r for r in rows if r['role']=='harness:worker']
rt=[r for r in w if re.search(r'retry|attempt [2-9]|attempt|re-?try|top\)',r['desc'],re.I)]
print(f"workers {len(w)} ${sum(map(cost,w)):.0f}; retries {len(rt)} ${sum(map(cost,rt)):.0f} ({100*sum(map(cost,rt))/T:.1f}% of all)")
fx=[r for r in w if re.search(r'-C\d|fix',r['desc'],re.I)]
print(f"fix-cycle workers {len(fx)} ${sum(map(cost,fx)):.0f}")
o=[r for r in rows if r['role']=='harness:orchestrator']
cont=[r for r in o if 'continu' in r['desc'].lower()]
print(f"orch continuations {len(cont)} ${sum(map(cost,cont)):.0f} of orch ${sum(map(cost,o)):.0f}")
# orchestrator: turns ~ number of agents spawned
import statistics as st
print('orch median Agent calls', st.median(r['toolcount'].get('Agent',0) for r in o), 'median Bash', st.median(r['toolcount'].get('Bash',0) for r in o), 'median Read', st.median(r['toolcount'].get('Read',0) for r in o))
# reviewer cycles
rv=[r for r in rows if r['role']=='harness:reviewer']
c2=[r for r in rv if re.search(r'cycle[ -]?[2-9]',r['desc'],re.I)]
print(f"reviewer runs {len(rv)} ${sum(map(cost,rv)):.0f}; cycle>=2 {len(c2)} ${sum(map(cost,c2)):.0f}")
print(f"orch fix cycles ${sum(cost(r) for r in o if 'fix' in r['desc'].lower()):.0f}")
