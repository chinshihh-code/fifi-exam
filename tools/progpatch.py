# 2026-12-18：常見考法、重點卡清單（含必考等級分組）顯示完成比例；點常見考法時可選「只做未做的／只做上次錯的／整組重做」。
# 四科頁面，可重複執行（需先跑過 paperpatch.py：用到 paperSplit、.pdone）。
import re, sys
JS = r'''
/*PROG-JS*/
// 完成比例（% 以總題數計）
function progHTML(st){ if (!st.tried) return `<span class="muted">未做・${st.total} 題</span>`; if (st.tried === st.total && st.right === st.total) return `<span class="pdone">✅ ${st.total} / ${st.total} 全對</span>`; return `已做 ${st.tried} / ${st.total}・答對 ${st.right}（${st.pct}%）`; }
function progBar(st){ return st.tried && !(st.tried === st.total && st.right === st.total) ? `<span class="bar" style="display:block"><i style="width:${Math.round(st.tried / st.total * 100)}%"></i></span>` : ''; }
// 有做過的組：先選要做哪些題
function pickRun(list, name){
  const sp = paperSplit(list);
  if (sp.todo.length === list.length) return startQuiz(list, name);
  window._PR = { list, name, sp };
  const b = (m, t, n) => n ? `<button class="btn ${m === 'all' ? 'btn-line' : 'btn-primary'} btn-block mt2" onclick="prGo('${m}')">${t}${m === 'all' ? '' : `（${n} 題）`}</button>` : '';
  const el = document.createElement('div'); el.id = 'prun'; el.className = 'prun';
  el.onclick = e => { if (e.target === el) el.remove(); };
  el.innerHTML = `<div class="prbox"><div class="h2">${esc(name)}</div>
    <div class="pcnt"><span class="pvm no">未做 ${sp.todo.length}</span><span class="pvm bad">✘ 上次錯 ${sp.bad.length}</span><span class="pvm ok">✔ 上次對 ${sp.ok.length}</span></div>
    ${b('todo', '✏️ 只做未做的', sp.todo.length)}${b('bad', '✏️ 只做上次錯的', sp.bad.length)}${b('all', `整組重做（${list.length} 題）`, list.length)}
    <button class="btn btn-soft btn-block mt2" onclick="document.getElementById('prun').remove()">取消</button></div>`;
  const old = document.getElementById('prun'); if (old) old.remove();
  document.body.appendChild(el);
}
function prGo(m){ const p = window._PR; const el = document.getElementById('prun'); if (el) el.remove(); if (!p) return;
  if (m === 'all') startQuiz(p.list, p.name); else startQuiz(p.sp[m], p.name + (m === 'todo' ? '・未做的' : '・上次錯的')); }
/*PROG-JS-END*/
'''
CSS = '''/*PROG-CSS*/
.prun{position:fixed;inset:0;background:rgba(60,50,40,.35);display:flex;align-items:center;justify-content:center;z-index:300;padding:1rem}
.prbox{background:var(--card,#fffdf9);border-radius:20px;padding:1.2rem;width:min(420px,100%);box-shadow:0 10px 30px rgba(0,0,0,.15)}
.clbtn .bar{max-width:14rem}.cpt .bar{max-width:14rem}
/*PROG-CSS-END*/
'''
for subj in (sys.argv[1:] or ['math', 'science', 'social', 'chinese']):
    p = f'{subj}/app.html'; s = open(p, encoding='utf-8').read()
    for a, b in [('\n/*PROG-JS*/', '/*PROG-JS-END*/'), ('/*PROG-CSS*/', '/*PROG-CSS-END*/')]:
        s = re.sub(re.escape(a) + r'.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)
    assert 'function paperSplit' in s, subj
    i = s.index('function startCluster('); s = s[:i] + JS.lstrip('\n') + s[i:]
    i = s.index('</style>'); s = s[:i] + CSS + s[i:]
    # 常見考法按鈕
    old = """<span>${esc(k.t)}</span><b class="muted">${statTxt(qStat(k.ids.map(id => Q_BY_ID[id]).filter(Boolean))).replace(/^已做 \\d+ \\/ /, '').replace(/・答對.*/, '')} ›</b>"""
    new = """${(st => `<span style="flex:1">${esc(k.t)}${progBar(st)}</span><b class="muted small" style="font-weight:600;text-align:right">${progHTML(st)} ›</b>`)(qStat(k.ids.map(id => Q_BY_ID[id]).filter(Boolean)))}"""
    if old in s: s = s.replace(old, new)
    assert new in s, (subj, 'cluster')
    # 點常見考法 → 選擇
    s = re.sub(r"(function startCluster\(cid, i\)\{\n.*?\n)  startQuiz\((k\.ids\.map\(id => Q_BY_ID\[id\]\)\.filter\(Boolean\)), ", r"\1  pickRun(\2, ", s, count=1, flags=re.S)
    assert re.search(r"function startCluster\(cid, i\)\{\n.*?\n  pickRun\(", s, flags=re.S), (subj, 'start')
    # 重點卡清單
    old = """<span class="muted small" style="text-align:right">${c.n} 題${s.tried ? `<br>已做 ${s.tried}・對 ${s.right}（${s.pct}%）` : ''}</span>"""
    new = """<span class="muted small" style="text-align:right">${progHTML(s)}</span>"""
    if old in s: s = s.replace(old, new)
    assert new in s, (subj, 'cpt')
    s = s.replace("""${esc(c.name)} ${mDot(cKey(u, c))}</span>\n    <span class="muted small" style="text-align:right">${progHTML(s)}""",
                  """${esc(c.name)} ${mDot(cKey(u, c))}${progBar(s)}</span>\n    <span class="muted small" style="text-align:right">${progHTML(s)}""")
    # 必考等級分組標題
    old = """`${L['常考'] - 1} 題以下`}</span>\n"""
    new = """`${L['常考'] - 1} 題以下`}・${progHTML(qStat(cs.flatMap(c => u.questions.filter(q => q.c === c.id && inCard(q)))))}</span>\n"""
    if old in s: s = s.replace(old, new)
    assert new in s, (subj, 'lvhead')
    open(p, 'w', encoding='utf-8').write(s); print(subj, 'ok')
