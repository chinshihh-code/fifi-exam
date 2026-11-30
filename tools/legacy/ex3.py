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
