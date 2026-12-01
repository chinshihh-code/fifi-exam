"""用法：python3 merge_unit.py <unit資料檔> <id前綴> <PDF設定key> 模組...  （只合併＋截圖＋自動標重複，不加叢集）"""
import json, sys, collections, importlib, re, difflib, subprocess, os
import os; sys.path.insert(0, os.environ.get('P115_WORK', '/home/claude/work')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
F, PFX, PDFSET, mods = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
for m in mods: importlib.import_module(m)
SRC = '/mnt/user-data/uploads/來源/考卷/115上國中校用卷2年級(只有簡答)/'
H = SRC + '115上翰林2上校卷/115上翰林社會2上校卷/'
PDF = {'geo': {'A': H + '115上翰林社會2上A卷_學用.pdf', 'B': H + '115上翰林社會2上B卷_學用.pdf', 'J': SRC + '金安/社會/115上 金安 翰版 地理科2上A卷_學用.pdf'},
       'hist': {'A': H + '115上翰林社會2上A卷_學用.pdf', 'B': H + '115上翰林社會2上B卷_學用.pdf', 'J': SRC + '金安/社會/115上 金安 翰版 歷史科2上A卷_學用.pdf'}}[PDFSET]
IMG = '/home/claude/fifi-exam/social/img/'
from PIL import Image
pages = {}
def page(k, pg):
    if (k, pg) not in pages:
        out = f'/tmp/hi_{PDFSET}_{k}_{pg}'
        if not os.path.exists(out + '.png'):
            subprocess.run(['pdftoppm', '-r', '220', '-f', str(pg), '-l', str(pg), '-png', '-singlefile', PDF[k], out], check=True)
        pages[(k, pg)] = Image.open(out + '.png').convert('RGB')
    return pages[(k, pg)]
s = open(F, encoding='utf8').read(); pre = s[:s.index('push(') + 5]; j = json.loads(s[len(pre):s.rindex(')')])
is115 = lambda q: q['src'].startswith(('115上翰林社會', '115上金安社會'))
assert not any(is115(q) for q in j['questions']), 'already merged'
nos = [q['no'] for q in j['questions'] if isinstance(q.get('no'), int)]; no = max(nos)
ids = {q['id'] for q in j['questions']}; cids = {c['id'] for c in j['concepts']}
names = {}; newimgs = []
for it in common.ITEMS:
    assert it['c'] in cids, it
    img = it['img']
    if isinstance(img, tuple):
        k, pg, box = img
        if img not in names:
            n = sum(1 for x in names if x[0] == k and x[2] == it['src'].split(' ')[1]) if False else len([x for x in names if x[0] == k]) + 1
            nm = f"{PFX}-115{k}{it['src'].split('卷')[2].split(' ')[0] if False else ''}"
            vol = re.search(r'卷(\d+) ', it['src']).group(1)
            nm = f'{PFX}-115{k}{vol}-{len([x for x in names.values() if x.startswith(f"{PFX}-115{k}{vol}-")]) + 1}'
            sc = 220 / 130
            page(k, pg).crop(tuple(int(v * sc) for v in box)).save(IMG + nm + '.jpg', quality=85)
            names[img] = nm; newimgs.append(nm)
        img = names[img]
    no += 1
    while f'{PFX}-{no}' in ids: no += 1
    j['questions'].append(dict(id=f'{PFX}-{no}', no=no, c=it['c'], src=it['src'], st='考卷', ctx=it['ctx'], fig=it['fig'], q=it['q'], o=it['o'],
                               a=it['a'], e=it['e'], rep=False, img=img, imgnote='', fh='', maps=[], chk=''))
N = lambda t: re.sub(r'(圖表內容|表格|內容|剪報文字)[:：]?', '', re.sub(r'[\s\W_]', '', t))
T = lambda q: N(q.get('ctx', '') + q['q'] + q.get('fig', ''))
R = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
Q = {q['id']: q for q in j['questions']}
pool = [q for q in j['questions'] if not is115(q)]; rows = []
for q in [q for q in j['questions'] if is115(q)]:
    best = max(pool, key=lambda o: min(R(T(q), T(o)), R(N(''.join(q['o'])), N(''.join(o['o'])))))
    sc = min(R(T(q), T(best)), R(N(''.join(q['o'])), N(''.join(best['o']))))
    ok = sc >= 0.6 and q['a'] == best['a'] and R(N(q['o'][q['a']]), N(best['o'][best['a']])) >= 0.8
    if ok:
        root = best
        while root.get('dup'): root = Q[root['dup']]
        q['dup'] = root['id']
    rows.append((sc, ok, q, best)); pool.append(q)
open('/tmp/dups.txt', 'w').write('\n'.join(f"{sc:.2f} {'DUP' if ok else '---'} {q['id']} {q['src'][3:]} ⇐ {b['id']} {b['src'][:26]} a{q['a']}/{b['a']} | {q['q'][:28]} | {b['q'][:28]}" for sc, ok, q, b in sorted(rows, key=lambda r: -r[0])))
open(F, 'w', encoding='utf8').write(pre + json.dumps(j, ensure_ascii=False) + ');')
open('/tmp/newimgs.txt', 'w').write('\n'.join(newimgs))
print('added', len(common.ITEMS), 'dup', sum(1 for r in rows if r[1]), 'imgs', len(newimgs))
