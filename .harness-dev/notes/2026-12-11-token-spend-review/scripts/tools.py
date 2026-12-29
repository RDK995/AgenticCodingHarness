import json, collections
rows=json.load(open('rows.json'))
for role in ('harness:orchestrator','main','harness:reviewer'):
    tb=collections.Counter(); tc=collections.Counter()
    rs=[r for r in rows if r['role']==role]
    for r in rs:
        for k,v in r['toolbytes'].items(): tb[k]+=v
        for k,v in r['toolcount'].items(): tc[k]+=v
    T=sum(tb.values())
    print(role, f"tool-result chars total {T/1e6:.1f}M over {len(rs)} runs")
    for k,v in tb.most_common(10): print(f"   {k:20} {100*v/T:5.1f}%  calls={tc[k]}  avg={v/max(tc[k],1)/1e3:.1f}k chars")
