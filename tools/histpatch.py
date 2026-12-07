# -*- coding: utf-8 -*-
"""歷史錯題庫＋錯題本改版（2026-12-07）。四科 app.html 一起改，可重複執行（以 /*HIST-JS*/ 判斷）。
用法：python3 tools/histpatch.py   （之後 mkunit.bump 各科、check.py、crypt lock）

- 錯題本：答對 1 次就過關（NEED_STREAK=1；舊資料已連對 ≥1 次的直接移出）；同一章內依小節分組顯示。
- 歷史錯題（<PFX>_HIST）：答錯過的題目永遠留著 {w 錯次, t 最近答錯, f 第一次}；
  第一次載入時從作答紀錄（STAT n>r）補回「三段」單元的舊錯題（只做一次，<PFX>_HISTMIG）。
- 標記（<PFX>_MARK）：⭐ 考前複習、🔀 易混淆；作答後、錯題本、歷史錯題都能點。
- 歷史錯題頁：篩選（二段／三段、單元、觀念、錯幾次、是否過關、標記）→ 勾選 → 在 iPad 重做，或列印題目卷／解析（A4）。
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBJ = {'social': ('SOCIAL', '社會'), 'math': ('MATH', '數學'), 'science': ('SCI', '理化'), 'chinese': ('CHI', '國文')}

JS = r'''
/*HIST-JS*/
/* ---------------- 歷史錯題庫（答錯過就永遠留著）＋標記 ---------------- */
const HK = '__PFX___HIST', MK = '__PFX___MARK';
let HIST = LS.get(HK, {}), MARK = LS.get(MK, {});
const histStage = id => (typeof stageOf === 'function' ? stageOf(id) : '2');
(function histInit(){
  let ch = false;
  Object.keys(WRONG).forEach(id => { if ((WRONG[id].s || 0) >= NEED_STREAK){ delete WRONG[id]; ch = true; } });   // 改成答對 1 次就過關
  if (ch) LS.set('__PFX___WRONG', WRONG);
  if (localStorage.getItem('__PFX___HISTMIG') !== '1'){   // 只做一次：三段單元的舊錯題從作答紀錄補回
    DATA.forEach(u => { if (histStage(u.id) !== '3') return; u.questions.forEach(q => {
      const s = STAT[q.id], w = WRONG[q.id], n = Math.max(s ? (s.n || 0) - (s.r || 0) : 0, w ? w.w || 0 : 0);
      if (n > 0 && !HIST[q.id]) HIST[q.id] = { w: n, t: (w && w.t) || 0, f: (w && w.t) || 0, old: 1 };
    }); });
    LS.set(HK, HIST); try { localStorage.setItem('__PFX___HISTMIG', '1'); } catch (e) {}
  }
})();
function histAdd(id){ const h = HIST[id] || { w: 0, f: Date.now() }; h.w++; h.t = Date.now(); HIST[id] = h; LS.set(HK, HIST); }
function toggleMark(id, k){ const m = MARK[id] || {}; if (m[k]) delete m[k]; else m[k] = 1; if (Object.keys(m).length) MARK[id] = m; else delete MARK[id]; LS.set(MK, MARK);
  document.querySelectorAll(`[data-mk="${id}-${k}"]`).forEach(b => b.classList.toggle('on', !!m[k])); }
function markBtns(id){ const m = MARK[id] || {};
  return `<span class="mkbar"><button class="mk ${m.star ? 'on' : ''}" data-mk="${id}-star" onclick="event.stopPropagation();toggleMark('${id}','star')">⭐ 考前複習</button><button class="mk ${m.mix ? 'on' : ''}" data-mk="${id}-mix" onclick="event.stopPropagation();toggleMark('${id}','mix')">🔀 易混淆</button></span>`; }
const secNameOf = (u, k) => ((u.secs || (typeof SEC_T !== 'undefined' && SEC_T[u.id]) || {})[k] || '');
const qSec = q => { const u = unitOf(q.unit), c = conceptOf(q); return (c && secOf(u, c)[0]) || '其他'; };
function bySec(u, list){   // 依小節排序（小節順序照 secList），同小節保留原順序
  const order = (typeof secList === 'function' ? secList(u) : []);
  const ix = k => { const i = order.indexOf(k); return i < 0 ? 999 : i; };
  return list.map((q, i) => [q, i]).sort((a, b) => ix(qSec(a[0])) - ix(qSec(b[0])) || a[1] - b[1]).map(x => x[0]);
}
function secHd(list, i){ const q = list[i], k = qSec(q); if (i && qSec(list[i - 1]) === k) return '';
  const u = unitOf(q.unit), n = list.filter(x => qSec(x) === k).length;
  return `<div class="sechd2">${k === '其他' ? '其他' : esc(k + ' ' + secNameOf(u, k))}<span class="muted small">　${n} 題</span></div>`; }

let HF = { stage: 'all', unit: 'all', c: 'all', w: 1, st: 'all', star: 0, mix: 0 }, HSEL = new Set();
function histAll(){ return Object.keys(HIST).map(id => Q_BY_ID[id]).filter(Boolean); }
function histList(){
  let L = histAll();
  if (HF.stage !== 'all') L = L.filter(q => histStage(q.unit) === HF.stage);
  if (HF.unit !== 'all') L = L.filter(q => q.unit === HF.unit);
  if (HF.c !== 'all') L = L.filter(q => q.c === HF.c);
  if (HF.w > 1) L = L.filter(q => HIST[q.id].w >= HF.w);
  if (HF.st === 'wrong') L = L.filter(q => WRONG[q.id]); else if (HF.st === 'pass') L = L.filter(q => !WRONG[q.id]);
  if (HF.star) L = L.filter(q => (MARK[q.id] || {}).star);
  if (HF.mix) L = L.filter(q => (MARK[q.id] || {}).mix);
  const uix = id => DATA.findIndex(u => u.id === id);
  const out = [];
  [...new Set(L.map(q => q.unit))].sort((a, b) => uix(a) - uix(b)).forEach(uid => {
    const u = unitOf(uid), qs = u.questions.filter(q => L.includes(q));
    out.push(...bySec(u, qs));
  });
  return out;
}
function hSet(k, v){ HF[k] = v; if (k === 'stage'){ HF.unit = 'all'; HF.c = 'all'; } if (k === 'unit') HF.c = 'all'; HSEL.clear(); renderHist(); }
function hTog(id, el){ if (HSEL.has(id)) HSEL.delete(id); else HSEL.add(id); el.closest('.hq').classList.toggle('sel', HSEL.has(id)); hCount(); }
function hAll(on){ const L = histList(); HSEL.clear(); if (on) L.forEach(q => HSEL.add(q.id)); renderHist(); }
function hPicked(){ return histList().filter(q => HSEL.has(q.id)); }
function hCount(){ const n = HSEL.size, e = document.getElementById('hselN'); if (e) e.textContent = n;
  document.querySelectorAll('.hact').forEach(b => b.disabled = !n); }
function renderHist(){
  setTitle('歷史錯題', 'home');
  const all = histAll();
  if (!all.length){
    $('#app').innerHTML = `<div class="card empty"><div style="font-size:2.4rem">🗂</div><div class="h2 mt2">還沒有歷史錯題</div><div class="muted mt2">只要答錯過，題目就會收進這裡；<br>錯題本過關了也不會刪掉，方便考前挑題重做或列印。</div></div>`;
    return;
  }
  const L = histList();
  [...HSEL].forEach(id => { if (!L.some(q => q.id === id)) HSEL.delete(id); });
  const stages = [...new Set(all.map(q => histStage(q.unit)))].sort();
  const units = DATA.filter(u => all.some(q => q.unit === u.id && (HF.stage === 'all' || histStage(u.id) === HF.stage)));
  const cu = HF.unit !== 'all' ? unitOf(HF.unit) : null;
  const cs = cu ? cu.concepts.filter(c => all.some(q => q.unit === cu.id && q.c === c.id)) : [];
  const pill = (k, v, t) => `<button class="pill ${HF[k] === v ? 'on' : ''}" onclick="hSet('${k}',${typeof v === 'string' ? `'${v}'` : v})">${t}</button>`;
  const short = s => esc(String(s).replace(/（.*?）/g, '').split('：')[0]);
  let uh = '';
  $('#app').innerHTML = `
    <div class="card">
      <div class="row" style="justify-content:space-between;flex-wrap:wrap;gap:.4rem"><div><span class="big serif" style="color:var(--rose-deep)">${all.length}</span> <span class="muted">題曾經答錯</span>
        <span class="muted small">（還在錯題本 ${all.filter(q => WRONG[q.id]).length} 題・已過關 ${all.filter(q => !WRONG[q.id]).length} 題）</span></div></div>
      <div class="muted small mt2">錯題本答對 1 次就過關，但題目會一直留在這裡。可以篩選後勾選，在 iPad 重做或列印。</div>
    </div>
    <div class="card mt hfilt">
      ${stages.length > 1 ? `<div class="row"><span class="lb2">段考</span>${pill('stage', 'all', '全部')}${stages.map(s => pill('stage', s, s === '2' ? '二段' : '三段（期末）')).join('')}</div>` : ''}
      <div class="row"><span class="lb2">單元</span>${pill('unit', 'all', '全部')}${units.map(u => pill('unit', u.id, esc(u.chapter + ' ' + u.title))).join('')}</div>
      ${cs.length ? `<div class="row"><span class="lb2">觀念</span>${pill('c', 'all', '全部')}${cs.map(c => pill('c', c.id, short(c.name))).join('')}</div>` : ''}
      <div class="row"><span class="lb2">錯幾次</span>${pill('w', 1, '全部')}${pill('w', 2, '2 次以上')}${pill('w', 3, '3 次以上')}</div>
      <div class="row"><span class="lb2">狀態</span>${pill('st', 'all', '全部')}${pill('st', 'wrong', '還在錯題本')}${pill('st', 'pass', '已過關')}</div>
      <div class="row"><span class="lb2">標記</span><button class="pill ${HF.star ? 'on' : ''}" onclick="hSet('star',${HF.star ? 0 : 1})">⭐ 考前複習</button><button class="pill ${HF.mix ? 'on' : ''}" onclick="hSet('mix',${HF.mix ? 0 : 1})">🔀 易混淆</button></div>
    </div>
    <div class="card mt hbar">
      <div class="row" style="flex-wrap:wrap;gap:.4rem"><span>符合 ${L.length} 題・已勾選 <b id="hselN">${HSEL.size}</b> 題</span><span style="flex:1"></span>
        <button class="btn btn-line btn-sm" onclick="hAll(1)">全選</button><button class="btn btn-line btn-sm" onclick="hAll(0)">全不選</button></div>
      <div class="row mt2" style="flex-wrap:wrap;gap:.4rem">
        <button class="btn btn-primary hact" onclick="startQuiz(hPicked(),'歷史錯題重做','hist')" ${HSEL.size ? '' : 'disabled'}>✏️ 在 iPad 重做</button>
        <button class="btn btn-soft hact" onclick="hPrint(0)" ${HSEL.size ? '' : 'disabled'}>🖨 列印題目卷</button>
        <button class="btn btn-soft hact" onclick="hPrint(1)" ${HSEL.size ? '' : 'disabled'}>🖨 列印解析</button>
      </div>
    </div>
    ${L.length ? `<div class="card mt">${L.map((q, i) => {
      const u = unitOf(q.unit), h = HIST[q.id], newU = !i || L[i - 1].unit !== q.unit;
      return `${newU ? `<div class="unithd">${esc(u.chapter + ' ' + u.title)}</div>` : ''}${secHd(L, i)}
      <div class="hq ${HSEL.has(q.id) ? 'sel' : ''}"><label class="row small" style="gap:.45rem;cursor:pointer"><input type="checkbox" ${HSEL.has(q.id) ? 'checked' : ''} onchange="hTog('${q.id}',this)">
        <span class="chip chip-src">${esc(q.st === '仿題' ? '仿題' : q.src)}</span><span class="muted">錯 ${h.w} 次</span>${WRONG[q.id] ? '<span class="chip hwr">錯題本</span>' : '<span class="chip hok">已過關</span>'}</label>
        <div class="row small mt2" style="gap:.4rem">${markBtns(q.id)}</div>
        ${q.ctx ? `<div class="ctx mt2 small"><span class="lb">題組資料</span>${esc(q.ctx)}</div>` : ''}
        <div class="mt2" style="font-weight:600">${esc(q.q)}</div>
        ${q.fig ? `<div class="fig small"><span class="lb">圖表內容</span>${esc(q.fig)}</div>` : ''}
        ${q.img ? `<div class="qimg"><img src="img/${q.img}.jpg" alt="" onclick="zoom(this.src)"></div>` : ''}${q.fh || ''}
        <details class="mt2"><summary class="muted small" style="cursor:pointer">看答案與解析</summary>
          <div class="small mt2">${(q.o || []).map((t, k) => `<div style="${hIsAns(q, k) ? 'color:var(--sage-deep);font-weight:700' : ''}">(${'ABCDE'[k]}) ${esc(t)}</div>`).join('')}${q.fill || !(q.o || []).length ? `<div>答案：${q.ans || ''}</div>` : ''}</div>
          <div class="expl ok small">${esc(q.e).replace(/\n/g, '<br>').replace(/★/g, '<b>★</b>')}</div>${reviewBox(q)}</details>
      </div>`; }).join('')}</div>` : `<div class="card mt empty"><div class="muted">沒有符合條件的題目</div></div>`}`;
}
const hIsAns = (q, k) => Array.isArray(q.a) ? q.a.includes(k) : k === q.a;
const hAnsTxt = q => (q.o || []).length && !q.fill ? (Array.isArray(q.a) ? q.a : [q.a]).map(k => '(' + 'ABCDE'[k] + ')').join('') : (q.ans || '');
/* 列印：全螢幕預覽 → 🖨 列印（只印預覽內容，A4） */
function hPrint(withAns){
  const L = hPicked(); if (!L.length) return;
  const d = new Date(), ds = `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()}`;
  const title = `__SUBJ__ 歷史錯題${withAns ? '・答案與解析' : ''}`;
  let lastU = '';
  const body = L.map((q, i) => {
    const u = unitOf(q.unit), uh = q.unit !== lastU ? `<div class="pu">${esc(u.chapter + ' ' + u.title)}</div>` : ''; lastU = q.unit;
    if (withAns) return `${uh}<div class="pq"><div class="pn">${i + 1}.</div><div class="pb"><div class="pa">答案：${hAnsTxt(q)}</div>
      <div class="pe">${esc(q.e).replace(/\n/g, '<br>').replace(/★/g, '<b>★</b>')}</div><div class="ps">出處：${esc(q.src || '')}</div></div></div>`;
    const prev = typeof prevBox === 'function' ? prevBox(q) : '';
    return `${uh}<div class="pq"><div class="pn">${i + 1}.</div><div class="pb">
      ${prev ? `<div class="pprev">${prev}</div>` : ''}
      ${q.ctx ? `<div class="pctx">${esc(q.ctx)}</div>` : ''}
      <div class="pt">${esc(q.q).replace(/\n/g, '<br>')}</div>
      ${q.fig ? `<div class="pfig">${esc(q.fig).replace(/\n/g, '<br>')}</div>` : ''}
      ${q.img ? `<div class="pimg"><img src="img/${q.img}.jpg" alt=""></div>` : ''}${q.fh || ''}
      ${(q.o || []).length && !q.fill ? `<div class="po">${q.o.map((t, k) => `<span>(${'ABCDE'[k]}) ${esc(t)}</span>`).join('')}</div>` : `<div class="pfill">答：</div>`}
    </div></div>`; }).join('');
  let box = document.getElementById('hprint'); if (!box){ box = document.createElement('div'); box.id = 'hprint'; document.body.appendChild(box); }
  box.innerHTML = `<div class="hpbar noprint"><b>列印預覽</b><span style="flex:1"></span><button class="btn btn-primary btn-sm" onclick="window.print()">🖨 列印</button><button class="btn btn-line btn-sm" onclick="document.getElementById('hprint').remove();document.body.classList.remove('hprinting')">關閉</button></div>
    <div class="hpage"><div class="ph"><b>${title}</b><span>${ds}・共 ${L.length} 題</span>${withAns ? '' : '<span>姓名：＿＿＿＿＿＿</span>'}</div>${body}</div>`;
  document.body.classList.add('hprinting');
  if (typeof renderMath === 'function') renderMath(box);
  window.scrollTo(0, 0);
}
/*HIST-JS-END*/
'''

CSS = r'''
/*HIST-CSS*/
.mkbar{display:inline-flex;gap:.35rem;flex-wrap:wrap}
.mk{border:1px solid var(--line,#ddd);background:#fff;border-radius:999px;padding:.18rem .6rem;font-size:.8rem;color:var(--muted,#888);cursor:pointer}
.mk.on{background:#fff4d6;border-color:#e6c25a;color:#7a5a00;font-weight:700}
.sechd2{margin:1rem 0 .3rem;padding:.25rem .6rem;border-left:4px solid var(--sage-deep,#7a9a80);background:rgba(0,0,0,.03);font-weight:700}
.unithd{margin:1.1rem 0 .2rem;font-size:1.05rem;font-weight:800;color:var(--rose-deep,#a0605a)}
.hfilt .row{flex-wrap:wrap;gap:.35rem;margin:.25rem 0}.lb2{min-width:3.2rem;font-size:.85rem;color:var(--muted,#888)}
.hq{border-top:1px dashed var(--line,#ddd);padding:.7rem .2rem}.hq.sel{background:rgba(122,154,128,.08)}
.hq input[type=checkbox]{width:1.2rem;height:1.2rem}
.chip.hwr{background:#fbe9e7;color:#a0453a}.chip.hok{background:#e7f3ea;color:#3d7a4f}
.hbar{position:sticky;top:.4rem;z-index:5}
#hprint{position:fixed;inset:0;z-index:9999;background:#e9e6e1;overflow:auto;-webkit-overflow-scrolling:touch}
.hpbar{position:sticky;top:0;display:flex;gap:.5rem;align-items:center;padding:.6rem 1rem;background:#fff;border-bottom:1px solid #ddd}
.hpage{background:#fff;max-width:210mm;margin:1rem auto;padding:14mm 14mm;color:#000;font-size:11.5pt;line-height:1.6}
.hpage .ph{display:flex;gap:1.2rem;align-items:baseline;border-bottom:2px solid #000;padding-bottom:.3rem;margin-bottom:.6rem;flex-wrap:wrap}
.hpage .ph b{font-size:14pt}
.hpage .pu{font-weight:800;margin:.8rem 0 .3rem;padding:.1rem .4rem;background:#f2f2f2}
.hpage .pq{display:flex;gap:.4rem;margin:.55rem 0;break-inside:avoid;page-break-inside:avoid}
.hpage .pn{font-weight:700;min-width:1.8rem}.hpage .pb{flex:1}
.hpage .pctx,.hpage .pfig{border:1px solid #bbb;padding:.3rem .5rem;margin:.2rem 0;font-size:10.5pt}
.hpage .pimg img{max-width:70%;max-height:60mm;margin:.3rem 0}
.hpage .po{display:flex;flex-wrap:wrap;gap:.2rem 1.4rem;margin-top:.2rem}
.hpage .pfill{margin-top:.3rem;min-height:22mm;border-bottom:1px solid #999}
.hpage .pa{font-weight:700}.hpage .ps{font-size:9pt;color:#555}.hpage .pe{font-size:10.5pt}
.hpage .pprev details{border:none}.hpage .pprev summary{display:none}
@media print{
  @page{size:A4;margin:12mm}
  body.hprinting > *:not(#hprint){display:none!important}
  body.hprinting #hprint{position:static;background:#fff;overflow:visible}
  body.hprinting .noprint{display:none!important}
  body.hprinting .hpage{margin:0;padding:0;max-width:none;box-shadow:none}
}
/*HIST-CSS-END*/
'''

def patch(subj):
    pfx, name = SUBJ[subj]
    p = os.path.join(ROOT, subj, 'app.html'); s = open(p, encoding='utf-8').read()
    if '/*HIST-JS*/' in s:
        s = re.sub(r'\n/\*HIST-JS\*/.*?/\*HIST-JS-END\*/\n', '\n', s, flags=re.S)
        s = re.sub(r'\n/\*HIST-CSS\*/.*?/\*HIST-CSS-END\*/\n', '\n', s, flags=re.S)
    def rep(a, b, cnt=1):
        nonlocal s
        if b in s: return   # 已改過（b 常包含 a，所以只看 b）
        n = s.count(a)
        if n != cnt: sys.exit('%s：找不到（或多於一處）%r（%d）' % (subj, a[:60], n))
        s = s.replace(a, b)
    rep('const NEED_STREAK = 2;', 'const NEED_STREAK = 1;   // 2026-12-07：答對 1 次就過關（仍留在歷史錯題）')
    rep("const w = WRONG[q.id] || { w: 0, s: 0 }; w.w++; w.s = 0; w.t = Date.now(); WRONG[q.id] = w;",
        "const w = WRONG[q.id] || { w: 0, s: 0 }; w.w++; w.s = 0; w.t = Date.now(); WRONG[q.id] = w; histAdd(q.id);")
    # 錯題本：小節分組、文字
    rep('list.sort((a, b) => (WRONG[b.id].w - WRONG[a.id].w) || (WRONG[b.id].t - WRONG[a.id].t));',
        'list.sort((a, b) => (WRONG[b.id].w - WRONG[a.id].w) || (WRONG[b.id].t - WRONG[a.id].t)); list = bySec(u, list);')
    rep('<div class="card mt">${list.map(q => `', '<div class="card mt">${list.map((q, qi) => secHd(list, qi) + `')
    rep('連續答對 ${NEED_STREAK} 次才會移出', '答對 1 次就過關（過關後仍留在「歷史錯題」）')
    rep('連續答對 ${NEED_STREAK} 次會自動移出錯題本', '答對 1 次就移出錯題本，題目仍會留在「歷史錯題」')
    rep('<span class="muted">錯 ${WRONG[q.id].w} 次${WRONG[q.id].s ? `・已連對 ${WRONG[q.id].s} 次` : \'\'}</span>',
        '<span class="muted">錯 ${WRONG[q.id].w} 次</span>${markBtns(q.id)}')
    rep("${z.mode === 'wrong' && ok && !WRONG[q.id] ? `<div class=\"small mt2\">🎉 已移出錯題本</div>` : ''}",
        "${z.mode === 'wrong' && ok && !WRONG[q.id] ? `<div class=\"small mt2\">🎉 已移出錯題本（仍保留在歷史錯題）</div>` : ''}<div class=\"row small mt2\" style=\"gap:.4rem\">${markBtns(q.id)}</div>")
    # 首頁：錯題本旁加「歷史錯題」
    a = """<span class="muted small">${wrongN ? `${wrongN} 題待重練` : '目前沒有錯題'}</span></button>"""
    rep(a, a + """
      <button class="tile" onclick="go('hist')"><span class="ico">🗂</span><b>歷史錯題</b><span class="muted small">${Object.keys(HIST).filter(id => Q_BY_ID[id]).length} 題曾答錯・可挑題重做或列印</span></button>""")
    rep("wrong: renderWrong,", "wrong: renderWrong, hist: renderHist,")
    # 插入程式與樣式
    js = JS.replace('__PFX__', pfx).replace('__SUBJ__', name)
    i = s.index('\nfunction render(){'); s = s[:i] + js + s[i:]
    i = s.index('</style>'); s = s[:i] + CSS + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('✔', subj)

if __name__ == '__main__':
    for k in SUBJ: patch(k)
