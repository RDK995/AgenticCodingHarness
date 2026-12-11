import json, collections, datetime, statistics as st
D = json.load(open('calls.json'))
def T(s): return datetime.datetime.fromisoformat(s.replace('Z', '+00:00')) if s else None
orch = [r for r in D if r['role'] == 'harness:orchestrator']
reb = json.load(open('reb_orchestrator.json'))
# (a) the "(no tool)" rebuild cases
print('== orchestrator rebuilds where previous call had no tool_use')
for x in [x for x in reb if x['prevtool'].startswith('(no')][:6]:
    r = next(r for r in orch if r['f'] == x['f']); c = r['calls'][x['i']]; p = r['calls'][x['i'] - 1]
    print(x['f'][-70:], 'turn', x['i'], 'gap', round(x['gap']), x['prevtool'], '| prev text:', [b.get('txt', '')[:120] for b in p['blocks'] if b['t'] == 'text'][:1])
    print('    before:', [(b['t'], b.get('atype'), (b.get('txt') or str(b.get('parts')))[:160]) for b in c['before']][:4])
print('stop reasons of prev for no-tool cases', collections.Counter(x['prevtool'] for x in reb if x['prevtool'].startswith('(no')))
# (b) foreground Agent calls: duration until next call, by subagent type
dur = collections.defaultdict(list); bgc = collections.Counter()
for r in orch:
    cs = r['calls']
    for i in range(len(cs) - 1):
        ag = [b for b in cs[i]['blocks'] if b['t'] == 'tool_use' and b['name'] == 'Agent']
        if not ag: continue
        bgc[bool(ag[-1].get('bg'))] += 1
        g = (T(cs[i + 1]['rts'] or cs[i + 1]['ts0']) - T(cs[i]['ts1'])).total_seconds()
        dur[(ag[-1].get('sub') or '?') + ('' if len(ag) == 1 else ' (x%d parallel)' % len(ag))].append(g)
print('\n== orchestrator Agent calls: background flag counts', dict(bgc))
for k, v in sorted(dur.items(), key=lambda kv: -len(kv[1])):
    v.sort(); print('%-40s n=%4d med=%5.0fs p75=%5.0fs p90=%5.0fs  >5m=%d (%.0f%%)' % (k, len(v), st.median(v), v[3 * len(v) // 4], v[9 * len(v) // 10], sum(1 for g in v if g >= 300), 100 * sum(1 for g in v if g >= 300) / len(v)))
# rebuild events by subagent type waited on
wt = collections.Counter(); wcw = collections.Counter()
for x in reb:
    r = next(r for r in orch if r['f'] == x['f']); p = r['calls'][x['i'] - 1]
    ag = [b for b in p['blocks'] if b['t'] == 'tool_use' and b['name'] == 'Agent']
    k = (ag[-1].get('sub') if ag else x['prevtool'].split(' ')[0])
    wt[k] += 1; wcw[k] += x['cw']
print('\nrebuilds by what was waited on:', {k: (v, '%.1fM' % (wcw[k] / 1e6)) for k, v in wt.most_common()})
# other long gaps in orchestrator after Bash
bl = []
for r in orch:
    cs = r['calls']
    for i in range(len(cs) - 1):
        bs = [b for b in cs[i]['blocks'] if b['t'] == 'tool_use' and b['name'] == 'Bash']
        if not bs: continue
        g = (T(cs[i + 1]['rts'] or cs[i + 1]['ts0']) - T(cs[i]['ts1'])).total_seconds()
        bl.append((g, bs[-1]['cmd'][:70]))
bl.sort(reverse=True)
print('\nBash waits: n=%d, >=2m %d, >=4m %d, >=5m %d; longest:' % (len(bl), sum(1 for g in bl if g[0] >= 120), sum(1 for g in bl if g[0] >= 240), sum(1 for g in bl if g[0] >= 300)))
for g in bl[:8]: print('   %5.0fs %s' % g)
# example rebuilds for notes
print('\n== examples')
for x in sorted(reb, key=lambda x: -x['cw'])[:5]:
    print(x['f'].replace('/Users/ryankenny/.claude/projects/', '~/.claude/projects/'), 'call', x['i'], 'of', x['n'], 'gap %.0fs' % x['gap'], 'cw', x['cw'], 'cr', x['cr'], 'w5', x['w5'], '|', x['prevtool'][:70], '|', x['desc'])
