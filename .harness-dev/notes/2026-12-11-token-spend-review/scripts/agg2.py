import json, collections
rows=json.load(open('rows.json'))
P={'old':{'haiku':(0.8,1,0.08,4),'sonnet':(3,3.75,.3,15),'opus':(15,18.75,1.5,75)},
   'new':{'haiku':(1,1.25,0.1,5),'sonnet':(3,3.75,.3,15),'opus':(5,6.25,.5,25)}}
def fam(m): 
    m=str(m)
    return 'opus' if 'opus' in m else 'sonnet' if 'sonnet' in m else 'haiku' if 'haiku' in m else None
for name,p in P.items():
    g=collections.Counter(); tot=0
    parts=collections.Counter()
    for r in rows:
        f=fam(r['model']); 
        if not f: continue
        a,b,c,d=p[f]; cost=(r['in']*a+r['cw']*b+r['cr']*c+r['out']*d)/1e6
        g[(r['role'],f)]+=cost; tot+=cost
        parts['input']+=r['in']*a/1e6; parts['cache_write']+=r['cw']*b/1e6; parts['cache_read']+=r['cr']*c/1e6; parts['output']+=r['out']*d/1e6
    print(name, f"total ${tot:,.0f} over 14d")
    for k,v in g.most_common(12): print(f"  {k[0]:24}{k[1]:8}{100*v/tot:5.1f}%  ${v:,.0f}")
    print('  by token kind:', {k:f"{100*v/tot:.0f}%" for k,v in parts.items()})
