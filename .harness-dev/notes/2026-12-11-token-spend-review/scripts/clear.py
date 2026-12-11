import json, collections, re
rows=json.load(open('rows.json'))
def cost(r): return (r['in']*5+r['cw']*6.25+r['cr']*.5+r['out']*25)/1e6
ms=[r for r in rows if r['role']=='main' and r['skill']=='clear' and 'opus' in str(r['model'])]
out=[]
for r in sorted(ms,key=cost,reverse=True):
    msgs=[]; skills=[]; tools=collections.Counter(); bashc=collections.Counter()
    for line in open(r['f'],errors='ignore'):
        try: e=json.loads(line)
        except: continue
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        c=m.get('content')
        if e.get('type')=='user' and isinstance(c,str) and 'local-command' not in c and '<command-name>/clear' not in c:
            msgs.append(c[:160].replace('\n',' '))
        if e.get('type')=='user' and isinstance(c,list):
            for b in c:
                if b.get('type')=='text' and 'local-command' not in b['text']: msgs.append(b['text'][:160].replace('\n',' '))
        if e.get('type')=='assistant' and isinstance(c,list):
            for b in c:
                if b.get('type')=='tool_use':
                    tools[b['name']]+=1
                    if b['name']=='Skill': skills.append(b['input'].get('skill'))
                    if b['name']=='Bash': bashc[b['input'].get('command','').split()[0] if b['input'].get('command') else '']+=1
        if e.get('type')=='user' and isinstance(c,str):
            mm=re.findall(r'<command-name>/?([^<]+)<',c); skills+= [x for x in mm if x!='clear']
    out.append((cost(r),r['turns'],r['peak'],skills,len(msgs),msgs[:3],dict(tools.most_common(5))))
tot=sum(x[0] for x in out)
ks=collections.Counter()
for x in out: ks[(x[3][0] if x[3] else 'none')]+=x[0]
print('by first skill', {k:f"{100*v/tot:.0f}%" for k,v in ks.most_common()})
for x in out[:20]: print(f"${x[0]:5.1f} t={x[1]} pk={x[2]//1000}k skills={x[3][:4]} usermsgs={x[4]} tools={x[6]}\n     {x[5][:2]}")
