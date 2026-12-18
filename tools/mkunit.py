#!/usr/bin/env python3
"""把一個單元的規格檔（tools/units/<科>/<單元>.py）轉成網站資料檔，並自動登錄到頁面與 service worker。

用法：  python3 tools/mkunit.py tools/units/math/m4-1.py
        python3 tools/mkunit.py --all          # 重建 tools/units 底下全部規格檔

規格檔裡可用的函式（詳見 tools/README.md）：
  UNIT = dict(id, subject, chapter, title, levels={'必考':8,'常考':4}, secs={'4-1':'小節名'}, mapname={})
  C(id, name, sec='', card={...}, clusters=[('題型', [題目id...]), ...], imgs=[])
  Q(id, c, q, o, a, e, src='', st='自修', no='', ctx='', fig='', fh='', h=[], ans='', img='', imgnote='', orig='')
  P(paper, rnd, label, c, q, o, a, e, ans='', fh='', ctx='', fig='', img='', dup='')   # 段考卷題目，依原卷題號
  PAPER = {'A': '翰林 A卷', 'HA': '115 翰林 A卷', ...}; RND = {11: '4-1', ...}
  115 年考卷：PAPER 名稱以「115」開頭 → yr=115、題目出處寫「卷11」；dup='舊題id' 表示與舊題相同
  （只出現在依考卷練習／整份解析，不算觀念題數）；img='檔名'（math/img/檔名.jpg）。
  PD(paper, rnd, label, ('A', 11, '選擇 1'), **改動)   # 115 卷與舊卷同一題：照抄舊題（題目、選項、答案、解析），自動 dup；
                                                     # 選項順序或文字不同時用 o=、a= 等覆寫
  EXTRA(id, title, html)                 # 公式卡／易混淆比較／流程等分頁
  FOCUS = ['題目id' 或 ('A', 11, '選擇 3'), ...]   # ⭐ 重點題精選（只有數學頁有）
o=[] 代表非選擇題 → 寫完看答案自評（fill=True），ans 放標準答案。
"""
import json, re, sys, os, glob, hashlib, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBJ = {  # 科目資料夾: (全域變數, 資料檔前綴)
    'math': 'MATH_DATA', 'science': 'SCI_DATA', 'social': 'SOCIAL_DATA', 'chinese': 'CHI_DATA'}
KIND = {'選擇': 0, '填充': 1, '計算': 2, '題組': 3, '非選': 4, 'B填充': 5, '進階': 6, '素養': 7, '活用': 8}


