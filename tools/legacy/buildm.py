import json, re, html, collections, csv, io, os
B = '/home/claude/build/'
exec(open(B + 'annm.py').read()); _ns = {}; exec(open(B + 'figs.py').read(), _ns); F = _ns['F']
qs = {q['no']: q for q in json.load(open(B + 'qsm.json'))}
DEL = {12, 45, 52}
assert set(A) | DEL == set(qs), sorted(set(qs) - set(A) - DEL)
R = open('/mnt/user-data/uploads/70088450-_______.md').read()
OUTD = '/home/claude/fifi-exam/math/data/'; os.makedirs(OUTD, exist_ok=True)

CIT = r'(?:(?<=[）」\)])\s?|(?<![第為於積將以與點])\s)\d+(?:-\d+)?(?:, ?\d+(?:-\d+)?)*(?=[。；，」）"／]|\s*$)'
def clean(s):
    s = s.replace('\\\\\\\\(', '\\(').replace('\\\\\\\\)', '\\)').replace('\\\\', '\\')
    s = re.sub(r'\\([=+\-><|_\[\]])', r'\1', s)
    s = re.sub(r'\s*\[\d+(?:, ?\d+)*\]', '', s)
    s = re.sub(CIT, '', s, flags=re.M)
    return s.strip()
def md(s): return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(clean(s), quote=False))
def tbl(head, rows):
    return '<div class="tbl"><table><thead><tr>' + ''.join('<th>%s</th>' % h for h in head) + '</tr></thead><tbody>' + \
        ''.join('<tr>' + ''.join('<td>%s</td>' % c for c in r) + '</tr>' for r in rows) + '</tbody></table></div>'
def csv_rows(title, stop):
    sec = R.split(title, 1)[1].split(stop, 1)[0]
    lines = [l.strip() for l in sec.strip().split('\n') if ',' in l]
    return [[md(c) for c in r] for r in csv.reader(io.StringIO('\n'.join(lines)))]

cards = {}
for blk in re.split(r'\n### ', R.split('### 二、')[0])[1:]:
    title, body = blk.split('\n', 1); d = {}
    for k in ('說明', '關鍵名詞', '因果／影響', '出處', '標示'):
        mm = re.search(r'\* \*\*' + k + r'\*\*：(.*?)(?=\n\* \*\*|\Z)', body, re.S)
        if mm: d[k] = md(mm.group(1).strip())
    cards[title.strip()] = d

def paper(src):
    if 'C卷 第6回' in src: return 'c6', '翰林 C卷・第6回（2-2）', 1
    if 'B卷 第10回' in src: return 'b10', '翰林 B卷・第10回（2-2～3-2 複習）', 2
    if 'C卷 第7回' in src: return 'c7', '翰林 C卷・第7回（2-3）', 3
    return None, None, 0
cnt_in_paper = collections.Counter()
out = {'2': [], '3': []}
for no in sorted(qs):
    if no in DEL: continue
    q, an = qs[no], A[no]
    pk, pname, pord = paper(q['src'])
    if pk:
        cnt_in_paper[pk] += 1; src, st = pname.split('（')[0] + ' 第 %d 題' % cnt_in_paper[pk], '考卷'
    else:
        src, st = q['src'].replace('第 ', '第').replace(' 頁', '頁').replace('自修第', '自修 第').replace('講義第', '講義 第'), ('自修' if '自修' in q['src'] else '講義')
    text = q['q'].replace('如右圖，', '如圖，').replace('右圖', '下圖')
    fill = not q['o']
    if fill:
        a, opts = 1, []
    else:
        opts = q['o']; a = an['fa'] if an['fa'] is not None else 'ABCD'.index(q['a'].strip('()'))
    unit = '2' if an['c'] in ('m1', 'm2', 'm3', 'm4', 'm5', 'm6') else '3'
    out[unit].append(dict(id='m2-%d' % no, no=str(no), c=an['c'], t=an['t'], src=src, st=st, pk=pk, pname=pname, pord=pord, ctx='', fig='',
        q=text, o=opts, a=a, e=an['e'].replace('\\frac', '\\dfrac'), h=[], rep=bool(an['rep']), img='', imgnote='', fh=F.get(no, ''), maps=[], chk='', orig=q['a'],
        fill=fill, ans=(an['ans'] or q['a']) if fill else ''))

MINE_EXTRA = {}
def concepts_of(qlist, CON, LEV):
    cnt = collections.Counter(q['c'] for q in qlist); res = []
    for cid, name, sec, key in CON:
        card = dict(cards[key]); n = cnt[cid]
        lvl = '必考' if n >= LEV['必考'] else '常考' if n >= LEV['常考'] else '一般'
        cl = collections.OrderedDict()
        for q in qlist:
            if q['c'] == cid: cl.setdefault(q['t'], []).append(q['id'])
        res.append(dict(id=cid, name=name, n=n, level=lvl, sec=sec, card=card, imgs=[],
            clusters=[dict(t=k, n=len(v), ids=v) for k, v in sorted(cl.items(), key=lambda x: -len(x[1]))]))
    res.sort(key=lambda c: -c['n']); return res
