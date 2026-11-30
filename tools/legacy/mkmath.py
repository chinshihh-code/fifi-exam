s=open('science/index.html').read()
rep=[('<title>理化段考複習</title>','<title>數學段考複習</title>'),
('<div class="ttl serif" id="ttl">理化段考複習</div>','<div class="ttl serif" id="ttl">數學段考複習</div>'),
('<script src="data/phy-ch3.js"></script>\n<script src="data/phy-ch4.js"></script>','<script src="data/m2-2.js"></script>\n<script src="data/m2-3.js"></script>\n<script src="data/m3-1.js"></script>\n<script src="data/m3-2.js"></script>'),
('window.SCI_DATA','window.MATH_DATA'),("setTitle('理化段考複習')","setTitle('數學段考複習')"),
('// 節次（依翰林自然自修(3) 各章「課程架構」；資料檔的 secs 優先）','// 節次（數學以資料檔的 secs 分類）')]
for a,b in rep:
    assert a in s,a; s=s.replace(a,b)
s=s.replace('SCI_','MATH_')
s=s.replace('</head>','<link rel="stylesheet" href="katex/katex.min.css">\n<script src="katex/katex.min.js"></script>\n<script src="katex/auto-render.min.js"></script>\n</head>',1)
css='''/* ---------- 數學 ---------- */
.katex{font-size:1.08em}
.expl .katex{font-size:1.12em}
.qtext .katex,.opt .katex{font-size:1.12em}
.mfig{margin:.7rem 0;text-align:center;background:#fffdfb;border:1px solid var(--line-soft);border-radius:14px;padding:.6rem}
.mcap{font-size:.72rem;color:var(--muted);margin-top:.2rem}
.fbox{background:var(--paper,#fffdfb);border:1px solid var(--line-soft);border-radius:14px;padding:.4rem .9rem;margin:.4rem 0}
.fbox .fl{padding:.5rem 0;border-bottom:1px dashed var(--line-soft);line-height:1.9}.fbox .fl:last-child{border-bottom:0}
.fillbox{margin-top:.4rem}
.fillbox .tip{font-size:.85rem;color:var(--muted);margin-bottom:.6rem}
.fillans{background:var(--sage-soft,#e6efe8);border-radius:12px;padding:.8rem 1rem;margin:.5rem 0;font-size:1.05rem}
.fillans .lb{display:block;font-size:.75rem;color:var(--muted);margin-bottom:.2rem}
.selfjudge{display:flex;gap:.6rem;margin-top:.6rem}.selfjudge .btn{flex:1}
'''
s=s.replace('</style>',css+'</style>',1)
# 數學公式：每次畫面更新後渲染
js='''function renderMath(el){
  if (!window.renderMathInElement) return;
  try { renderMathInElement(el || document.getElementById('app'), { delimiters: [{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false},{left:'\\\\(',right:'\\\\)',display:false}], throwOnError: false }); } catch(e){}
}
let _mathBusy = false;
new MutationObserver(() => { if (_mathBusy) return; _mathBusy = true; renderMath(); setTimeout(() => { _mathBusy = false; }, 0); }).observe(document.getElementById('app'), { childList: true });
function fillBox(q, answered){
  const z = ST.quiz, rev = (z.rev || {})[z.i];
  if (answered) return `<div class="fillans"><span class="lb">答案</span>${q.ans}</div>`;
  if (!rev) return `<div class="fillbox"><div class="tip">✏️ 這是計算題：先在紙上或用「手寫畫記」算好，再看答案。</div><button class="btn btn-primary" style="width:100%" onclick="revealFill()">寫好了，看答案</button></div>`;
  return `<div class="fillbox"><div class="fillans"><span class="lb">答案</span>${q.ans}</div><div class="expl ok" style="margin-top:.5rem"><div class="vd">詳解</div><div>${fmtE(q.e)}</div></div>
    <div class="tip" style="margin-top:.7rem">對照答案，你算對了嗎？</div>
    <div class="selfjudge"><button class="btn btn-primary" onclick="pick(1)">⭕ 我算對了</button><button class="btn btn-line" onclick="pick(0)">❌ 我算錯了</button></div></div>`;
}
function revealFill(){ const z = ST.quiz; z.rev = z.rev || {}; z.rev[z.i] = true; const y = window.scrollY; renderQuiz(); window.scrollTo(0, y); }
function setupInk(){
  renderMath();'''
