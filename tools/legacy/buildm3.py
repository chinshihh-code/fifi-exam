import json, re, html, collections, csv, io, os
B = '/home/claude/build/'
exec(open(B + 'annm3.py').read()); _ns = {}; exec(open(B + 'figs3.py').read(), _ns); F = _ns['G']
qs = {q['no']: q for q in json.load(open(B + 'qsm3.json'))}
DEL = {5, 14, 33, 45, 49}
assert set(A) | DEL == set(qs), sorted(set(qs) - set(A) - DEL)
R = open('/mnt/user-data/uploads/6daf487b-______.md').read()
OUTD = '/home/claude/fifi-exam/math/data/'; os.makedirs(OUTD, exist_ok=True)

CIT = r'(?:(?<=[）」\)])\s?|(?<![第為於積將以與點華])\s)\d+(?:-\d+)?(?:, ?\d+(?:-\d+)?)*(?=[。；，」）"／]|\s*$)'
def clean(s):
    s = s.replace('\\\\\\\\(', '\\(').replace('\\\\\\\\)', '\\)').replace('\\\\', '\\')
    s = re.sub(r'\\([=+\-><|_\[\]])', r'\1', s)
    s = re.sub(r'\s*\[\d+(?:, ?\d+)*\]', '', s)
    s = re.sub(CIT, '', s, flags=re.M).replace('核心重點 13', '核心重點')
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
    if '金安' in src: return 'ja8', '金安 A卷・第8次', 2
    if '翰林數學2上A卷 第8回' in src: return 'a8', '翰林 A卷・第8回（3-1）', 1
    return None, None, 0
