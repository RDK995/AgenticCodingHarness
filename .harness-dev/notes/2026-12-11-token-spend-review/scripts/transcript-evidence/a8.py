import json,collections,re
R=json.load(open('orch.json'))
first_top=0; retry_top=0; ex=[]; reasons=collections.Counter(); tot_tasks=0; retried=0
for r in R:
    seen=collections.defaultdict(list)
    for st,mo,ds,pl in r['agents']:
        if not st or 'worker' not in st: continue
        t=re.search(r'\bT\d+[a-z]?\b',ds); key=t.group(0) if t else ds
        seen[key].append((mo,ds))
    for k,v in seen.items():
        tot_tasks+=1
        if len(v)>1: retried+=1
        for i,(mo,ds) in enumerate(v):
            if mo=='opus':
                if i==0: first_top+=1; ex.append(ds) 
                else: retry_top+=1
print('tasks(approx)',tot_tasks,'with >1 worker run in same orch run',retried,'opus first dispatch',first_top,'opus after earlier attempt',retry_top)
import random; random.seed(2); print(random.sample(ex,12))