assert s.count('function setupInk(){')==1; s=s.replace('function setupInk(){',js,1)
# 作答畫面：填充題
a="      </div><div class=\"qright\">\n      <div>${q.o.map((t, k) => {"
assert a in s; s=s.replace(a,"      </div><div class=\"qright\">\n      ${q.fill ? fillBox(q, answered) : ''}\n      <div>${q.o.map((t, k) => {")
a="        <div class=\"vd\">${ok ? '答對了！' : `答錯了，正確答案是 (${'ABCD'[q.a]})`}</div>"
assert a in s; s=s.replace(a,"        <div class=\"vd\">${q.fill ? (ok ? '算對了！' : '記得把算錯的地方訂正一次') : (ok ? '答對了！' : `答錯了，正確答案是 (${'ABCD'[q.a]})`)}</div>")
# 錯題本／檢視／回報畫面
a="(${'ABCD'[k]}) ${esc(t)}</div>`).join('')}</div>"
assert s.count(a)==2; s=s.replace(a,"(${'ABCD'[k]}) ${esc(t)}</div>`).join('')}${q.fill ? `<div>答案：${q.ans}</div>` : ''}</div>")
a="<span class=\"k\">${'ABCD'[k]}</span><span>${esc(t)}</span></div>`).join('')}</div>\n      ${show ? `<div class=\"expl ok\"><div class=\"vd\">正確答案 (${'ABCD'[q.a]})</div>"
assert a in s; s=s.replace(a,"<span class=\"k\">${'ABCD'[k]}</span><span>${esc(t)}</span></div>`).join('')}</div>\n      ${show ? `<div class=\"expl ok\"><div class=\"vd\">${q.fill ? `答案：${q.ans}` : `正確答案 (${'ABCD'[q.a]})`}</div>")
open('math/index.html','w').write(s); print('ok')

# ---------- 重點題精選 ----------
s=open('math/index.html').read()
a="""      <button class="tile" onclick="startQuiz(pickRep('${u.id}'),'必考精選')"><span class="ico">⭐</span><b>必考精選</b><span class="muted small">${repN} 題代表題，考前衝刺</span></button>"""
assert a in s
s=s.replace(a,"""      <button class="tile" onclick="startQuiz(focusList('${u.id}'),'重點題精選')"><span class="ico">⭐</span><b>重點題精選</b><span class="muted small">${repN} 題・${statTxt(qStat(qs.filter(q => q.rep))).replace('已做 ', '')}</span></button>""")
s=s.replace("function bossList(uid){","function focusList(uid){ const u = unitOf(uid); return u.focus ? u.focus.map(id => Q_BY_ID[id]).filter(Boolean) : pickRep(uid); }\nfunction bossList(uid){",1)
s=s.replace(".chip-chk{",".chip-ls{background:#efe6f3;color:#6d4a7d}\n.chip-chk{",1)
a="""${q.st === '仿題' ? '<span class="chip chip-mock">仿題</span>' : `<span class="chip chip-src">${esc(q.src)}</span>`}"""
assert a in s
s=s.replace(a,"""${q.st === '仿題' ? '<span class="chip chip-mock">仿題</span>' : `<span class="chip ${q.st === '良師' ? 'chip-ls' : 'chip-src'}">${esc(q.src)}</span>`}${q.rep ? '<span class="chip lv-必考">⭐ 重點題</span>' : ''}""")
open('math/index.html','w').write(s); print('focus ok')
