import json,collections,re,statistics as st
D=json.load(open('calls.json'))
orch=[r for r in D if r['role']=='harness:orchestrator']
def isc(d): return bool(re.search(r'contin|resume|remaining task',d.lower()))
def endcls(r):
    cs=r['calls']; last=cs[-1]
    txt=' '.join(b.get('txt','') for b in last['blocks'] if b['t']=='text')
    tools=[b for b in last['blocks'] if b['t']=='tool_use']
    hb=[b for c in cs[-2:] for b in c['blocks'] if b['t']=='tool_use' and b['name']=='SubagentHandback']
    allt=(txt+' '+' '.join(b.get('inp','') for b in hb)).upper()
    tailerr=[x for x in r['tail'] if x['t']=='system' and ('error' in str(x.get('sub')).lower() or 'error' in (x.get('txt') or '').lower())]
    if tools and not hb: return 'cut off mid-tool (last call stop=%s)'%last['stop']
    for k in ('CONTINUE','REVIEW','BLOCKED','SPLIT','STOPPED','DONE'):
        if k in allt: return k
    return 'other: stop=%s'%last['stop']
# find next run in same parent session
bysess=collections.defaultdict(list)
for r in orch: bysess[r['f'].split('/subagents/')[0]].append(r)
for s in bysess.values(): s.sort(key=lambda r:r['calls'][0]['ts0'] if r['calls'] else '')
cls_all=collections.Counter(); pre=collections.Counter(); prelen=[]; ex=[]
for s,rs in bysess.items():
    for i,r in enumerate(rs):
        if not r['calls']: continue
        e=endcls(r); cls_all[e]+=1
        nxt=rs[i+1] if i+1<len(rs) else None
        if nxt and isc(nxt['desc']):
            pre[e]+=1; prelen.append(len(r['calls']))
            if len(ex)<40: ex.append((r['f'],len(r['calls']),e,r['desc'],'->',nxt['desc'],max(c['cw']+c['cr']+c['inp'] for c in r['calls'])))
print('end class, all orch runs:',cls_all.most_common())
print('end class of runs FOLLOWED by a continuation run:',pre.most_common(), 'n=',sum(pre.values()))
print('their API calls: med',st.median(prelen),'min',min(prelen),'max',max(prelen), 'dist',sorted(collections.Counter(prelen).items()))
cont=[r for r in orch if isc(r['desc'])]
print('continuation-labelled runs',len(cont))
for x in ex[:12]: print(x[0].replace('/Users/ryankenny/.claude/projects/','~/'),x[1:])
json.dump(ex,open('ends_ex.json','w'))
