import json, collections, statistics as st, datetime
rows=json.load(open('rows.json'))
out=collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    if r['role'] not in ('main','harness:orchestrator','harness:worker','harness:reviewer','harness:verifier'): continue
    seen={}; ts={}
    for line in open(r['f'],errors='ignore'):
        try: e=json.loads(line)
        except: continue
        if e.get('type')=='assistant':
            m=e['message']; 
            if m.get('id') and m.get('usage'): 
                if m['id'] not in seen: ts[m['id']]=e.get('timestamp')
                seen[m['id']]=m['usage']
    us=list(seen.values()); tl=[ts[k] for k in seen]
    if not us: continue
    k=r['role']+('/'+str(r['model']).split('-')[1] if r['role']=='harness:worker' else '')
    first=us[0]; out[k]['base'].append(first.get('cache_read_input_tokens',0)+first.get('cache_creation_input_tokens',0)+first.get('input_tokens',0))
    out[k]['base_cr'].append(first.get('cache_read_input_tokens',0))
    rebuild=0; rebuild_tok=0; gaps=0
    prev=None
    for i,u in enumerate(us):
        cw=u.get('cache_creation_input_tokens',0); cr=u.get('cache_read_input_tokens',0)
        if i>0 and cw>30000 and cw>cr: rebuild+=1; rebuild_tok+=cw
        t=datetime.datetime.fromisoformat(tl[i].replace('Z','+00:00')) if tl[i] else None
        if prev and t and (t-prev).total_seconds()>300: gaps+=1
        prev=t or prev
    out[k]['rebuild'].append(rebuild); out[k]['rebuild_tok'].append(rebuild_tok); out[k]['cw'].append(sum(u.get('cache_creation_input_tokens',0) for u in us)); out[k]['gaps5m'].append(gaps)
for k,d in out.items():
    print(f"{k:28} n={len(d['base']):4} start-ctx med={st.median(d['base'])/1e3:.0f}k (of which cached-read med {st.median(d['base_cr'])/1e3:.0f}k)  runs-with-cache-rebuild={sum(1 for x in d['rebuild'] if x)}  rebuild-tokens={sum(d['rebuild_tok'])/1e6:.1f}M of cw {sum(d['cw'])/1e6:.1f}M  >5min-gaps total={sum(d['gaps5m'])}")
