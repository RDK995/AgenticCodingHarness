import json,collections,re,statistics as st
from datetime import datetime
R=json.load(open('orch.json'))
def ts(e):
    try: return datetime.fromisoformat(e['timestamp'].replace('Z','+00:00')).timestamp()
    except: return None
ids=set(); tc=collections.Counter(); agent_dur=[]; ag_type=collections.Counter(); worker_models=collections.Counter(); wdesc=[]
bcat=collections.Counter(); bsize=collections.Counter(); packets=[]; mil_edits=[]; ts_fail=0
kinds=collections.Counter(); handback_len=[]
for r in R:
    calls={}; 
    d=(r['desc']).lower(); kinds['cont' if 'contin' in d else ('fix' if 'fix' in d else 'other')]+=1
    for line in open(r['f'],errors='ignore'):
        try:e=json.loads(line)
        except: continue
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        c=m.get('content')
        if not isinstance(c,list): continue
        for b in c:
            if b.get('type')=='tool_use' and b['id'] not in ids:
                ids.add(b['id']); nm=b['name']; inp=b.get('input',{}); tc[nm]+=1; calls[b['id']]=(nm,inp,ts(e))
                if nm=='Agent':
                    st_=inp.get('subagent_type'); ag_type[st_]+=1
                    if st_ and 'worker' in st_:
                        worker_models[inp.get('model') or 'default(haiku)']+=1; wdesc.append((inp.get('model'),inp.get('description','')))
                if nm=='Write' and '/.harness/tasks/' in inp.get('file_path','') or (nm=='Write' and inp.get('file_path','').startswith('.harness/tasks')): packets.append(len(inp.get('content','')))
                if nm=='SubagentHandback': handback_len.append(len(inp.get('message','')))
            if b.get('type')=='tool_result' and b.get('tool_use_id') in calls:
                nm,inp,t0=calls.pop(b['tool_use_id']); s=len(json.dumps(b.get('content'))); t1=ts(e)
                if nm=='Agent' and t0 and t1: agent_dur.append((t1-t0,inp.get('subagent_type'),inp.get('run_in_background')))
                if nm=='Bash':
                    cmd=inp.get('command','')
                    if 'check-state.py' in cmd: k='check-state.py'
                    elif re.search(r'\.harness/(milestones|state)',cmd) and re.search(r'python3',cmd): k='python3 on state/milestones'
                    elif re.search(r'\.harness/(milestones|state)',cmd): k='sed/grep/cat on state/milestones'
                    elif '.harness/' in cmd: k='other .harness read'
                    elif re.match(r'(cd [^&;]+(&&|;)\s*)?git ',cmd): k='git'
                    elif 'ps ' in cmd: k='ps'
                    else: k='other'
                    bcat[k]+=1; bsize[k]+=s
print('kinds by desc',kinds)
print('tools dedup',tc.most_common(12))
print('agent types',ag_type.most_common(8))
fg=[x for x in agent_dur]; print('agent calls with dur',len(fg),'>300s',sum(1 for x in fg if x[0]>300),'bg flag',collections.Counter(x[2] for x in fg))
for t in ('harness:worker','harness:verifier','harness:navigator','harness:as-built'):
    d=[x[0] for x in fg if x[1]==t]
    if d: print(t,len(d),'median s',round(st.median(d)),'p90',round(sorted(d)[int(.9*len(d))]),'>300',sum(1 for x in d if x>300))
print('worker model',worker_models)
att=collections.Counter()
for mo,ds in wdesc:
    a=re.search(r'attempt\s*(\d)',ds,re.I); att[(mo,a.group(1) if a else '-')]+=1
print('worker model x attempt',att.most_common(12))
for k,v in bcat.most_common(): print(f'{k:36}{v:6}{bsize[k]/1e6:7.2f}M')
print('packets',len(packets),'median chars',st.median(packets) if packets else 0,'p90',sorted(packets)[int(.9*len(packets))] if packets else 0)
print('handback n',len(handback_len),'median',st.median(handback_len) if handback_len else 0,'p90',sorted(handback_len)[int(.9*len(handback_len))] if handback_len else 0)
print('out tokens median',st.median([r['out'] for r in R]))
