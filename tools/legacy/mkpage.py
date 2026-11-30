s=open('science/index.html').read()
rep=[('<title>理化段考複習</title>','<title>國文段考複習</title>'),
('<div class="ttl serif" id="ttl">理化段考複習</div>','<div class="ttl serif" id="ttl">國文段考複習</div>'),
('<script src="data/phy-ch3.js"></script>\n<script src="data/phy-ch4.js"></script>','<script src="data/chi-l4.js"></script>'),
('window.SCI_DATA','window.CHI_DATA'),
("setTitle('理化段考複習')","setTitle('國文段考複習')"),
('// 節次（依翰林自然自修(3) 各章「課程架構」；資料檔的 secs 優先）','// 節次（國文以資料檔的 secs 分類）'),
]
for a,b in rep:
    assert a in s,a; s=s.replace(a,b)
s=s.replace('SCI_','CHI_')
css=open('/home/claude/build/vcss.css').read()
s=s.replace('</style>',css+'</style>',1)
old="""      <div>${F('說明', '說明')}${F('關鍵名詞', '關鍵名詞')}${F('因果／影響', '因果／影響')}
      ${cd['標示'] ? `<div class="field"><div class="lb">自修／講義標示</div><div class="vl small muted">${cd['標示']}</div></div>` : ''}</div>"""
new="""      <div><div class="vrt">${F('說明', '說明')}${F('關鍵名詞', '關鍵名詞')}${F('因果／影響', '因果／影響')}</div>
      <div class="vhint">直式：由右往左讀</div>
      ${cd['出處'] ? `<div class="field"><div class="lb">出處</div><div class="vl small muted">${cd['出處']}</div></div>` : ''}
      ${cd['標示'] ? `<div class="field"><div class="lb">自修／講義標示</div><div class="vl small muted">${cd['標示']}</div></div>` : ''}</div>"""
assert old in s; s=s.replace(old,new)
fit='''function fitV(){   // 直式區塊自動調整高度：不用左右滑，往下捲就能讀完
  document.querySelectorAll('.vrt').forEach(el => {
    const em = parseFloat(getComputedStyle(el).fontSize) || 18;
    let lo = Math.round(em * 9), hi = 9000;
    const fits = h => { el.style.height = h + 'px'; return el.scrollWidth <= el.clientWidth + 1; };
    if (fits(lo)) return;
    while (hi - lo > 6){ const m = (lo + hi) >> 1; if (fits(m)) hi = m; else lo = m; }
    el.style.height = hi + 'px';
  });
}
function setupInk(){
  fitV();'''
assert s.count('function setupInk(){')==1; s=s.replace('function setupInk(){',fit,1)
open('chinese/index.html','w').write(s)
print('ok')

# ---------- 複選題支援 ----------
s=open('chinese/index.html').read()
R2=[
("  const ok = answered && picked === q.a;",
 "  const ok = answered && sameAns(picked, q.a);\n  const multi = Array.isArray(q.a);\n  const sel = (z.sel = z.sel || {})[z.i] || [];"),
("        if (answered){ if (k === q.a) cls = 'ok'; else if (k === picked) cls = 'bad'; else cls = 'dim'; }\n        return `<button class=\"opt ${cls}\" ${answered ? 'disabled style=\"opacity:1\"' : ''} onclick=\"pick(${k})\"><span class=\"k\">${'ABCD'[k]}</span><span>${esc(t)}</span></button>`;",
 "        if (answered){ if (isAns(q, k)) cls = 'ok'; else if (isAns({ a: picked }, k)) cls = 'bad'; else cls = 'dim'; }\n        else if (multi && sel.includes(k)) cls = 'sel';\n        return `<button class=\"opt ${cls}\" ${answered ? 'disabled style=\"opacity:1\"' : ''} onclick=\"${multi ? `toggleSel(${k})` : `pick(${k})`}\"><span class=\"k\">${'ABCDE'[k]}</span><span>${esc(t)}</span></button>`;"),
("        <div class=\"vd\">${ok ? '答對了！' : `答錯了，正確答案是 (${'ABCD'[q.a]})`}</div>",
 "        <div class=\"vd\">${ok ? '答對了！' : `答錯了，正確答案是 ${ansTxt(q)}`}</div>"),
("  const ok = k === q.a;\n  const s = STAT[q.id]", "  const ok = sameAns(k, q.a);\n  const s = STAT[q.id]"),
]
for a,b in R2:
    assert a in s, a[:60]; s=s.replace(a,b)
# 選項後面加「送出答案」按鈕（複選題）
a="      }).join('')}</div>\n      ${answered ? `<div class=\"expl"
assert s.count(a)==1
s=s.replace(a,"      }).join('')}</div>\n      ${multi && !answered ? `<div class=\"row mt2\"><span class=\"chip chip-chk\">多選題，可以選好幾個</span><span style=\"flex:1\"></span><button class=\"btn btn-primary btn-sm\" ${sel.length ? '' : 'disabled'} onclick=\"pick(ST.quiz.sel[ST.quiz.i].slice().sort())\">送出答案</button></div>` : ''}\n      ${answered ? `<div class=\"expl",1)
s=s.replace("'ABCD'[k]","'ABCDE'[k]").replace("k === q.a ?","isAns(q, k) ?").replace("(${'ABCD'[q.a]})","${ansTxt(q)}")
helpers='''const isAns = (q, k) => Array.isArray(q.a) ? q.a.includes(k) : k === q.a;
const sameAns = (x, y) => Array.isArray(y) ? (Array.isArray(x) && x.length === y.length && y.every(v => x.includes(v))) : x === y;
const ansTxt = q => (Array.isArray(q.a) ? q.a : [q.a]).map(k => '(' + 'ABCDE'[k] + ')').join('');
function toggleSel(k){ const z = ST.quiz; z.sel = z.sel || {}; const a = z.sel[z.i] = z.sel[z.i] || []; const j = a.indexOf(k); j < 0 ? a.push(k) : a.splice(j, 1); const y = window.scrollY; renderQuiz(); window.scrollTo(0, y); }
function showHint(){'''
assert s.count('function showHint(){')==1; s=s.replace('function showHint(){',helpers,1)
s=s.replace('.opt.dim{opacity:.55}','.opt.dim{opacity:.55}\n.opt.sel{border-color:var(--plum);background:var(--plum-soft)}.opt.sel .k{background:var(--plum);color:#fff}')
assert "'ABCD'[" not in s
s=s.replace('<script src="data/chi-l4.js"></script>','<script src="data/chi-l4.js"></script>\n<script src="data/chi-l6.js"></script>\n<script src="data/chi-g2.js"></script>')
open('chinese/index.html','w').write(s); print('multi ok')
