import json, collections, datetime, re
D = json.load(open('calls.json'))
def T(s): return datetime.datetime.fromisoformat(s.replace('Z', '+00:00')) if s else None
def fam(m): m = str(m); return 'opus' if 'opus' in m else 'sonnet' if 'sonnet' in m else 'haiku' if 'haiku' in m else 'other'
PIN = {'opus': 5, 'sonnet': 3, 'haiku': 1, 'other': 5}
def bucket(g):
    if g is None: return 'first'
    if g < 300: return '<5m'
    if g < 3600: return '5-60m'
    return '>=60m'

# ---------- main sessions
mains = [r for r in D if r['role'] == 'main']
def kind(r):
    for c in r['calls'][:1]:
        pass
    txt = ' '.join((b.get('txt') or '') for b in (r['calls'][0]['before'] if r['calls'] else []) if b.get('txt'))
    m = re.search(r'<command-name>/?([^<]+)<', txt)
    s = m.group(1) if m else ''
    if s and s != 'clear': return s
    if 'harness:implement' in txt and 'loop' not in txt: return 'harness:implement (loop-driven?)'
    return 'interactive/other' if not s else 'clear->interactive'
bk = collections.Counter(); bkc = collections.Counter(); diag = collections.Counter(); nb = collections.Counter()
per_kind = collections.defaultdict(collections.Counter)
cw_total = 0; cost_cw = 0
for r in mains:
    cs = r['calls']
    k = kind(r)
    for i, c in enumerate(cs):
        f = fam(c['model'])
        g = None if i == 0 else (T(c['rts'] or c['ts0']) - T(cs[i - 1]['ts1'])).total_seconds()
        b = bucket(g)
        rate = PIN[f] * (2.0 if (c['w1h'] or 0) > 0 else 1.25)
        bk[b] += c['cw']; bkc[b] += c['cw'] * rate / 1e6; nb[b] += 1
        per_kind[k][b] += c['cw'] * rate / 1e6
        cw_total += c['cw']; cost_cw += c['cw'] * rate / 1e6
        if c['diag']:
            d = c['diag'].get('cache_miss_reason') or {}
            diag[(d.get('type'), b)] += 1
print('MAIN sessions', len(mains), 'calls', sum(nb.values()), 'cache write %.1fM  cost $%.0f (at 2x input for 1h writes)' % (cw_total / 1e6, cost_cw))
for b in ['first', '<5m', '5-60m', '>=60m']:
    print('  calls after gap %-6s n=%5d  cw=%6.1fM  $%6.0f (%.0f%%)' % (b, nb[b], bk[b] / 1e6, bkc[b], 100 * bkc[b] / cost_cw))
print('  diagnostics.cache_miss_reason by gap bucket:', dict(diag))
# survived 5-60m gaps: tokens read that would have been re-written at 5m TTL
surv = 0; nsurv = 0; big60 = []
for r in mains:
    cs = r['calls']
    for i in range(1, len(cs)):
        g = (T(cs[i]['rts'] or cs[i]['ts0']) - T(cs[i - 1]['ts1'])).total_seconds()
        if 300 <= g < 3600 and cs[i]['cr'] > cs[i]['cw']: surv += cs[i]['cr']; nsurv += 1
        if g >= 3600: big60.append((g, cs[i]['cw'], cs[i]['cr'], r['f'], i))
print('  5-60m gaps where 1h cache survived: %d gaps, %.1fM tokens read; at 5m TTL these would be re-written: +$%.0f write vs $%.0f read' % (nsurv, surv / 1e6, surv * 6.25 / 1e6, surv * .5 / 1e6))
print('  1h premium paid on all main writes: %.1fM x (2-1.25) x $5 = $%.0f' % (cw_total / 1e6, cw_total * 0.75 * 5 / 1e6))
print('  >=60m gaps: n=%d cw after=%.1fM' % (len(big60), sum(x[1] for x in big60) / 1e6))
for x in sorted(big60, key=lambda x: -x[1])[:4]: print('    gap %.1fh cw %d cr %d %s call %d' % (x[0] / 3600, x[1], x[2], x[3].replace('/Users/ryankenny/.claude/projects/', '~/.claude/projects/'), x[4]))
print('  by first command:')
for k, v in sorted(per_kind.items(), key=lambda kv: -sum(kv[1].values()))[:8]:
    tot = sum(v.values()); print('    %-34s cw$ %5.0f  after>=60m $%4.0f  5-60m $%4.0f' % (k, tot, v['>=60m'], v['5-60m']))

# ---------- orchestrator: 1h TTL counterfactuals
orch = [r for r in D if r['role'] == 'harness:orchestrator']
cur = alt = 0; reb_cur = 0; reb_read = 0; allcw = 0; delta = 0
for r in orch:
    cs = r['calls']
    for i, c in enumerate(cs):
        P = PIN[fam(c['model'])]
        cur += (c['cw'] * 1.25 + c['cr'] * 0.1) * P
        allcw += c['cw']
        g = None if i == 0 else (T(c['rts'] or c['ts0']) - T(cs[i - 1]['ts1'])).total_seconds()
        if i > 0 and g is not None and 300 <= g < 3600 and c['cw'] > c['cr']:
            p = cs[i - 1]; prefix = min(c['cw'], p['cw'] + p['cr'] + p['inp'])
            alt += ((c['cw'] - prefix) * 2 + (c['cr'] + prefix) * 0.1) * P
            reb_cur += c['cw'] * 1.25 * P; reb_read += prefix; delta += c['cw'] - prefix
        else:
            alt += (c['cw'] * 2 + c['cr'] * 0.1) * P
print('\nORCHESTRATOR cache cost now $%.0f; if every write were 1h: $%.0f (net %+.0f)' % (cur / 1e6, alt / 1e6, (alt - cur) / 1e6))
print('  rebuild-after-5-60m-gap writes cost now $%.0f; prefix that 1h would have kept: %.1fM tokens (+%.1fM genuinely new)' % (reb_cur / 1e6, reb_read / 1e6, delta / 1e6))
print('  upper bound (rebuild prefix read instead of written, no 1h premium elsewhere): saves $%.0f' % ((reb_read * (6.25 - 0.5)) / 1e6))
print('  all orchestrator cw %.1fM' % (allcw / 1e6))
