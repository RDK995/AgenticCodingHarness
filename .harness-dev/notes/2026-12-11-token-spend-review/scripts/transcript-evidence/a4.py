import json,collections,re,statistics as st,random
R=json.load(open('orch.json'))
ids=set(); inlen=collections.Counter(); n=collections.Counter(); samples=collections.defaultdict(list); thinking=0; text=0
for r in R:
    for line in open(r['f'],errors='ignore'):
        try:e=json.loads(line)
        except: continue
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        c=m.get('content')
        if e.get('type')!='assistant' or not isinstance(c,list): continue
        for b in c:
            if b.get('type')=='thinking': thinking+=len(b.get('thinking',''))
            if b.get('type')=='text': text+=len(b.get('text',''))
            if b.get('type')=='tool_use' and b['id'] not in ids:
                ids.add(b['id']); nm=b['name']; inp=b.get('input',{})
                if nm=='Bash':
                    cmd=inp.get('command','')
                    k='bash:python3-state' if ('python3' in cmd and '.harness/' in cmd and 'check-state' not in cmd) else ('bash:git commit' if 'git commit' in cmd else ('bash:state read' if re.search(r'\.harness/',cmd) else 'bash:other'))
                    if len(samples[k])<200: samples[k].append(cmd)
                elif nm=='Agent': k='Agent:'+str(inp.get('subagent_type'))
                else: k=nm
                inlen[k]+=len(json.dumps(inp)); n[k]+=1
tot=sum(inlen.values())
print('thinking chars',thinking/1e6,'M  text chars',text/1e6,'M  tool input chars',tot/1e6,'M')
for k,v in inlen.most_common(12): print(f'{k:28}{n[k]:6}{v/1e6:7.2f}M  mean {v/n[k]:.0f}')
random.seed(1)
for k in ('bash:python3-state','bash:state read'):
    print('==',k)
    for s in random.sample(samples[k],5): print('   ',s[:300].replace('\n','\\n'))
