#!/usr/bin/env python3
"""三段複習預習確認表（首頁「考程進度」）的項目清單產生器。

讀各科三段單元資料檔，算出每個「單元 × 教材」對應哪些題目（dup 題換成原題 id），
寫進 app.html 的 /*PLAN3-DATA*/ … /*PLAN3-DATA-END*/ 之間（const PLAN3 = {...}）。
首頁用這份清單讀各科 localStorage 的作答紀錄（<PFX>_STAT），顯示「已做 X/Y・對 Z」。

題庫有增減（例如國文第九課加了 115 卷）後重跑：python3 tools/plan3.py
需要 node。勾選紀錄存在首頁 S.checklistState（鍵 p3:<項目>:pre／rev，值＝勾選日期）。
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 科目設定：顯示名稱、資料檔、localStorage 前綴、頁面路徑
SUBJ = {
    'chi':  dict(pfx='CHI',    path='chinese/', var='CHI_DATA'),
    'math': dict(pfx='MATH',   path='math/',    var='MATH_DATA'),
    'sci':  dict(pfx='SCI',    path='science/', var='SCI_DATA'),
    'soc':  dict(pfx='SOCIAL', path='social/',  var='SOCIAL_DATA'),
}
FILES = ['chinese/data/chi-l7.js', 'chinese/data/chi-l9.js', 'chinese/data/chi-z1.js',
         'math/data/m4-1.js', 'math/data/m4-2.js', 'math/data/m4-3.js', 'math/data/m5.js',
         'science/data/phy-ch5.js', 'science/data/phy-ch6.js',
         'social/data/civ-ch5.js', 'social/data/civ-ch6.js', 'social/data/hist-ch5.js',
         'social/data/hist-ch6.js', 'social/data/geo-ch5.js', 'social/data/geo-ch6.js']

# 教材：(代號, 名稱, 篩選)；篩選 None＝網站沒有（林陽影片、耳背王），只能手動勾
def st(*names): return lambda q: q.get('st') in names
def src(pat):
    r = re.compile(pat)
    return lambda q: bool(r.search(q.get('src') or ''))

M_CHI = [('tj', '教學式', st('講義', '自修')), ('bc', '補充講義', st('補充講義', '會考類題')),
         ('a', 'A卷', src(r'翰林 A卷')), ('b', 'B卷', src(r'翰林 B卷'))]
M_MATH = [('ls', '良師講義', st('良師')), ('a', 'A卷', src(r'^115 翰林 A卷')),
          ('b', 'B卷', src(r'^115 翰林 B卷')), ('c', 'C卷', src(r'翰林 C卷'))]
M_SCI = [('jy', '講義', st('講義')), ('a', 'A卷', src(r'翰林 A卷')), ('b', 'B卷', src(r'翰林 B卷')),
         ('ebw', '耳背王段考卷', None)]
M_BB = [('fc', '閃卡', None), ('cb', '化學式組合', None), ('ct', '原卷填空', lambda q: q['id'].startswith('bb6-')), ('pt', '週期表', None)]
M_SOC = [('ly', '林陽影片', None), ('tj', '教學式', st('講義')),
         ('a', 'A卷', src(r'翰林社會2上A卷')), ('b', 'B卷', src(r'翰林社會2上B卷'))]

# 群組（畫面上一科一塊）：(群組代號, 名稱, 科目, 教材, [(列代號, 列名稱, 單元id, 小節或 None, 沒有的教材)])
GROUPS = [
    ('chi', '國文', 'chi', M_CHI, [
        ('c7', '第七課 張釋之執法', 'chi-7', None, []),
        ('c9', '第九課 一棵開花的樹', 'chi-9', None, []),
        ('cz1', '自學選文一 世說新語選', 'chi-z1', None, ['a', 'b']),
    ]),
    ('math', '數學', 'math', M_MATH, [
        ('m41', '4-1 因式分解法解一元二次方程式', 'm4-1', None, []),
        ('m42', '4-2 配方法與公式解', 'm4-2', None, []),
        ('m43', '4-3 應用問題', 'm4-3', None, []),
        ('m5', '第5章 統計資料處理', 'm5', None, ['c']),
    ]),
    ('sci', '理化', 'sci', M_SCI, []),          # 列由小節自動產生
    ('sbb', '理化・第六章必背', 'sci', M_BB, [   # 2026-12-31：老師的第六章講義填充 7 張（tools/units/science/bibei6.py）
        ('bb', '第六章必背（週期表、離子、符號、特性、族、原子、化學式）', 'phy-6', None, []),
    ]),
    ('civ', '公民', 'soc', M_SOC, [
        ('v5', '第五章 地方政府', 'civ-5', None, []),
        ('v6', '第六章 政治參與', 'civ-6', None, []),
    ]),
    ('hist', '歷史', 'soc', M_SOC, [
        ('h5', '第五章 西力衝擊下的東亞世界', 'hist-5', None, []),
        ('h6', '第六章 清末變局與社會文化的變遷', 'hist-6', None, []),
    ]),
    ('geo', '地理', 'soc', M_SOC, [
        ('g5', '第五章 東北亞的自然環境與文化', 'geo-5', None, []),
        ('g6', '第六章 東北亞的經濟發展與挑戰', 'geo-6', None, []),
    ]),
]

JS = r"""
const fs=require('fs'),vm=require('vm');const ctx={window:{MATH_DATA:[],SCI_DATA:[],SOCIAL_DATA:[],CHI_DATA:[]}};vm.createContext(ctx);
for(const f of process.argv.slice(2))vm.runInContext(fs.readFileSync(f,'utf8'),ctx);
const out={};for(const k in ctx.window)out[k]=ctx.window[k].map(u=>({id:u.id,secs:u.secs||{},concepts:(u.concepts||[]).map(c=>({id:c.id,sec:c.sec})),
qs:u.questions.map(q=>({id:q.id,src:q.src,st:q.st,sec:q.sec,c:q.c,dup:q.dup}))}));
process.stdout.write(JSON.stringify(out));
"""


def load():
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(JS); js = f.name
    try:
        out = subprocess.check_output(['node', js] + [os.path.join(ROOT, p) for p in FILES])
    finally:
        os.unlink(js)
    return json.loads(out)


def main():
    data = load()
    units = {}
    for var, us in data.items():
        for u in us: units[u['id']] = u
    bbp = os.path.join(ROOT, 'science', 'data', 'bibei6.js')   # 第六章必背的填空題（不在單元題庫裡）
    if os.path.exists(bbp):
        bb = json.loads(open(bbp, encoding='utf-8').read().split('=', 1)[1].rstrip().rstrip(';'))
        units['phy-6']['qs'] += [dict(id=q['id'], src=q['src'], st=q['st'], sec=None, c=q['c'], dup=None) for q in bb['qs']]
    rows_out, alias = [], {}
    groups_out = []
    for gk, gname, sk, mats, rows in GROUPS:
        if gk == 'sci':   # 理化依小節
            rows = []
            for uid in ('phy-5', 'phy-6'):
                for sec, nm in units[uid]['secs'].items():
                    rows.append((sec.replace('-', ''), f'{sec} {nm}', uid, sec, []))
        g = dict(k=gk, name=gname, path=SUBJ[sk]['path'], pfx=SUBJ[sk]['pfx'],
                 mats=[[mk, mn, f is not None] for mk, mn, f in mats], rows=[])
        for rk, rname, uid, sec, na in rows:
            u = units[uid]
            byid = {q['id']: q for q in u['qs']}
            csec = {c['id']: c['sec'] for c in u['concepts']}
            def canon(q):
                g_ = 0
                while q.get('dup') and q['dup'] in byid and g_ < 5:
                    q = byid[q['dup']]; g_ += 1
                return q['id']
            cells = {}
            for mk, mn, f in mats:
                if mk in na: cells[mk] = None; continue
                if f is None: cells[mk] = {'man': 1}; continue
                ids = []
                for q in u['qs']:
                    if sec and (q.get('sec') or csec.get(q.get('c'))) != sec: continue
                    if not f(q): continue
                    c = canon(q)
                    if c != q['id']: alias.setdefault(SUBJ[sk]['pfx'], {})[q['id']] = c
                    if c not in ids: ids.append(c)
                cells[mk] = {'q': ids}
            g['rows'].append(dict(k=f'{gk}.{rk}', name=rname, unit=uid, cells=cells))
            print(f'{gname:4} {rname:28}', '  '.join(
                f"{mn}:{'—' if cells[mk] is None else ('手動' if 'man' in cells[mk] else len(cells[mk]['q']))}"
                for mk, mn, _ in mats))
        groups_out.append(g)
    plan = dict(start='2026-12-19', end='2027-01-17', groups=groups_out, alias=alias)
    js = 'const PLAN3 = ' + json.dumps(plan, ensure_ascii=False, separators=(',', ':')) + ';'
    p = os.path.join(ROOT, 'app.html')
    html = open(p, encoding='utf-8').read()
    a, b = '/*PLAN3-DATA*/', '/*PLAN3-DATA-END*/'
    assert a in html and b in html, '找不到 PLAN3 標記'
    i, j = html.index(a) + len(a), html.index(b)
    html = html[:i] + js + html[j:]
    open(p, 'w', encoding='utf-8').write(html)
    print('已寫入 app.html，', sum(len(g['rows']) for g in groups_out), '列')


if __name__ == '__main__':
    main()