def build(spec):
    subj = os.path.basename(os.path.dirname(spec))
    if subj not in SUBJ: sys.exit('規格檔要放在 tools/units/<math|science|social|chinese>/ 底下')
    ns = dict(concepts=[], qs=[], ps=[], extras=[])
    def C(id, name, sec='', card=None, clusters=(), imgs=()):
        ns['concepts'].append(dict(id=id, name=name, n=0, level='一般', sec=sec, card=card or {}, imgs=list(imgs),
                                   clusters=[dict(t=t, n=len(ids), ids=list(ids)) for t, ids in clusters]))
    def Q(id, c, q, o, a, e, src='', st='自修', no='', ctx='', fig='', fh='', h=(), ans='', img='', imgnote='', orig='', chk='', **kw):
        ns['qs'].append(dict(id=id, no=str(no), c=c, src=src, st=st, pk=None, pname=None, pord=0, ctx=ctx, fig=fig,
                             q=q, o=list(o), a=a if o else 1, e=e.strip(), h=list(h), rep=False, img=img, imgnote=imgnote,
                             fh=fh, maps=[], chk=chk, orig=orig, fill=not o, ans=ans))
        ns['qs'][-1].update(kw)   # 例如平時考錯題：grp='重點卡叢集名'、pk／pname／pord／yr=115（自成一份「依考卷練習」）
    def P(paper, rnd, label, c, q, o, a, e, ans='', fh='', ctx='', fig='', img='', dup=''):
        ns['ps'].append(dict(paper=paper, rnd=rnd, label=label, c=c, q=q, o=list(o), a=a, e=e, ans=ans, fh=fh, ctx=ctx, fig=fig, img=img, dup=dup))
    def EXTRA(id, title, html): ns['extras'].append(dict(id=id, title=title, html=html))
    pds = []
    def PD(paper, rnd, label, src, **kw): pds.append((paper, rnd, label, tuple(src), kw))
    g = dict(C=C, Q=Q, P=P, PD=PD, EXTRA=EXTRA, PAPER={}, RND={}, FOCUS=[], UNIT={})
    exec(open(spec, encoding='utf-8').read(), g)
    U, PAPER, RND = g['UNIT'], g['PAPER'], g['RND']
    pmap = {(x['paper'], x['rnd'], x['label']): x for x in ns['ps']}
    for paper, rnd, label, src, kw in pds:
        if src not in pmap: sys.exit('PD 找不到舊題：%s' % (src,))
        bad = set(kw) - set(pmap[src]) - {'dup'}
        if bad: sys.exit('PD 不認得的參數：%s' % bad)
        x = dict(pmap[src], paper=paper, rnd=rnd, label=label, dup=src); x.update(kw); ns['ps'].append(x)
    order = {k: i + 1 for i, k in enumerate(PAPER)}
    qs = ns['qs']
    idmap, cnt = {}, collections.Counter()
    def kind(lb): return KIND.get(lb.split()[0], 9)
    def num(lb): m = re.findall(r'\d+', lb); return int(m[0]) if m else 0
    for x in sorted(ns['ps'], key=lambda x: (order.get(x['paper'], 99), x['rnd'], kind(x['label']), num(x['label']))):
        key = (x['paper'], x['rnd']); cnt[key] += 1
        qid = '%sp%s%d-%d' % (U['id'].replace('-', ''), x['paper'], x['rnd'], cnt[key])
        idmap[(x['paper'], x['rnd'], x['label'])] = qid
        fill = not x['o']
        e = x['e'].strip()
        if subj == 'math': e = e.replace('\\frac', '\\dfrac').replace('\\ddfrac', '\\dfrac')
        y115 = PAPER[x['paper']].startswith('115')
        rn = ('卷%d' if y115 else '第%d回') % x['rnd']
        qs.append(dict(id=qid, no=x['label'], c=x['c'], src='%s・%s %s' % (PAPER[x['paper']], rn, x['label']), st='考卷',
                       pk='p%s%d' % (x['paper'], x['rnd']), pname='%s・%s（%s）' % (PAPER[x['paper']], rn, RND.get(x['rnd'], '')),
                       pord=order.get(x['paper'], 99) * 100 + x['rnd'], ctx=x['ctx'], fig=x['fig'], q=re.sub(r'\\n(?![a-zA-Z])', '\n', x['q']),
                       o=x['o'], a=1 if fill else x['a'], e=e, h=[], rep=False, img=x['img'], imgnote='', fh=x['fh'], maps=[], chk='',
                       orig='', fill=fill, ans=x['ans'], pno=kind(x['label']) * 100 + num(x['label'])))
        if y115: qs[-1]['yr'] = 115
        if x['dup']: qs[-1]['dup'] = x['dup']
    for q in qs:
        q['q'] = re.sub(r'\\n(?![a-zA-Z])', '\n', q['q'])   # \neq 等 LaTeX 指令不能當換行（2026-12-18）
        if isinstance(q.get('dup'), tuple): q['dup'] = idmap[q['dup']]
    ids = {q['id'] for q in qs}
    dup = [k for k, v in collections.Counter(q['id'] for q in qs).items() if v > 1]
    if dup: sys.exit('題目 id 重複：%s' % dup)
    cids = {c['id'] for c in ns['concepts']}
    badd = [q['id'] for q in qs if q.get('dup') and q['dup'] not in ids]
    if badd: sys.exit('dup 指到不存在的題目：%s' % badd)
    bad = sorted({q['c'] for q in qs if q['c'] not in cids})
    if bad: sys.exit('題目用到未定義的觀念：%s' % bad)
    # 代表題／陷阱題、觀念自我檢查、分步做（2026-12-14）：tools/units/<科>/plus/<單元>.py
    #   REPS = {觀念: [('考法', 代表題id, 陷阱題id 或 None), ...]}   → 代表題＋陷阱題＝必考精選（取代 FOCUS）
    #   CHECKS = {觀念: [('問題', '參考答案'), ...]}                  → 重點卡「觀念自我檢查」
    #   STEPS = {題目id: [('這一步要做什麼', '這一步的結果'), ...]}     → 作答時「🪜 分步做」
    plus = os.path.join(os.path.dirname(spec), 'plus', os.path.basename(spec))
    pg = dict(REPS={}, CHECKS={}, STEPS={})
    if os.path.exists(plus): exec(open(plus, encoding='utf-8').read(), pg)
    def rid(x): return idmap.get(x) if isinstance(x, tuple) else x
    qby = {q['id']: q for q in qs}
    if pg['REPS']:
        g['FOCUS'] = []
        for cid, rows in pg['REPS'].items():
            if cid not in cids: sys.exit('REPS 觀念不存在：%s' % cid)
            for t, r, tr in rows:
                for x in (r, tr):
                    if x is None: continue
                    x = rid(x)
                    if x not in qby: sys.exit('REPS 題目不存在：%s %s' % (cid, x))
                    if qby[x].get('dup'): sys.exit('REPS 不能用重複題：%s' % x)
                    if qby[x]['c'] != cid: print('⚠ REPS %s 的題目 %s 屬於觀念 %s' % (cid, x, qby[x]['c']))
                    g['FOCUS'].append(x)
    for sid in pg['STEPS']:
        if rid(sid) not in qby: sys.exit('STEPS 題目不存在：%s' % (sid,))
    focus = []
    for f in g['FOCUS']:
        f = idmap.get(f) if isinstance(f, tuple) else f
        if f in ids: focus.append(f)
        else: print('⚠ 重點題找不到：', f)
    for q in qs: q['rep'] = q['id'] in focus
    for sid, st in pg['STEPS'].items(): qby[rid(sid)]['steps'] = [dict(t=t, a=a) for t, a in st]
    lv = U.get('levels', {'必考': 8, '常考': 4})
    n = collections.Counter(q['c'] for q in qs if not q.get('dup'))
    for c in ns['concepts']:
        c['n'] = n[c['id']]
        c['level'] = '必考' if c['n'] >= lv['必考'] else '常考' if c['n'] >= lv['常考'] else '一般'
        for k in c['clusters']:
            miss = [i for i in k['ids'] if i not in ids]
            if miss: print('⚠ 題型「%s」有找不到的題目：%s' % (k['t'], miss))
            k['ids'] = [i for i in k['ids'] if i in ids]; k['n'] = len(k['ids'])
        pids = [q['id'] for q in qs if q['c'] == c['id'] and q['st'] == '考卷' and not q.get('yr')]
        if pids: c['clusters'].append(dict(t='段考卷題目', n=len(pids), ids=pids))
        nids = [q['id'] for q in qs if q['c'] == c['id'] and q.get('yr') == 115 and not q.get('dup') and not q.get('grp')]
        has114 = any(q['st'] == '考卷' and not q.get('yr') for q in qs)   # 只有 115 卷的新單元 → 叫「115 年段考卷題目」
        if nids: c['clusters'].append(dict(t='115 年段考卷新題' if has114 else '115 年段考卷題目', n=len(nids), ids=nids))
        for gname in dict.fromkeys(q['grp'] for q in qs if q.get('grp')):
            gids = [q['id'] for q in qs if q['c'] == c['id'] and q.get('grp') == gname]
            if gids: c['clusters'].append(dict(t=gname, n=len(gids), ids=gids))
        c['clusters'] = [k for k in c['clusters'] if k['n']]
        if c['id'] in pg['REPS']:
            c['reps'] = [dict(t=t, id=rid(r), trap=rid(tr) if tr else '') for t, r, tr in pg['REPS'][c['id']]]
            for x in c['reps']:
                if x['trap']: qby[x['trap']]['trap'] = True
        if c['id'] in pg['CHECKS']: c['chk'] = [dict(q=a, a=b) for a, b in pg['CHECKS'][c['id']]]
        if not c['sec']: del c['sec']
    ns['concepts'].sort(key=lambda c: -c['n'])
    u = dict(id=U['id'], subject=U['subject'], chapter=U['chapter'], title=U['title'], total=len(qs), levels=lv,
             secs=U.get('secs', {}), mapname=U.get('mapname', {}), concepts=ns['concepts'], questions=qs, extras=ns['extras'])
    if subj == 'math' or pg['REPS']: u['focus'] = focus
    fn = os.path.splitext(os.path.basename(spec))[0] + '.js'
    var = SUBJ[subj]
    out = os.path.join(ROOT, subj, 'data', fn)
    open(out, 'w', encoding='utf-8').write('window.%s=window.%s||[];window.%s.push(%s);\n' % (var, var, var, json.dumps(u, ensure_ascii=False)))
    register(subj, 'data/' + fn)
    print('✔ %s/%s：%d 題（考卷 %d、其他 %d），觀念 %d，必考精選 %d；115 卷 %d 題（重複 %d）' % (subj, fn, len(qs), sum(q['st'] == '考卷' for q in qs),
          sum(q['st'] != '考卷' for q in qs), len(ns['concepts']), len(focus), sum(q.get('yr') == 115 for q in qs), sum(bool(q.get('dup')) for q in qs)))
    imgs = sorted({'img/%s.jpg' % q['img'] for q in qs if q.get('img')})
    if imgs: register_imgs(subj, imgs)
    return subj


