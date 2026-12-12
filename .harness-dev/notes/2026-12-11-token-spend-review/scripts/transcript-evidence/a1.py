import json,collections,statistics as st,re
R=json.load(open('orch.json'))
def kind(r):
    d=(r['desc']+' '+r['first'][:600]).lower()
    if 'continu' in d: return 'continuation'
    if 'fix cycle' in d or 'fix-cycle' in d or 'review report' in d or 'reviews/' in d: return 'fix'
    if 'generat' in d or 'plan' in d[:80] or 'batch' in d: return 'planning'
    return 'impl'
K=collections.defaultdict(list)
for r in R: K[kind(r)].append(r)
for k,v in K.items():
    pr=[len(r['plan']) for r in v]; fr=[len(r['fix']) for r in v]
    print(k,len(v),'planreads',sum(pr),'runs>=1',sum(1 for x in pr if x),'runs>=2',sum(1 for x in pr if x>1),'fixreads',sum(fr),'runs>=2',sum(1 for x in fr if x>1),'medturns',st.median([r['turns'] for r in v]))
# when are repeated plan reads
rep=[r['plan'] for r in R if len(r['plan'])>1][:15]; print('repeat plan read turns sample',rep)
# turns at end
T=[r['turns'] for r in R]; print('turn dist', collections.Counter(min(t//5*5,40) for t in T))
# gaps
g=[x for r in R for x in r['gaps']]; print('gaps>5min',len(g),'by prev tool',collections.Counter(x[2] for x in g))
print('gap median s',st.median([x[1] for x in g]) if g else 0)
rb=[x for r in R for x in r['rebuild']]; print('rebuilds',len(rb),'prev tool',collections.Counter(x[2] for x in rb),'with gap>300',sum(1 for x in rb if x[3] and x[3]>300), 'cw tokens',sum(x[1] for x in rb))
tc=collections.Counter()
for r in R: tc.update(r['tools'])
print('tools',tc.most_common(15))
print('TaskOutput per run median',st.median([r['tools'].get('TaskOutput',0) for r in R]),'Agent',st.median([r['tools'].get('Agent',0) for r in R]))
