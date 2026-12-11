import json, collections, datetime, statistics as st, sys
D = json.load(open('calls.json'))
role = sys.argv[1] if len(sys.argv) > 1 else 'harness:orchestrator'
def T(s): return datetime.datetime.fromisoformat(s.replace('Z', '+00:00')) if s else None
def fam(m): m = str(m); return 'opus' if 'opus' in m else 'sonnet' if 'sonnet' in m else 'haiku' if 'haiku' in m else m
P = {'haiku': 1, 'sonnet': 3, 'opus': 5}
runs = [r for r in D if r['role'] == role]
print(role, 'runs', len(runs), 'calls', sum(len(r['calls']) for r in runs))
# TTL split
w5 = sum(c['w5'] or 0 for r in runs for c in r['calls']); w1 = sum(c['w1h'] or 0 for r in runs for c in r['calls'])
pcr = collections.Counter(c['pcr'] for r in runs for c in r['calls'])
cc = collections.Counter(str(c['cc']) for r in runs for c in r['calls'])
print('cache writes 5m=%.1fM 1h=%.1fM  promptCacheRequested=%s cacheControl ttl=%s' % (w5 / 1e6, w1 / 1e6, dict(pcr), dict(cc.most_common(4))))
reb = []; runs_with = set()
allcw = 0
for r in runs:
    cs = r['calls']
    for i, c in enumerate(cs):
        allcw += c['cw']
        if i == 0 or not (c['cw'] > 30000 and c['cw'] > c['cr']): continue
        p = cs[i - 1]
        t0 = T(c['rts'] or c['ts0']); tp = T(p['ts1'])
        gap = (t0 - tp).total_seconds() if t0 and tp else None
        last_tools = [b for b in p['blocks'] if b['t'] == 'tool_use']
        lt = last_tools[-1] if last_tools else None
        btypes = collections.Counter(x['t'] + ('/' + x.get('atype', '') if x['t'] == 'attachment' else '') + ('/' + str(x.get('sub')) if x['t'] == 'system' else '') for x in c['before'])
        compact = any(x.get('compact') or (x['t'] == 'system' and 'compact' in str(x.get('sub'))) for x in c['before'])
        reb.append(dict(f=r['f'], desc=r['desc'], i=i, n=len(cs), gap=gap, cw=c['cw'], cr=c['cr'], w5=c['w5'], w1h=c['w1h'],
                        shape_chg=(c['shape'] != p['shape']), model_chg=(fam(c['model']) != fam(p['model'])), m=fam(c['model']), pm=fam(p['model']),
                        thread=c['thread'], compact=compact, prevtool=(lt['name'] + (' bg' if lt.get('bg') else '') + ' ' + (lt.get('cmd') or lt.get('desc') or lt.get('inp') or '')[:90]) if lt else ('(no tool) stop=' + str(p['stop'])),
                        btypes=dict(btypes), diag=c['diag'], ctx_prev=p['cw'] + p['cr'] + p['inp']))
        runs_with.add(r['f'])
print('rebuild events', len(reb), 'runs', len(runs_with), 'rebuild cw %.1fM of all cw %.1fM' % (sum(x['cw'] for x in reb) / 1e6, allcw / 1e6))
def bucket(g):
    if g is None: return 'unknown'
    if g < 60: return '<1m'
    if g < 300: return '1-5m'
    if g < 3600: return '5-60m'
    return '>60m'
bk = collections.Counter(); bkt = collections.Counter()
for x in reb: bk[bucket(x['gap'])] += 1; bkt[bucket(x['gap'])] += x['cw']
print('gap before rebuild:', {k: (bk[k], '%.1fM' % (bkt[k] / 1e6)) for k in ['<1m', '1-5m', '5-60m', '>60m', 'unknown']})
gaps = sorted(x['gap'] for x in reb if x['gap'] is not None)
if gaps: print('gap quantiles (s): min %.0f p10 %.0f p25 %.0f med %.0f p75 %.0f p90 %.0f max %.0f' % (gaps[0], gaps[len(gaps) // 10], gaps[len(gaps) // 4], st.median(gaps), gaps[3 * len(gaps) // 4], gaps[9 * len(gaps) // 10], gaps[-1]))
print('shape changed:', sum(x['shape_chg'] for x in reb), 'model changed:', sum(x['model_chg'] for x in reb), 'compaction:', sum(x['compact'] for x in reb))
print('model transitions on rebuild', collections.Counter((x['pm'], x['m']) for x in reb))
print('diag non-null:', sum(1 for x in reb if x['diag']))
short = [x for x in reb if x['gap'] is not None and x['gap'] < 300]
print('rebuilds with gap<5m:', len(short))
for x in short[:15]: print('   ', x['f'][-60:], x['i'], '/', x['n'], 'gap', round(x['gap']), 'cw', x['cw'], 'cr', x['cr'], 'shape', x['shape_chg'], 'model', x['pm'], '->', x['m'], 'thread', x['thread'], x['prevtool'][:80], x['btypes'], x['diag'])
print('prev tool before >5m rebuilds:')
pt = collections.Counter()
for x in reb:
    if x['gap'] and x['gap'] >= 300:
        k = x['prevtool'].split(' ')[0] + (' bg' if ' bg ' in x['prevtool'] else '')
        if k.startswith('Bash'): k += ' :' + x['prevtool'][5:40]
        pt[k] += 1
for k, v in pt.most_common(25): print('   ', v, k)
print('between-record types before >5m rebuilds:', collections.Counter(k for x in reb if x['gap'] and x['gap'] >= 300 for k in x['btypes']).most_common(15))
json.dump(reb, open('reb_%s.json' % role.split(':')[-1], 'w'))
# all >5m gaps (not just rebuild ones) and what cw followed
g5 = [];
for r in runs:
    cs = r['calls']
    for i in range(1, len(cs)):
        t0 = T(cs[i]['rts'] or cs[i]['ts0']); tp = T(cs[i - 1]['ts1'])
        if t0 and tp:
            g = (t0 - tp).total_seconds()
            if g >= 300: g5.append((g, cs[i]['cw'], cs[i]['cr'], cs[i - 1]['cw'] + cs[i - 1]['cr'] + cs[i - 1]['inp']))
print('all gaps >=5m:', len(g5), 'of which followed by cw>cr:', sum(1 for g in g5 if g[1] > g[2]), 'cw after them %.1fM' % (sum(g[1] for g in g5) / 1e6),
      '  >=60m:', sum(1 for g in g5 if g[0] >= 3600))
print('gaps >=5m followed by cache READ > write (cache survived):', [(round(g[0]), g[1], g[2]) for g in g5 if g[2] > g[1]][:10])