def register(subj, path):
    """在 <subj>/app.html 加 <script src=data/...>（接在最後一個 data 檔之後），並加入 sw.js 的 FILES。"""
    ip = os.path.join(ROOT, subj, 'app.html'); h = open(ip, encoding='utf-8').read()
    tag = '<script src="%s"></script>' % path
    if tag not in h:
        last = list(re.finditer(r'<script src="data/[^"]+"></script>\n?', h))[-1]
        h = h[:last.end()] + ('' if h[last.end() - 1] == '\n' else '\n') + tag + '\n' + h[last.end():]
        open(ip, 'w', encoding='utf-8').write(h)
    sp = os.path.join(ROOT, subj, 'sw.js'); s = open(sp, encoding='utf-8').read()
    m = re.search(r'const FILES = (\[.*?\]);', s, re.S)
    files = json.loads(m.group(1))
    if path not in files:
        i = max([k for k, f in enumerate(files) if f.startswith('data/')] or [1]) + 1
        files.insert(i, path)
        s = s[:m.start(1)] + json.dumps(files, ensure_ascii=False) + s[m.end(1):]
        open(sp, 'w', encoding='utf-8').write(s)


def register_imgs(subj, paths):
    sp = os.path.join(ROOT, subj, 'sw.js'); s = open(sp, encoding='utf-8').read()
    m = re.search(r'const FILES = (\[.*?\]);', s, re.S)
    files = json.loads(m.group(1)); add = [x for x in paths if x not in files]
    miss = [x for x in paths if not os.path.exists(os.path.join(ROOT, subj, x))]
    if miss: print('⚠ 圖片檔不存在：', miss)
    if add:
        files += add
        s = s[:m.start(1)] + json.dumps(files, ensure_ascii=False) + s[m.end(1):]
        open(sp, 'w', encoding='utf-8').write(s)


def bump(subj):
    """依頁面＋資料檔內容更新 service worker 版本，iPad 才會換新版。"""
    sp = os.path.join(ROOT, subj, 'sw.js'); s = open(sp, encoding='utf-8').read()
    parts = sorted(glob.glob(os.path.join(ROOT, subj, 'data', '*.js'))) + [os.path.join(ROOT, subj, 'app.html')]
    hsh = hashlib.md5(b''.join(open(f, 'rb').read() for f in parts)).hexdigest()[:8]
    s = re.sub(r"const VER = '([a-z]+)-[^']*'", lambda m: "const VER = '%s-%s'" % (m.group(1), hsh), s, count=1)
    open(sp, 'w', encoding='utf-8').write(s)
    print('  %s/sw.js 版本 → %s' % (subj, hsh))


if __name__ == '__main__':
    specs = sorted(glob.glob(os.path.join(ROOT, 'tools', 'units', '*', '*.py'))) if sys.argv[1:] == ['--all'] else sys.argv[1:]
    if not specs: sys.exit(__doc__)
    for sj in sorted({build(s) for s in specs}): bump(sj)
