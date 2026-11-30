import json, glob, re, collections
D = '/home/claude/fifi-exam/math/data/'
PAPER = {'A': '翰林 A卷', 'B': '翰林 B卷', 'C': '翰林 C卷', 'J': '金安 A卷'}
RND = {6: '2-2', 7: '2-3', 8: '3-1', 9: '3-2', 10: '2-2～3-2 複習'}
UNIT_OF = {**{f'm{i}': 'm2-2' for i in range(1, 7)}, 'm7': 'm2-3', 'm8': 'm2-3', 'm9': 'm2-3', 'm10': 'm2-3',
           **{f'n{i}': 'm3-1' for i in range(1, 7)}, **{f'n{i}': 'm3-2' for i in range(7, 11)}}
OLDPK = {('A', 8): ['a8'], ('C', 6): ['c6'], ('C', 7): ['c7'], ('B', 10): ['b10'], ('J', 8): ['ja8']}
FOCUSMAP = {'m2-11': ('B', 10, '選擇 1'), 'm2-14': ('B', 10, '選擇 9'), 'm2-3': ('C', 6, '填充 1'), 'm2-6': ('C', 6, '填充 3'), 'm2-8': ('C', 6, '填充 5'),
 'm2-30': ('C', 7, '選擇 2'), 'm2-31': ('C', 7, '選擇 3'), 'm2-33': ('C', 7, '選擇 5'), 'm2-34': ('C', 7, '選擇 6'), 'm2-37': ('C', 7, '選擇 9'), 'm2-47': ('C', 7, '填充 6'),
 'm3-19': ('J', 8, '選擇 4'), 'm3-20': ('J', 8, '選擇 10'), 'm3-1': ('A', 8, '選擇 1'), 'm3-2': ('A', 8, '選擇 2'), 'm3-4': ('A', 8, '選擇 4')}
items = []
def P(paper, rnd, label, c, q, o, a, e, ans=''):
    items.append(dict(paper=paper, rnd=rnd, label=label, c=c, q=q, o=o, a=a, e=e, ans=ans))
for f in sorted(glob.glob('/home/claude/build/p[ABCJ][0-9]*.py')): exec(open(f).read())
done = {(x['paper'], x['rnd']) for x in items}
order = {'A': 1, 'B': 2, 'C': 3, 'J': 4}
def kind(lb): return {'選擇': 0, '填充': 1, '計算': 2, 'B填充': 3}[lb.split()[0]]
units = {}
for fn in ['m2-2', 'm2-3', 'm3-1', 'm3-2']:
    s = open(D + fn + '.js').read(); pre = s[:s.index('push(') + 5]; units[fn] = (pre, json.loads(s[len(pre):s.rindex(')')]))
idmap = {}
for (paper, rnd) in done:
    for pk in OLDPK.get((paper, rnd), []):
        for fn, (pre, u) in units.items(): u['questions'] = [q for q in u['questions'] if q.get('pk') != pk]
for fn, (pre, u) in units.items(): u['questions'] = [q for q in u['questions'] if not q['id'].startswith('p')]
cnt = collections.Counter()
for x in sorted(items, key=lambda x: (order[x['paper']], x['rnd'], kind(x['label']), int(re.findall(r'\d+', x['label'])[0]))):
    key = (x['paper'], x['rnd']); cnt[key] += 1
    qid = 'p%s%d-%d' % (x['paper'], x['rnd'], cnt[key])
    idmap[(x['paper'], x['rnd'], x['label'])] = qid
    fill = not x['o']
    e = x['e'].strip().replace('\\frac', '\\dfrac').replace('\\ddfrac', '\\dfrac')
    q = dict(id=qid, no=x['label'], c=x['c'], src='%s・第%d回 %s' % (PAPER[x['paper']], x['rnd'], x['label']), st='考卷',
             pk='p%s%d' % (x['paper'], x['rnd']), pname='%s・第%d回（%s）' % (PAPER[x['paper']], x['rnd'], RND[x['rnd']]),
             pord=order[x['paper']] * 100 + x['rnd'], ctx='', fig='', q=x['q'].replace('\\n', '\n'), o=x['o'], a=1 if fill else x['a'],
             e=e, h=[], rep=False, img='', imgnote='', fh='', maps=[], chk='', orig='', fill=fill, ans=x['ans'])
    units[UNIT_OF[x['c']]][1]['questions'].append(q)
for fn, (pre, u) in units.items():
    ids = {q['id'] for q in u['questions']}
    foc = []
    for f in u.get('focus', []):
        if f in ids: foc.append(f)
        elif f in FOCUSMAP and FOCUSMAP[f] in idmap: foc.append(idmap[FOCUSMAP[f]])
        else: print('drop focus', fn, f)
    u['focus'] = foc
    for q in u['questions']: q['rep'] = q['id'] in foc
    cnt2 = collections.Counter(q['c'] for q in u['questions'])
    for c in u['concepts']:
        c['n'] = cnt2[c['id']]
        c['level'] = '必考' if c['n'] >= u['levels']['必考'] else '常考' if c['n'] >= u['levels']['常考'] else '一般'
        c['clusters'] = [k for k in c['clusters'] if any(i in ids for i in k['ids'])]
        for k in c['clusters']: k['ids'] = [i for i in k['ids'] if i in ids]; k['n'] = len(k['ids'])
        pids = [q['id'] for q in u['questions'] if q['c'] == c['id'] and q['id'].startswith('p')]
        if pids:
            c['clusters'].append(dict(t='段考卷題目', n=len(pids), ids=pids))
        c['clusters'] = [k for k in c['clusters'] if k['n']]
    u['concepts'].sort(key=lambda c: -c['n'])
    u['total'] = len(u['questions'])
    open(D + fn + '.js', 'w').write(pre + json.dumps(u, ensure_ascii=False) + ');\n')
    print(fn, u['total'], sum(1 for q in u['questions'] if q['id'].startswith('p')), len(foc))
