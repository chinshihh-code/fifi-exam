import json, collections
ns = {}; exec(open('/home/claude/build/annL.py').read(), ns)
D = '/home/claude/fifi-exam/math/data/'
UNIT = {('2-2','2'):'m2-2', ('2-3','3'):'m2-3', ('3-1','1'):'m3-1', ('3-2','2'):'m3-2'}
files = {'m2-2':'m2-2.js','m2-3':'m2-3.js','m3-1':'m3-1.js','m3-2':'m3-2.js'}
which = {'a':'m2-2','b':'m2-3','c':'m3-1','d':'m3-2'}
for uid, fn in files.items():
    s = open(D+fn).read(); pre = s[:s.index('push(')+5]; u = json.loads(s[len(pre):s.rindex(')')])
    u['questions'] = [q for q in u['questions'] if not q['id'].startswith('mL-')]
    for x in ns['L']:
        if which[x['key'][0]] != uid: continue
        fill = not x['o']
        u['questions'].append(dict(id='mL-'+x['key'], no=x['key'], c=x['c'], src=x['src'], st='良師', pk='ls', pname='良師講義（精選）', pord=999,
            ctx='', fig='', q=x['q'], o=x['o'], a=1 if fill else x['a'], e=x['e'].replace('\\frac', '\\dfrac').replace('\\ddfrac', '\\dfrac'),
            h=[], rep=False, img='', imgnote='', fh='', maps=[], chk='', orig='', fill=fill, ans=x['ans'], _t=x['t']))
    ids = {q['id'] for q in u['questions']}
    foc = [('mL-'+k if not k.startswith('m') else k) for k in ns['FOCUS'][uid]]
    assert all(f in ids for f in foc), [f for f in foc if f not in ids]
    for q in u['questions']: q['rep'] = q['id'] in foc
    u['focus'] = foc
    # 重算觀念題數與考法分組
    cnt = collections.Counter(q['c'] for q in u['questions'])
    for c in u['concepts']:
        n = cnt[c['id']]; c['n'] = n
        c['level'] = '必考' if n >= u['levels']['必考'] else '常考' if n >= u['levels']['常考'] else '一般'
        for q in u['questions']:
            if q['c'] == c['id'] and q.get('_t'):
                cl = next((k for k in c['clusters'] if k['t'] == q['_t']), None)
                if not cl: cl = dict(t=q['_t'], n=0, ids=[]); c['clusters'].append(cl)
                if q['id'] not in cl['ids']: cl['ids'].append(q['id']); cl['n'] += 1
        c['clusters'].sort(key=lambda k: -k['n'])
    u['concepts'].sort(key=lambda c: -c['n'])
    for q in u['questions']: q.pop('_t', None)
    u['total'] = len(u['questions'])
    open(D+fn, 'w').write(pre + json.dumps(u, ensure_ascii=False) + ');\n')
    print(uid, u['total'], sum(1 for q in u['questions'] if q['st']=='良師'), [(c['id'], c['n'], c['level']) for c in u['concepts']])
