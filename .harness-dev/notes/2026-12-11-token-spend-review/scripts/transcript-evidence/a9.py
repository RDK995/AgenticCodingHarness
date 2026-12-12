import json,statistics as st
R=json.load(open('orch.json'))
f1=[]
for r in R:
    for line in open(r['f'],errors='ignore'):
        try:e=json.loads(line)
        except: continue
        if e.get('type')=='assistant':
            u=(e.get('message') or {}).get('usage') or {}
            f1.append((u.get('cache_read_input_tokens',0),u.get('cache_creation_input_tokens',0),u.get('input_tokens',0))); break
cr=[x[0] for x in f1]; cw=[x[1] for x in f1]
print('turn1 n',len(f1),'cache_read median',st.median(cr),'p10',sorted(cr)[len(cr)//10],'cache_write median',st.median(cw),'p90',sorted(cw)[int(.9*len(cw))])
print('turn1 runs with cache_read<5000',sum(1 for x in cr if x<5000))
print('turn1 total cw',sum(cw)/1e6,'M')