cnt_in_paper = collections.Counter()
out = {'1': [], '2': []}
for no in sorted(qs):
    if no in DEL: continue
    q, an = qs[no], A[no]
    pk, pname, pord = paper(q['src'])
    if pk:
        src, st = pname.split('（')[0] + ' ' + q['lab'], '考卷'
    else:
        src, st = q['src'].replace('第 ', '第').replace(' 頁', '頁').replace('自修第', '自修 第').replace('講義第', '講義 第') + '・' + q['lab'], ('自修' if '自修' in q['src'] else '講義')
    text = q['q'].replace('如右圖，', '如圖，').replace('右圖', '下圖').replace('如右所示', '如下')
    if no == 2: text = text.replace('3x^2-5x-2', '3x^2+5x-2')
    fill = not q['o']
    if fill:
        a, opts = 1, []
    else:
        opts = q['o']; a = an['fa'] if an['fa'] is not None else 'ABCD'.index(q['a'].strip('()'))
    unit = '1' if an['c'] in ('n1', 'n2', 'n3', 'n4', 'n5', 'n6') else '2'
    out[unit].append(dict(id='m3-%d' % no, no=str(no), c=an['c'], t=an['t'], src=src, st=st, pk=pk, pname=pname, pord=pord, ctx='', fig='',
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
CON1 = [('n1', '因式、倍式與因式分解', '基礎', '觀念一：因式、倍式與因式分解的意義'), ('n2', '提公因式', '提公因式', '觀念二：提公因式法（單項與多項公因式）'),
        ('n3', '變號提公因式', '提公因式', '觀念三：變號法則在提公因式中的應用'), ('n4', '分組提公因式', '提公因式', '觀念四：分組提公因式法'),
        ('n5', '平方差公式', '乘法公式', '觀念五：利用平方差公式因式分解'), ('n6', '完全平方公式', '乘法公式', '觀念六：利用完全平方公式因式分解')]
CON2 = [('n7', '十字交乘（首項為 1）', '十字交乘', '觀念七：二次項係數為 1 的十字交乘法'), ('n8', '十字交乘（首項不為 1）', '十字交乘', '觀念八：二次項係數不為 1 的十字交乘法'),
        ('n9', '先提公因式或負號', '技巧', '觀念九：先提公因式或負號再十字交乘'), ('n10', '代換法', '技巧', '觀念十：代換法（變數變換）因式分解')]
c2 = concepts_of(out['1'], CON1, {'必考': 6, '常考': 3}); c3 = concepts_of(out['2'], CON2, {'必考': 8, '常考': 4})
for q in out['1'] + out['2']: del q['t']

cmp_rows = csv_rows('### 二、易混淆比較', '### 三、')
fig_rows = csv_rows('### 四、幾何圖表重點', '### 五、')
def box(lines): return '<div class="fbox">' + ''.join('<div class="fl">%s</div>' % l for l in lines) + '</div>'
CROSS = ('<div class="mfig" style="text-align:left"><div style="display:flex;gap:1.4rem;align-items:center;justify-content:center;flex-wrap:wrap">'
         '<svg viewBox="0 0 200 120" width="200" font-family="Times New Roman, serif" font-size="17" fill="#5b4a44"><text x="40" y="30" text-anchor="middle">3x</text><text x="140" y="30" text-anchor="middle">−1</text>'
         '<text x="40" y="95" text-anchor="middle">2x</text><text x="140" y="95" text-anchor="middle">+7</text><line x1="62" y1="35" x2="118" y2="85" stroke="#a8655a" stroke-width="1.6"/><line x1="62" y1="85" x2="118" y2="35" stroke="#a8655a" stroke-width="1.6"/></svg>'
         '<div style="line-height:2">$6x^2+19x-7$<br>交叉：$3x\\times7=21x$，$2x\\times(-1)=-2x$<br>相加：$21x-2x=19x$ ✔<br>答案：$(3x-1)(2x+7)$</div></div><div class="mcap">十字交乘：左直乘得首項、右直乘得常數、交叉相加得中間項</div></div>')
formula1 = ('<h3>因式與倍式</h3>' + box([r'$A=B\times C$ → $B$、$C$ 是 $A$ 的因式，$A$ 是 $B$、$C$ 的倍式',
             r'$B$ 是 $A$ 的因式 ⟺ $A\div B$ 餘式為 0', r'因式乘上非零常數仍是因式：$x+1$、$2x+2$、$\frac{1}{2}x+\frac{1}{2}$ 都是', '非零常數（如 4）是任何多項式的因式；多項式本身也是自己的因式']) +
            '<h3>提公因式</h3>' + box([r'$AC+BC=(A+B)C$', r'公因式可以是單項（$x$）或多項式（$x+1$）', '第一步永遠先提公因式（含係數的公因數）']) +
            '<h3>變號法則</h3>' + box([r'$b-a=-(a-b)$（奇數次方要提負號）', r'$(b-a)^2=(a-b)^2$（偶數次方不變號）', r'例：$1-2x=-(2x-1)$']) +
            '<h3>分組提公因式</h3>' + box([r'四項以上：兩兩分組，各組提公因式後再提一次', r'$a-bx+b-ax=(a+b)-x(a+b)=(a+b)(1-x)$']) +
            '<h3>乘法公式分解</h3>' + box([r'平方差：$A^2-B^2=(A+B)(A-B)$', r'和的平方：$A^2+2AB+B^2=(A+B)^2$', r'差的平方：$A^2-2AB+B^2=(A-B)^2$',
             '完全平方判斷：首平方、尾平方、中間＝首尾乘積的 2 倍', r'$A$、$B$ 可以是多項式：$(x+1)^2-12(x+1)+36=(x-5)^2$']))
flow1 = '<h3>因式分解決策流程</h3>' + box(['① 一提：先提公因式（首項是負的先提負號）', '② 二套：兩項看平方差；三項先看完全平方', '③ 三分組：四項以上兩兩分組', '④ 四交乘：一般二次三項式用十字交乘', '⑤ 檢查：括號內還能不能再分解、再提公因數'])
cmp1 = '<h3>易混淆比較</h3>' + tbl(cmp_rows[0], [r for r in cmp_rows[1:] if '十字' not in r[0]]) + '<h3>拼圖與面積</h3>' + tbl(fig_rows[0], [r for r in fig_rows[1:] if '十字' not in r[0]])
tips1 = '<h3>常見陷阱</h3>' + box([r'$x(x+7)+5$ 最後還有「＋5」，不是因式分解', '括號外的數要乘到括號內每一項：$3(x+2)-1=3x+5$', r'沒分解完全：$(2x-4)(x+4)$ 要再提出 2 → $2(x-2)(x+4)$',
       r'變號時忘記奇偶：$(2-x)^2=(x-2)^2$，但 $2-x=-(x-2)$', '正方形邊長要寫成正的：$|x-5|$'])
formula2 = ('<h3>十字交乘法</h3>' + box([r'首項為 1：$x^2+bx+c$，找 $p\times q=c$、$p+q=b$ → $(x+p)(x+q)$',
             r'首項不為 1：$ax^2+bx+c$，$a=pr$、$c=qs$，交叉 $ps+qr=b$ → $(px+q)(rx+s)$']) + CROSS +
            '<h3>正負號口訣</h3>' + box(['常數為正：兩數同號，跟一次項同號（一次項正 → 都正；一次項負 → 都負）', '常數為負：兩數一正一負，絕對值大的跟一次項同號']) +
            '<h3>先提再交乘</h3>' + box([r'有公因數先提：$2x^2+4x-16=2(x^2+2x-8)=2(x+4)(x-2)$', r'首項為負先提負號：$-3x^2+4x-1=-(3x^2-4x+1)=-(3x-1)(x-1)$']) +
            '<h3>代換法</h3>' + box([r'重複出現的整體設為 $A$：$(x+1)^2+9(x+1)+8$，令 $A=x+1$', r'$A^2+9A+8=(A+1)(A+8)$ → 代回 $(x+2)(x+9)$', '代回後要再檢查每個括號能不能繼續分解']))
flow2 = '<h3>十字交乘步驟</h3>' + box(['① 先提公因數、首項負號', '② 拆首項係數、拆常數項（注意正負號）', '③ 交叉相乘再相加，對中間項', '④ 對了就橫著寫成兩個括號；不對就換一組再試'])
cmp2 = '<h3>易混淆比較</h3>' + tbl(cmp_rows[0], [r for r in cmp_rows[1:] if '十字' in r[0]]) + '<h3>圖表重點</h3>' + tbl(fig_rows[0], fig_rows[1:])
tips2 = '<h3>常見陷阱</h3>' + box([r'$(x+a)(x+b)$ 問 $b$ 時，答案帶正負號：$x^2+4x-21=(x+7)(x-3)$ → $b=-3$', r'質數題：質數 $=1\times$ 自己，較小的因式要等於 1',
       '三角形面積別忘了 $\\frac{1}{2}$：高 $=\\frac{2\\times\\text{面積}}{\\text{底}}$', '代換法代回後要化簡，例如 $(x-2)+2=x$', '數值速算：把數字設成 $x$，分解後再代入'])
ex1 = [dict(id='formula', title='公式卡', html=formula1), dict(id='flow', title='解題流程', html=flow1), dict(id='compare', title='易混淆比較', html=cmp1), dict(id='tips', title='常見陷阱', html=tips1)]
ex2 = [dict(id='formula', title='公式卡', html=formula2), dict(id='flow', title='交乘步驟', html=flow2), dict(id='compare', title='易混淆與圖表', html=cmp2), dict(id='tips', title='常見陷阱', html=tips2)]
def write(fn, unit): open(OUTD + fn, 'w').write('(window.MATH_DATA = window.MATH_DATA || []).push(' + json.dumps(unit, ensure_ascii=False) + ');\n')
write('m3-1.js', dict(id='m3-1', subject='數學', chapter='3-1', title='提公因式與乘法公式', total=len(out['1']), levels={'必考': 6, '常考': 3},
      secs={'基礎': '因式與倍式', '提公因式': '提公因式・變號・分組', '乘法公式': '平方差・完全平方'}, mapname={}, concepts=c2, questions=out['1'], extras=ex1))
write('m3-2.js', dict(id='m3-2', subject='數學', chapter='3-2', title='十字交乘法', total=len(out['2']), levels={'必考': 8, '常考': 4},
      secs={'十字交乘': '首項為 1／不為 1', '技巧': '先提公因式・代換法'}, mapname={}, concepts=c3, questions=out['2'], extras=ex2))
print('3-1', len(out['1']), [(c['id'], c['n'], c['level']) for c in c2]); print('3-2', len(out['2']), [(c['id'], c['n'], c['level']) for c in c3])
for k in cards: print(k, '|', cards[k].get('出處'), '|', cards[k].get('標示'))
print(cmp_rows[0], len(cmp_rows), len(fig_rows))
