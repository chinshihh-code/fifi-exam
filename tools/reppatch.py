"""代表題／陷阱題、觀念自我檢查、分步做（數學、理化頁一起改，可重複執行）。2026-12-14

資料由 mkunit.py 從 tools/units/<科>/plus/<單元>.py 產生：
  concept.reps = [{t 考法, id 代表題, trap 陷阱題}]、concept.chk = [{q, a}]、question.steps = [{t, a}]、question.trap
  代表題＋陷阱題就是 rep（＝必考精選），所以首頁「⭐ 必考精選」＝整章代表題的集合。
頁面：
  重點卡：「🎯 代表題」（每種考法一列：代表題、⚠ 陷阱題、上次對錯；點一列只練那兩題，下方按鈕練整張卡的代表題）
          「🧠 觀念自我檢查」（先用自己的話說，再打開參考答案）
  作答：題目上的標籤改成「⭐ 代表題」「⚠ 陷阱題」；有 steps 的題目多「🪜 分步做」（一步一步寫、看答案），作答後可展開「分步解法」
用法：python3 tools/reppatch.py
"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

JS = r"""/*REP-JS*/
function qStatMark(id){ const l = lastOk(id); return l == null ? '<span class="rs no">未做</span>' : l ? '<span class="rs ok">✔ 上次對</span>' : '<span class="rs bad">✘ 上次錯</span>'; }
function repCardHTML(u, c){
  const rs = c.reps || []; if (!rs.length) return '';
  const n = rs.reduce((s, r) => s + 1 + (r.trap ? 1 : 0), 0);
  const line = (id, lb) => { const q = Q_BY_ID[id]; return q ? `<div class="repq"><span class="chip ${lb === '⚠ 陷阱' ? 'chip-trap' : 'chip-rep'}">${lb}</span> ${qStatMark(id)} <span class="rept">${esc(q.q.replace(/<[^>]+>/g, ""))}</span></div>` : ''; };
  return `<div class="card mt"><div class="h2">🎯 代表題</div>
    <div class="muted small">每種考法 1 題代表題：會做這題，同一種考法的題目大多都會做。⚠ 是這種考法最容易錯的陷阱題。先把這幾題做到熟。</div>
    <div class="mt2">${rs.map((r, i) => `<button class="clbtn repbtn" onclick="startReps('${c.id}',${i})"><span style="flex:1;min-width:0"><b>${i + 1}. ${esc(r.t)}</b>${line(r.id, '⭐ 代表')}${r.trap ? line(r.trap, '⚠ 陷阱') : ''}</span><b class="muted">›</b></button>`).join('')}</div>
    <button class="btn btn-primary btn-block mt2" onclick="startReps('${c.id}')">練這張卡的代表題（${n} 題）</button></div>`;
}
function startReps(cid, i){
  const u = unitOf(ST.unit), c = u.concepts.find(x => x.id === cid), rs = i == null ? c.reps : [c.reps[i]];
  startQuiz(rs.flatMap(r => [r.id, r.trap]).filter(Boolean).map(id => Q_BY_ID[id]).filter(Boolean), c.name.replace(/（.*?）/g, '').split('：').pop() + '・' + (i == null ? '代表題' : rs[0].t));
}
function chkCardHTML(c){
  if (!(c.chk || []).length) return '';
  return `<div class="card mt"><div class="h2">🧠 觀念自我檢查</div>
    <div class="muted small">先用自己的話說說看（可以說給爸媽聽），說完再打開參考答案對照。說得出「為什麼」，才是真的懂。</div>
    ${c.chk.map((x, i) => `<details class="chk"><summary><b>${i + 1}.</b> ${x.q}</summary><div class="chka"><span class="lb">參考答案</span>${x.a}</div></details>`).join('')}</div>`;
}
function repChip(q){ return q.trap ? '<span class="chip chip-trap">⚠ 陷阱題</span>' : q.rep ? '<span class="chip lv-必考">⭐ 代表題</span>' : ''; }
function stepsBox(q, answered){
  const st = q.steps || []; if (!st.length) return '';
  const z = ST.quiz, n = st.length;
  if (answered) return `<details class="steps"><summary>🪜 分步解法（${n} 步）</summary>${st.map((s, j) => `<div class="stp"><b>第 ${j + 1} 步</b>　${s.t}<div class="stpa">${s.a}</div></div>`).join('')}</details>`;
  const k = (z.stp || {})[z.i];
  if (k == null) return `<div class="steps"><button class="btn btn-soft btn-sm" onclick="stepGo()">🪜 分步做（${n} 步）</button><span class="muted small">　不知道從哪裡下手，就一步一步來</span></div>`;
  const shown = st.slice(0, Math.min(k + 1, n));
  return `<div class="steps on">${shown.map((s, j) => `<div class="stp"><b>第 ${j + 1} 步</b>　${s.t}${j < k ? `<div class="stpa">${s.a}</div>` : ''}</div>`).join('')}
    ${k < n ? `<button class="btn btn-primary btn-sm" onclick="stepGo()">✏️ 這一步寫好了，看結果</button>` : `<div class="muted small mt2">步驟都對完了，${q.fill ? '按「寫好了，看答案」' : '選出答案'}吧！</div>`}</div>`;
}
function stepGo(){ const z = ST.quiz; z.stp = z.stp || {}; z.stp[z.i] = z.stp[z.i] == null ? 0 : z.stp[z.i] + 1; const y = window.scrollY; renderQuiz(); window.scrollTo(0, y); }
/*REP-JS-END*/
"""

CSS = r"""/*REP-CSS*/
.repbtn{display:flex;align-items:flex-start;gap:.6rem;padding:.6rem 0}
.repq{display:flex;gap:.35rem;align-items:baseline;margin-top:.3rem;font-size:.9rem}
.rept{flex:1;min-width:0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;color:var(--muted)}
.rs{font-size:.8rem;white-space:nowrap}.rs.no{color:var(--muted)}.rs.ok{color:var(--sage-deep)}.rs.bad{color:var(--rose-deep)}
.chip-rep{background:#fdf3d0;color:#8a6a00}.chip-trap{background:#fde2e0;color:#a33a2f}
details.chk{border-top:1px dashed var(--line);padding:.55rem 0}details.chk summary{cursor:pointer;line-height:1.6}
.chka{margin-top:.45rem;padding:.55rem .7rem;background:var(--line-soft);border-radius:8px;line-height:1.7}.chka .lb{display:block;font-size:.8rem;color:var(--muted)}
.steps{margin:.2rem 0 .8rem}.steps.on{border:1px solid var(--line);border-radius:10px;padding:.6rem .7rem;background:#fffdf6}
details.steps{border:1px solid var(--line);border-radius:10px;padding:.5rem .7rem;margin-top:.6rem}details.steps summary{cursor:pointer;font-weight:600}
.stp{padding:.35rem 0;border-top:1px dashed var(--line);line-height:1.7}.stp:first-child{border-top:0}
.stpa{margin-top:.2rem;padding:.3rem .55rem;background:#eef5ea;border-radius:6px}
/*REP-CSS-END*/
"""


def strip(s, a, b):
    return re.sub(re.escape(a) + r'.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)


def rep(s, a, b):
    if b in s: return s
    assert s.count(a) == 1, (a[:60], s.count(a))
    return s.replace(a, b)


for subj in ['math', 'science']:
    p = ROOT / subj / 'app.html'
    s = p.read_text(encoding='utf-8')
    s = strip(s, '/*REP-JS*/', '/*REP-JS-END*/')
    s = strip(s, '/*REP-CSS*/', '/*REP-CSS-END*/')
    s = s.replace('/*HIST-JS-END*/\n', '/*HIST-JS-END*/\n' + JS, 1)
    s = s.replace('/*HIST-CSS-END*/\n', '/*HIST-CSS-END*/\n' + CSS, 1)
    a = """    <div class="row mt">
      <button class="btn btn-primary" style="flex:1" onclick="startQuiz(shuffle(unitOf('${u.id}').questions.filter(q=>q.c==='${c.id}'&&inCard(q))),'${esc(c.name)}')">練這個觀念"""
    s = rep(s, a, "    ${repCardHTML(u, c)}${chkCardHTML(c)}\n" + a)
    s = rep(s, """${q.rep ? '<span class="chip lv-必考">⭐ 重點題</span>' : ''}""", "${repChip(q)}")
    s = rep(s, "      ${q.fill ? fillBox(q, answered) : ''}", "      ${stepsBox(q, answered)}\n      ${q.fill ? fillBox(q, answered) : ''}")
    s = s.replace("""onclick="startQuiz(focusList('${u.id}'),'重點題精選')"><span class="ico">⭐</span><b>重點題精選</b>""",
                  """onclick="startQuiz(focusList('${u.id}'),'必考精選')"><span class="ico">⭐</span><b>必考精選</b>""")
    s = rep(s, """<b>必考精選</b><span class="muted small">${repN} 題・""",
            """<b>必考精選</b><span class="muted small">${u.concepts.some(c => (c.reps || []).length) ? '代表題＋陷阱題・' : ''}${repN} 題・""")
    p.write_text(s, encoding='utf-8')
    print(subj, 'ok', s.count('/*REP-JS*/'), s.count('repCardHTML(u, c)'), s.count('stepsBox(q, answered)'))