CON2 = [('m1', '根式的表示與簡記', '基礎', '觀念一：根式的表示與簡記'), ('m2', '根式的乘除', '運算', '觀念二：根式的乘除法運算'),
        ('m3', '最簡根式', '基礎', '觀念三：最簡根式與根式化簡'), ('m4', '有理化分母', '運算', '觀念四：有理化分母'),
        ('m5', '同類方根與加減', '運算', '觀念五：同類方根與根式加減'), ('m6', '根式大小與估算', '應用', '觀念六：根式大小比較')]
CON3 = [('m7', '畢氏定理', '定理', '觀念七：畢氏定理（勾股定理）'), ('m8', '三邊向外作圖形的面積', '定理', '觀念八：畢氏定理的幾何面積與外接圖形延伸'),
        ('m9', '斜邊上的高', '應用', '觀念九：直角三角形斜邊上的高'), ('m10', '坐標平面兩點距離', '應用', '觀念十：平面坐標系兩點距離公式')]
c2 = concepts_of(out['2'], CON2, {'必考': 8, '常考': 4}); c3 = concepts_of(out['3'], CON3, {'必考': 8, '常考': 3})
for q in out['2'] + out['3']: del q['t']

cmp_rows = csv_rows('### 二、易混淆比較', '### 三、')
fig_rows = csv_rows('### 四、幾何圖表重點', '### 五、')
fig_rows = [r if len(r) == 3 else [r[0], r[1], '觀察過兩點作的水平線與鉛垂線，水平股長為 \\(|x_1-x_2|\\)，鉛垂股長為 \\(|y_1-y_2|\\)，斜邊就是兩點的直線距離。'] for r in fig_rows]
def box(lines): return '<div class="fbox">' + ''.join('<div class="fl">%s</div>' % l for l in lines) + '</div>'
formula2 = ('<h3>乘除法則</h3>' + box([r'$\sqrt{a}\times\sqrt{b}=\sqrt{ab}$　（$a,b\ge0$）', r'$\sqrt{a}\div\sqrt{b}=\sqrt{\frac{a}{b}}$　（$a\ge0,\ b>0$）', r'$a\times b\sqrt{n}=ab\sqrt{n}$', r'$\sqrt{a^2b}=a\sqrt{b}$　（$a\ge0$）']) +
            '<h3>最簡根式三不準</h3>' + box(['根號內不留平方因數：$\\sqrt{12}\\to2\\sqrt{3}$', '根號內不留分數或小數：$\\sqrt{\\frac{1}{3}}\\to\\frac{\\sqrt{3}}{3}$', '分母不留根號：$\\frac{1}{\\sqrt{2}}\\to\\frac{\\sqrt{2}}{2}$']) +
            '<h3>有理化分母</h3>' + box([r'單項：$\frac{b}{\sqrt{a}}=\frac{b\sqrt{a}}{a}$', r'雙項：$\frac{c}{\sqrt{a}+\sqrt{b}}=\frac{c(\sqrt{a}-\sqrt{b})}{a-b}$', r'平方差：$(x+y)(x-y)=x^2-y^2$']) +
            '<h3>乘法公式</h3>' + box([r'$(a+b)^2=a^2+2ab+b^2$', r'$(a-b)^2=a^2-2ab+b^2$', r'$(\sqrt{a}+\sqrt{b})(\sqrt{a}-\sqrt{b})=a-b$']) +
            '<h3>同類方根</h3>' + box([r'化最簡後根號內相同才能合併：$6\sqrt{3}-4\sqrt{3}=2\sqrt{3}$', r'$\sqrt{2}+\sqrt{3}\ne\sqrt{5}$']) +
            '<h3>估算與比大小</h3>' + box([r'$a>b>0 \iff \sqrt{a}>\sqrt{b}$', r'係數放回根號內再比：$8\sqrt{5}=\sqrt{320}$', r'常用：$\sqrt{2}\fallingdotseq1.414$、$\sqrt{3}\fallingdotseq1.732$、$\sqrt{5}\fallingdotseq2.236$、$\sqrt{7}\fallingdotseq2.646$']))
