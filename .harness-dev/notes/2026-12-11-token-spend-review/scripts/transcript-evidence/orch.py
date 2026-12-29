import json, glob, os, time, collections, re, statistics as st
from datetime import datetime
root=os.path.expanduser('~/.claude/projects'); cut=time.time()-14*86400
def ts(e):
    t=e.get('timestamp'); 
    try: return datetime.fromisoformat(t.replace('Z','+00:00')).timestamp()
    except: return None
runs=[]
for proj in glob.glob(root+'/-Users-ryankenny-Projects-FootballGame*'):
  for f in glob.glob(proj+'/*/subagents/*.jsonl'):
    if os.path.getmtime(f)<cut: continue
    try: mj=json.load(open(f[:-6]+'.meta.json'))
    except: continue
    if mj.get('agentType')!='harness:orchestrator': continue
    ev=[]
    for line in open(f,errors='ignore'):
        try: ev.append(json.loads(line))
        except: pass
    first=None; seen={}; order=[]; tools=collections.Counter(); calls={}
    plan_reads=[]; fix_reads=[]; tool_seq=[]; bash=[]; writes=[]; edits=[]; agents=[]; waits=[]
    last_t=None; last_tool=None; gaps=[]; rebuild=[]
    turn=0
    for e in ev:
        m=e.get('message') if isinstance(e.get('message'),dict) else {}
        if e.get('type')=='user' and first is None:
            c=m.get('content'); first=c if isinstance(c,str) else json.dumps(c)
        if e.get('type')=='assistant':
            mid=m.get('id'); t=ts(e)
            if mid and mid in seen and m.get('usage'):
                seen[mid]=m['usage']  # later entries for the same message carry the final usage totals
            if mid and mid not in seen:
                turn+=1; u=m.get('usage') or {}; seen[mid]=u
                if last_t and t and t-last_t>300: gaps.append((turn,t-last_t,last_tool))
                cw=u.get('cache_creation_input_tokens',0); cr=u.get('cache_read_input_tokens',0)
                if turn>1 and cw>30000 and cw>cr: rebuild.append((turn,cw,last_tool,(t-last_t) if (t and last_t) else None))
            for b in m.get('content') or []:
                if b.get('type')=='tool_use':
                    nm=b['name']; inp=b.get('input',{}); tools[nm]+=1; calls[b['id']]=(nm,inp); last_tool=nm
                    s=json.dumps(inp)
                    if 'references/planning.md' in s: plan_reads.append(turn)
                    if 'references/fix-cycle.md' in s: fix_reads.append(turn)
                    if nm=='Bash': bash.append(inp.get('command',''))
                    if nm=='Write': writes.append((inp.get('file_path',''),len(inp.get('content',''))))
                    if nm=='Edit': edits.append((inp.get('file_path',''),len(inp.get('new_string',''))))
                    if nm=='Agent': agents.append((inp.get('subagent_type'),inp.get('model'),inp.get('description',''),len(inp.get('prompt',''))))
            if t: last_t=t
        if e.get('type')=='user':
            t=ts(e)
            # tool result time: keep last_t as assistant time, gap measured assistant->assistant
    outs=sum(u.get('output_tokens',0) for u in seen.values())
    cws=sum(u.get('cache_creation_input_tokens',0) for u in seen.values())
    crs=sum(u.get('cache_read_input_tokens',0) for u in seen.values())
    runs.append(dict(f=f,first=first or '',turns=turn,tools=tools,plan=plan_reads,fix=fix_reads,bash=bash,writes=writes,edits=edits,agents=agents,gaps=gaps,rebuild=rebuild,out=outs,cw=cws,cr=crs,desc=mj.get('description','')))
json.dump(runs,open(os.path.dirname(__file__)+'/orch.json','w'),default=str)
print(len(runs))
