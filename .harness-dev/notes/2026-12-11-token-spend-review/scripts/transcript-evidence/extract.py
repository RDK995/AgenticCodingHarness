"""Extract per-API-call records for orchestrator subagents and main sessions
(FootballGame projects, files modified in the last N days). Output: calls.json"""
import json, sys, os, glob, time, re
root = os.path.expanduser('~/.claude/projects')
days = float(sys.argv[1]) if len(sys.argv) > 1 else 14
cut = time.time() - days * 86400
out = []

def blk_len(b):
    t = b.get('type')
    if t == 'thinking': return len(b.get('thinking') or '')
    if t == 'text': return len(b.get('text') or '')
    if t == 'tool_use': return len(json.dumps(b.get('input') or {}))
    return len(json.dumps(b))

def parse(f, role, desc, meta):
    calls = {}; order = []; reqs = {}; between = []; pending_between = []
    last_ts = None
    for line in open(f, errors='ignore'):
        try: e = json.loads(line)
        except: continue
        t = e.get('type')
        if t == 'api-request':
            p = e.get('params') or {}
            reqs[e.get('id')] = dict(ts=e.get('timestamp'), shape=e.get('shapeHash'), thread=(e.get('thread') or {}).get('type'),
                                    model=p.get('model'), keep=e.get('keep'),
                                    cc=[(c.get('value') or {}).get('ttl') for c in (e.get('cacheControl') or [])])
            continue
        if t == 'assistant':
            m = e.get('message') or {}; mid = m.get('id')
            if not mid: continue
            if mid not in calls:
                calls[mid] = dict(id=mid, ts0=e.get('timestamp'), ts1=e.get('timestamp'), req=e.get('requestRef'),
                                  pcr=e.get('promptCacheRequested'), model=m.get('model'), blocks=[], before=pending_between,
                                  diag=None, stop=None, usage={})
                pending_between = []
                order.append(mid)
            c = calls[mid]; c['ts1'] = e.get('timestamp')
            if m.get('usage'): c['usage'] = m['usage']
            if m.get('diagnostics'): c['diag'] = m['diagnostics']
            if m.get('stop_reason'): c['stop'] = m['stop_reason']
            for b in m.get('content') or []:
                bt = b.get('type'); d = dict(t=bt, n=blk_len(b))
                if bt == 'tool_use':
                    inp = b.get('input') or {}
                    d['name'] = b.get('name'); d['id'] = b.get('id')
                    if b.get('name') == 'Bash':
                        d['cmd'] = (inp.get('command') or '')[:160]; d['bg'] = inp.get('run_in_background'); d['to'] = inp.get('timeout')
                    elif b.get('name') == 'Agent':
                        d['bg'] = inp.get('run_in_background'); d['sub'] = inp.get('subagent_type'); d['desc'] = inp.get('description'); d['plen'] = len(inp.get('prompt') or '')
                    elif b.get('name') in ('Write', 'Edit'):
                        d['path'] = inp.get('file_path')
                    elif b.get('name') == 'Skill':
                        d['skill'] = inp.get('skill')
                    else:
                        d['inp'] = json.dumps(inp)[:120]
                elif bt == 'text':
                    d['txt'] = (b.get('text') or '')[:300]
                c['blocks'].append(d)
            continue
        if t in ('user', 'attachment', 'system', 'summary', 'queue-operation'):
            ts = e.get('timestamp')
            rec = dict(t=t, ts=ts)
            if t == 'user':
                m = e.get('message') or {}; cc = m.get('content')
                if isinstance(cc, str):
                    rec['txt'] = cc[:200]
                elif isinstance(cc, list):
                    parts = []
                    for b in cc:
                        if b.get('type') == 'tool_result':
                            parts.append(('tr', b.get('tool_use_id'), len(json.dumps(b.get('content'))) if b.get('content') else 0,
                                          (json.dumps(b.get('content'))[:150] if b.get('content') else '')))
                        elif b.get('type') == 'text':
                            parts.append(('text', b.get('text', '')[:200]))
                        else:
                            parts.append((b.get('type'),))
                    rec['parts'] = parts
                if e.get('isCompactSummary'): rec['compact'] = True
            elif t == 'attachment':
                a = e.get('attachment') or {}
                rec['atype'] = a.get('type')
                if a.get('type') in ('queued_command', 'task_notification', 'async_hook_response'):
                    rec['txt'] = json.dumps(a)[:200]
            elif t == 'system':
                rec['sub'] = e.get('subtype'); rec['txt'] = str(e.get('content'))[:200]
            else:
                rec['txt'] = json.dumps(e)[:200]
            pending_between.append(rec)
    res = []
    for mid in order:
        c = calls[mid]; r = reqs.get(c['req']) or {}
        u = c['usage']; cc = u.get('cache_creation') or {}
        c.update(rts=r.get('ts'), shape=r.get('shape'), thread=r.get('thread'), rmodel=r.get('model'), cc=r.get('cc'),
                 inp=u.get('input_tokens', 0), cw=u.get('cache_creation_input_tokens', 0), cr=u.get('cache_read_input_tokens', 0),
                 out=u.get('output_tokens', 0), w5=cc.get('ephemeral_5m_input_tokens'), w1h=cc.get('ephemeral_1h_input_tokens'),
                 think=(u.get('output_tokens_details') or {}).get('thinking_tokens'))
        del c['usage']
        res.append(c)
    return dict(f=f, role=role, desc=desc, meta=meta, calls=res, tail=pending_between)

for proj in glob.glob(root + '/-Users-ryankenny-Projects-FootballGame*'):
    for f in glob.glob(proj + '/*.jsonl') + glob.glob(proj + '/*/subagents/*.jsonl'):
        if os.path.getmtime(f) < cut: continue
        sub = '/subagents/' in f
        role = 'main'; desc = ''; meta = {}
        if sub:
            try:
                meta = json.load(open(f[:-6] + '.meta.json')); role = meta.get('agentType', '?'); desc = meta.get('description', '')
            except: role = 'sub?'
        if role not in ('main', 'harness:orchestrator'): continue
        try:
            out.append(parse(f, role, desc, meta))
        except Exception as ex:
            print('ERR', f, ex, file=sys.stderr)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'calls.json'), 'w'))
print(len(out), sum(len(x['calls']) for x in out))
