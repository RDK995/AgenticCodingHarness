import json,collections,re
D=json.load(open('calls.json'))
for role in ('harness:orchestrator','main'):
    rs=[r for r in D if r['role']==role]
    tot=th=0; have=0; ncalls=0
    cat=collections.Counter(); catn=collections.Counter(); big=[]
    for r in rs:
        for i,c in enumerate(r['calls']):
            ncalls+=1; tot+=c['out']
            t=c['think']
            if t is None: continue
            have+=1; th+=t
            vis=c['out']-t
            parts=[]
            for b in c['blocks']:
                if b['t']=='text': parts.append(('visible text',b['n']))
                elif b['t']=='tool_use':
                    nm=b['name']
                    if nm=='Bash':
                        cmd=b.get('cmd','')
                        k='Bash: heredoc/file write' if re.search(r"<<\s*'?\"?EOF|cat\s*>|tee ",cmd) else 'Bash: other'
                    elif nm=='Agent': k='Agent prompt (task packet)'
                    elif nm in('Write','Edit'): k=nm+' payload'
                    else: k='other tool input ('+nm+')' if nm in ('Read','Grep','Glob','SubagentHandback','Skill','Monitor','SendMessage') else 'other tool input'
                    parts.append((k,b['n']))
            s=sum(n for _,n in parts)
            for k,n in parts:
                share=vis*n/s if s else 0
                cat[k]+=share; catn[k]+=n
            if not parts: cat['(unattributed)']+=vis
            if role=='harness:orchestrator': big.append((c['out'],t,r['f'],i,[(k,n) for k,n in parts]))
    print('==',role,'calls',ncalls,'with thinking_tokens field',have,'output %.2fM'%(tot/1e6),'thinking %.2fM (%.0f%%)'%(th/1e6,100*th/tot))
    for k,v in cat.most_common(): print('   %-34s ~%.2fM tok (%.0f%% of all output)  chars %.1fM'%(k,v/1e6,100*v/tot,catn[k]/1e6))
    if role=='harness:orchestrator':
        print('  chars per non-thinking token: %.2f'%(sum(catn.values())/(tot-th)))
        big.sort(reverse=True)
        for b in big[:5]: print('   out',b[0],'think',b[1],b[2].replace('/Users/ryankenny/.claude/projects/','~/'),'call',b[3],sorted(b[4],key=lambda x:-x[1])[:3])
        runs=sorted(sum(c['out'] for c in r['calls']) for r in rs); print('  per-run output median',runs[len(runs)//2])
