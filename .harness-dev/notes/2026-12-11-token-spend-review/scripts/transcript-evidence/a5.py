import json,collections,re,statistics as st
R=json.load(open('orch.json'))
# setup turns: number of tool calls before first worker Agent dispatch, by kind
def kind(r):
    d=r['desc'].lower()
    return 'cont' if 'contin' in d else ('fix' if 'fix' in d else 'impl')
setup=collections.defaultdict(list); ex={}
endsCont=collections.Counter()
for r in R:
    seq=[]; ids=set()
    for line in open(r['f'],errors='ignore'):
        try:e=json.loads(line)
        except: continue
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        c=m.get('content')
        if e.get('type')!='assistant' or not isinstance(c,list): continue
        for b in c:
            if b.get('type')=='tool_use' and b['id'] not in ids:
                ids.add(b['id']); inp=b.get('input',{})
                lab=b['name']+(':'+inp.get('subagent_type','') if b['name']=='Agent' else '')
                if b['name']=='SubagentHandback':
                    msg=inp.get('message','')[:400].upper()
                    endsCont['CONTINUE' if 'CONTINUE' in msg else ('REVIEW' if 'REVIEW' in msg else 'other')]+=1
                seq.append(lab)
    k=kind(r)
    i=next((j for j,x in enumerate(seq) if x=='Agent:harness:worker'),None)
    if i is not None: setup[k].append(i)
    if k not in ex and len(seq)>10: ex[k]=seq[:14]
for k,v in setup.items(): print(k,'calls before first worker: median',st.median(v),'p90',sorted(v)[int(.9*len(v))],'n',len(v))
for k,v in ex.items(): print(k,v)
print('handback outcome',endsCont)
# runs per milestone: extract milestone id from desc
ms=collections.Counter()
for r in R:
    m=re.search(r'\bM\d+[a-z]?\b',r['desc']+' '+r['first'][:300]); 
    if m: ms[m.group(0)]+=1
c=collections.Counter(ms.values()); print('orchestrator runs per milestone',sorted(c.items()))
# turns vs out
print('runs with turns>=20',sum(1 for r in R if r['turns']>=20),'of',len(R))
