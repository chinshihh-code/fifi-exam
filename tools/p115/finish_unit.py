"""python3 finish_unit.py <資料檔> '<a>=<b>,...'  手動補標重複、加「115 年段考卷新題」叢集、重算題數、圖片加進 sw.js"""
import json, sys, collections, re
F = sys.argv[1]; extra = dict(x.split('=') for x in sys.argv[2].split(',') if x) if len(sys.argv) > 2 else {}
s = open(F, encoding='utf8').read(); pre = s[:s.index('push(') + 5]; j = json.loads(s[len(pre):s.rindex(')')])
Q = {q['id']: q for q in j['questions']}
for a, b in extra.items():
    while Q[b].get('dup'): b = Q[b]['dup']
    Q[a]['dup'] = b
is115 = lambda q: q['src'].startswith(('115上翰林社會', '115上金安社會'))
new = collections.defaultdict(list)
for q in j['questions']:
    if is115(q) and not q.get('dup'): new[q['c']].append(q['id'])
cnt = collections.Counter(q['c'] for q in j['questions'] if not q.get('dup') and q.get('st') != '仿題')
for c in j['concepts']:
    c['clusters'] = [cl for cl in c['clusters'] if cl['t'] != '115 年段考卷新題']
    if new[c['id']]: c['clusters'].append(dict(t='115 年段考卷新題', n=len(new[c['id']]), ids=new[c['id']]))
    c['n'] = cnt[c['id']]
    c['level'] = '必考' if c['n'] >= j['levels']['必考'] else '常考' if c['n'] >= j['levels']['常考'] else c['level']
j['total'] = sum(cnt.values())
open(F, 'w', encoding='utf8').write(pre + json.dumps(j, ensure_ascii=False) + ');')
nd = sum(1 for q in j['questions'] if q.get('dup')); nn = sum(len(v) for v in new.values())
print('dup', nd, 'new', nn, 'card total', j['total']); print([(c['id'], c['n'], c['level'], len(new[c['id']])) for c in j['concepts']])
# sw.js
p = '/home/claude/fifi-exam/social/sw.js'; t = open(p, encoding='utf8').read()
m = re.search(r'const FILES = (\[.*?\]);', t, re.S); L = json.loads(m.group(1))
for q in j['questions']:
    if q['img'] and f"img/{q['img']}.jpg" not in L: L.append(f"img/{q['img']}.jpg")
L = L[:8] + sorted(set(L[8:])); t = t[:m.start(1)] + json.dumps(L, ensure_ascii=False) + t[m.end(1):]; open(p, 'w', encoding='utf8').write(t)