flow2 = '<h3>根式四則運算四步驟</h3>' + box(['① 化最簡根式（質因數分解，提出平方數）', '② 先乘除，用分配律、乘法公式展開', '③ 分母有理化（單項乘根號；雙項乘共軛式）', '④ 合併同類方根'])
cmp2 = '<h3>易混淆比較</h3>' + tbl(cmp_rows[0], [r for r in cmp_rows[1:] if '直角' not in r[0] and '畢氏' not in r[0]])
tips2 = '<h3>常見錯誤</h3>' + box([r'$\sqrt{2}+\sqrt{3}=\sqrt{5}$ ✘（不能把根號內相加）', r'$4\sqrt{3}\times2\sqrt{3}=8\sqrt{3}$ ✘（應為 $8\times3=24$）', r'$\sqrt{2}\times\sqrt{5}=2\sqrt{5}$ ✘（應為 $\sqrt{10}$）', '減號後面的括號打開要變號', '答案一定要化成最簡根式'])
formula3 = ('<h3>畢氏定理</h3>' + box([r'兩股 $a$、$b$，斜邊 $c$：$a^2+b^2=c^2$', r'求斜邊：$c=\sqrt{a^2+b^2}$', r'求股：$a=\sqrt{c^2-b^2}$', '逆定理：三邊滿足 $a^2+b^2=c^2$，就是直角三角形']) +
            '<h3>斜邊上的高</h3>' + box([r'$h=\frac{ab}{c}$（兩股相乘除以斜邊）', '由面積 $\\frac{1}{2}ab=\\frac{1}{2}ch$ 推得']) +
            '<h3>兩點距離</h3>' + box([r'$\overline{AB}=\sqrt{(x_1-x_2)^2+(y_1-y_2)^2}$', r'同一條水平線：$|x_1-x_2|$；同一條鉛垂線：$|y_1-y_2|$']) +
            '<h3>三邊向外作圖形</h3>' + box(['兩股上的正方形面積和＝斜邊上的正方形面積', '半圓、正三角形等相似圖形也一樣：甲＋乙＝丙（丙在斜邊）']) +
            '<h3>常見整數邊長</h3>' + box(['3-4-5（6-8-10、9-12-15）', '5-12-13（10-24-26）', '7-24-25、8-15-17', '9-40-41、20-21-29']))
flow3 = '<h3>畢氏定理解題四步驟</h3>' + box(['① 畫圖，標出直角，分清楚兩股和斜邊', '② 列式：求斜邊 $c=\\sqrt{a^2+b^2}$；求股 $a=\\sqrt{c^2-b^2}$', '③ 延伸：斜邊上的高 $h=\\frac{ab}{c}$', '④ 檢查：邊長要正數，斜邊要最長'])
cmp3 = '<h3>易混淆比較</h3>' + tbl(cmp_rows[0], [r for r in cmp_rows[1:] if '直角' in r[0] or '畢氏' in r[0]]) + '<h3>幾何圖表重點</h3>' + tbl(fig_rows[0], fig_rows[1:])
tips3 = '<h3>易錯陷阱</h3>' + box(['題目沒說哪一邊是斜邊時，可能有兩個答案：3、4 → 斜邊 5 或另一股 $\\sqrt{7}$', '給「兩股 5、13」時斜邊是 $\\sqrt{194}$，不要反射寫 12', '吸管從杯蓋「中央」插到底部邊緣，水平距離用半徑', '摺疊題：摺過去的線段長度不變', '矩形內一點 $P$：$\\overline{PA}^2+\\overline{PC}^2=\\overline{PB}^2+\\overline{PD}^2$'])
ex2 = [dict(id='formula', title='公式卡', html=formula2), dict(id='flow', title='運算步驟', html=flow2), dict(id='compare', title='易混淆比較', html=cmp2), dict(id='tips', title='常見錯誤', html=tips2)]
ex3 = [dict(id='formula', title='公式卡', html=formula3), dict(id='flow', title='解題步驟', html=flow3), dict(id='compare', title='易混淆與圖表', html=cmp3), dict(id='tips', title='易錯陷阱', html=tips3)]
def write(fn, unit): open(OUTD + fn, 'w').write('(window.MATH_DATA = window.MATH_DATA || []).push(' + json.dumps(unit, ensure_ascii=False) + ');\n')
write('m2-2.js', dict(id='m2-2', subject='數學', chapter='2-2', title='根式的運算', total=len(out['2']), levels={'必考': 8, '常考': 4},
      secs={'基礎': '根式與最簡根式', '運算': '乘除・有理化・加減', '應用': '估算與比大小'}, mapname={}, concepts=c2, questions=out['2'], extras=ex2))
write('m2-3.js', dict(id='m2-3', subject='數學', chapter='2-3', title='畢氏定理', total=len(out['3']), levels={'必考': 8, '常考': 3},
      secs={'定理': '畢氏定理與面積', '應用': '斜邊上的高・兩點距離'}, mapname={}, concepts=c3, questions=out['3'], extras=ex3))
print('2-2', len(out['2']), [(c['id'], c['n'], c['level']) for c in c2]); print('2-3', len(out['3']), [(c['id'], c['n'], c['level']) for c in c3])
print(cards['觀念三：最簡根式與根式化簡']['說明']); print(cards['觀念一：根式的表示與簡記']['出處'], cards['觀念一：根式的表示與簡記']['標示'])
print(cmp_rows[1]); print(fig_rows[3])
