import json, collections, statistics as st
rows=json.load(open('rows.json'))
def w(r): # cost-weighted "input-equivalent": cache read 0.1, cache write 1.25, output 5
    return r['in']+1.25*r['cw']+0.1*r['cr']+5*r['out']
def raw(r): return r['in']+r['cw']+r['cr']+r['out']
T=sum(w(r) for r in rows); R=sum(raw(r) for r in rows)
print(f"files {len(rows)}  raw tokens {R/1e6:.0f}M  weighted {T/1e6:.0f}M")
g=collections.defaultdict(list)
for r in rows: g[(r['role'], r['model'])].append(r)
print(f"{'role':32}{'model':22}{'n':>5}{'w%':>6}{'raw%':>6}{'medT':>6}{'p90T':>6}{'medPk':>8}{'out M':>7}{'cr M':>8}{'cw M':>7}")
for k,v in sorted(g.items(), key=lambda kv:-sum(w(r) for r in kv[1])):
    ts=sorted(r['turns'] for r in v); pk=sorted(r['peak'] for r in v)
    print(f"{k[0][:32]:32}{str(k[1])[:22]:22}{len(v):5}{100*sum(w(r) for r in v)/T:6.1f}{100*sum(raw(r) for r in v)/R:6.1f}{st.median(ts):6.0f}{ts[int(.9*(len(ts)-1))]:6}{st.median(pk)/1e3:7.0f}k{sum(r['out'] for r in v)/1e6:7.1f}{sum(r['cr'] for r in v)/1e6:8.0f}{sum(r['cw'] for r in v)/1e6:7.1f}")
