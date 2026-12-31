#!/usr/bin/env python3
"""理化頁「🧠 第六章必背」（2026-12-31）。可重複執行：python3 tools/bbpatch.py（需先跑 tools/units/science/bibei6.py）
  閃卡（會／不熟，連續答對 2 次算會）、化學式組合（點離子＋下標）、互動週期表（打符號、計時）、原卷填空 7 張（fill 題，自評、照配分算分、A4 列印）。
  紀錄：SCI_BB_ST（閃卡、組合、週期表）；填空題用一般作答紀錄 SCI_STAT，答錯進歷史錯題。
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'science', 'app.html')

CSS = r"""
/*BB-CSS*/
.bbsec{margin-top:1rem}
.bbrow{display:flex;align-items:center;gap:.6rem;flex-wrap:wrap}
.bbtile{display:flex;flex-direction:column;align-items:flex-start;gap:.15rem;padding:.75rem .85rem;border-radius:14px;border:1px solid var(--line,#e6ddd3);background:#fff;text-align:left;width:100%}
.bbgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.55rem}
@media(min-width:760px){.bbgrid{grid-template-columns:repeat(3,minmax(0,1fr))}}
.bbbar{height:6px;border-radius:9px;background:#efe8df;overflow:hidden;width:100%;margin-top:.25rem}.bbbar>i{display:block;height:100%;background:var(--sage-deep,#6f8a72)}
.bbcard{min-height:12rem;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-size:1.5rem;line-height:1.6;padding:1.2rem;cursor:pointer}
.bbcard .big{font-size:2.6rem;font-weight:800;letter-spacing:.02em}
.bbcard .sub{font-size:.9rem;color:#8a817a;margin-top:.4rem}
.bbcard.kp{font-size:1.05rem;text-align:left;align-items:flex-start}
.bbions{display:flex;flex-wrap:wrap;gap:.4rem}
.bbion{min-width:4.2rem;padding:.45rem .55rem;border-radius:10px;border:1.5px solid var(--line,#e6ddd3);background:#fff;font-weight:700;font-size:1.05rem;line-height:1.2}
.bbion small{display:block;font-weight:500;font-size:.7rem;color:#8a817a}
.bbion.on{border-color:var(--sage-deep,#6f8a72);background:#e7efe6}
.bbnum{display:flex;gap:.35rem}.bbnum button{width:2.6rem;height:2.6rem;border-radius:10px;border:1.5px solid var(--line,#e6ddd3);background:#fff;font-weight:800;font-size:1.1rem}
.bbnum button.on{border-color:var(--sage-deep,#6f8a72);background:#e7efe6}
.bbform{font-size:2rem;font-weight:800;text-align:center;padding:.6rem;letter-spacing:.03em}
.bbok{color:#3f6a47}.bbng{color:#a2493f}
.bbpt{width:100%;border-collapse:collapse;table-layout:fixed}
.bbpt th{font-size:.8rem;background:#f4efe8;padding:.3rem 0;border:1px solid #e3d9cd}
.bbpt td{border:1px solid #e3d9cd;padding:.2rem;text-align:center;vertical-align:middle;height:3.6rem}
.bbpt td.x{background:repeating-linear-gradient(135deg,#faf7f3,#faf7f3 6px,#f1ebe3 6px,#f1ebe3 7px)}
.bbpt .zh{font-size:.85rem;color:#6b625b}
.bbpt input{width:100%;max-width:3.4rem;font-size:1.1rem;font-weight:700;text-align:center;border:1.5px solid #d9cfc3;border-radius:8px;padding:.2rem 0;background:#fff}
.bbpt input.ok{border-color:#7fa784;background:#eaf2e8;color:#2f5a37}.bbpt input.ng{border-color:#c98a80;background:#f8e6e2;color:#8d3a30}
.bbsheet .q{padding:.55rem .2rem;border-bottom:1px dashed #e8dfd4;line-height:1.9}
.bbpass{font-weight:800}.bbpass.y{color:#3f6a47}.bbpass.n{color:#a2493f}
#hprint .bbp td,#hprint .bbp th{border:1px solid #000;padding:2mm 1.5mm;font-size:10.5pt;text-align:center}
#hprint .bbp{border-collapse:collapse;width:100%;table-layout:fixed;margin-top:3mm}
#hprint .bbl{font-size:11pt;line-height:2.1;margin:1.2mm 0}
#hprint .bbl u{display:inline-block;min-width:3.2em;border-bottom:1px solid #000;text-decoration:none}
#hprint .bbr{color:#c0392b;font-weight:800}
/*BB-CSS-END*/
"""

JS = r"""
/*BB-JS*/
// 理化第六章必背（2026-12-31，tools/bbpatch.py）
const BB = window.SCI_BB || null;
if (BB) BB.qs.forEach(q => { q.unit = 'phy-6'; Q_BY_ID[q.id] = q; });   // 填空題放進 Q_BY_ID（不加進單元題數）
let BBS = LS.get('SCI_BB_ST', {}); BBS.fc = BBS.fc || {}; BBS.cb = BBS.cb || {}; BBS.pt = BBS.pt || {};
const bbSave = () => LS.set('SCI_BB_ST', BBS);
const bbShuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--){ const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const bbKnown = (m, k) => (m[k] || 0) >= 2;
function bbSheetStat(s){
  let done = 0, ok = 0, got = 0, all = 0;
  s.ids.forEach(id => { const q = Q_BY_ID[id], st = STAT[id]; all += q.nb; if (st && st.n){ done++; if (st.l === 1){ ok++; got += q.nb; } } });
  return { done, ok, n: s.ids.length, got, all, score: s.pts ? Math.round(got * s.pts * 10) / 10 : null };
}
function renderBB(){
  if (!BB){ go('home'); return; }
  setTitle('第六章必背', 'home');
  const v = ST.bbv || 'menu';
  if (v === 'fc') return bbFC(); if (v === 'cb') return bbCB(); if (v === 'pt') return bbPT();
  const fcHtml = BB.decks.map(d => { const m = BBS.fc[d.k] || {}, k = d.cards.filter((c, i) => bbKnown(m, i)).length;
    return `<button class="bbtile" onclick="bbFCStart('${d.k}')"><b>${esc(d.name)}</b><span class="muted small">已會 ${k}／${d.cards.length}</span><span class="bbbar"><i style="width:${k / d.cards.length * 100}%"></i></span></button>`; }).join('');
  const cbk = BB.combos.filter(c => bbKnown(BBS.cb, c.n)).length;
  const sheets = BB.sheets.map((s, i) => { const t = bbSheetStat(s);
    const sc = s.pts ? (t.done === t.n ? `<span class="bbpass ${t.score >= s.pas ? 'y' : 'n'}">${t.score}／${s.total} 分${t.score >= s.pas ? '・過關' : `・及格 ${s.pas}`}</span>` : `<span class="muted small">及格 ${s.pas}／${s.total} 分</span>`)
      : (t.done === t.n ? `<span class="bbpass ${t.ok === t.n ? 'y' : 'n'}">答對 ${t.ok}／${t.n} 題</span>` : '');
    return `<div class="card mt"><div class="bbrow"><b style="flex:1">${i + 1}. ${esc(s.name)}</b>${sc}</div>
      <div class="muted small mt1">已做 ${t.done}／${t.n} 題・答對 ${t.ok} 題${s.pts ? `・每格 ${s.pts} 分` : ''}</div>
      <div class="bbrow mt2"><button class="btn btn-primary btn-sm" onclick="bbSheetGo(${i},'all')">整張練習</button>${t.done && t.ok < t.done ? `<button class="btn btn-line btn-sm" onclick="bbSheetGo(${i},'wrong')">只做上次錯的</button>` : ''}
      <button class="btn btn-line btn-sm" onclick="bbPrint(${i},false)">🖨 A4 空白卷</button><button class="btn btn-line btn-sm" onclick="bbPrint(${i},true)">🖨 答案卷</button></div></div>`; }).join('');
  $('#app').innerHTML = `
    <div class="card"><div class="h2">🧠 第六章必背</div><div class="muted small mt1">老師說一定要記熟的 7 張：週期表、離子表、元素符號、元素特性、命名與族、原子結構、化學式。<br>建議：先用閃卡和週期表把符號、離子背起來 → 再練化學式組合 → 最後照原卷考，分數過及格線才算完成。</div></div>
    <div class="h2 bbsec">A. 閃卡</div><div class="muted small">點卡片翻面，自己按「會／不熟」。連續答對 2 次才算會，不熟的會優先再出現。</div>
    <div class="bbgrid mt2">${fcHtml}</div>
    <div class="h2 bbsec">B. 化學式組合</div>
    <button class="bbtile mt2" onclick="bbCBStart()"><b>用離子組出化學式</b><span class="muted small">已熟 ${cbk}／${BB.combos.length}（講義的分子化合物，如 CO₂、H₂O₂，請用閃卡背）</span><span class="bbbar"><i style="width:${cbk / BB.combos.length * 100}%"></i></span></button>
    <div class="h2 bbsec">互動週期表</div>
    <button class="bbtile mt2" onclick="bbPTStart()"><b>空白週期表（A 族）：點格子打出元素符號</b><span class="muted small">${BBS.pt.best ? `最快完成 ${bbTime(BBS.pt.best)}` : '大小寫要對，例如 Na 不能打 NA'}</span></button>
    <div class="h2 bbsec">C. 原卷填空（照老師平常考）</div><div class="muted small">寫完看答案自己對。有配分的卷照老師配分算分；答錯的會進歷史錯題。</div>
    ${sheets}`;
}
function bbSheetGo(i, mode){
  const s = BB.sheets[i]; let ids = s.ids;
  if (mode === 'wrong') ids = ids.filter(id => STAT[id] && STAT[id].n && STAT[id].l !== 1);
  else ids = [...ids.filter(id => !(STAT[id] && STAT[id].n)), ...ids.filter(id => STAT[id] && STAT[id].n && STAT[id].l !== 1), ...ids.filter(id => STAT[id] && STAT[id].l === 1)];
  startQuiz(ids.map(id => Q_BY_ID[id]), '必背・' + s.name, 'bb');
}
// ---------- A 閃卡 ----------
function bbFCStart(k){ const d = BB.decks.find(x => x.k === k), m = BBS.fc[k] || {};
  const idx = d.cards.map((c, i) => i), un = bbShuffle(idx.filter(i => !bbKnown(m, i))), kn = bbShuffle(idx.filter(i => bbKnown(m, i)));
  ST.bbfc = { k, q: un.length ? un : kn, i: 0, flip: false, rev: ST.bbfc && ST.bbfc.rev || false, review: !un.length }; go('bb', { bbv: 'fc' }); }
function bbFC(){
  const f = ST.bbfc, d = BB.decks.find(x => x.k === f.k), m = BBS.fc[f.k] || {};
  if (f.i >= f.q.length){ const left = d.cards.filter((c, i) => !bbKnown(m, i)).length;
    $('#app').innerHTML = `<div class="card"><div class="h2">這一輪結束 🎉</div><div class="mt1">${esc(d.name)}：已會 ${d.cards.length - left}／${d.cards.length}</div>
      <div class="bbrow mt2"><button class="btn btn-primary" onclick="bbFCStart('${f.k}')">${left ? `再練不熟的 ${left} 張` : '全部再複習一輪'}</button><button class="btn btn-line" onclick="go('bb',{bbv:'menu'})">回必背首頁</button></div></div>`; return; }
  const ci = f.q[f.i], c = d.cards[ci], kp = f.k === 'kp', rev = f.rev && !kp;
  const front = kp ? `<div>${esc(c.a).replace(/\n/g, '<br>')}</div>` : `<div class="big">${esc(rev ? c.b : c.a)}</div>`;
  const back = kp ? `<div class="bbok" style="font-weight:800;margin-top:.6rem">${esc(c.b)}</div>` : `<div class="big bbok" style="margin-top:.4rem">${esc(rev ? c.a : c.b)}</div>${c.x ? `<div class="sub">${esc(c.x)}</div>` : ''}`;
  $('#app').innerHTML = `
    <div class="bbrow"><b style="flex:1">${esc(d.name)}${f.review ? '・複習' : ''}　${f.i + 1}／${f.q.length}</b>${kp ? '' : `<button class="btn btn-line btn-sm" onclick="ST.bbfc.rev=!ST.bbfc.rev;ST.bbfc.flip=false;render()">${f.rev ? '答案 → 中文' : '中文 → 答案'} ⇄</button>`}</div>
    <div class="card mt bbcard ${kp ? 'kp' : ''}" onclick="ST.bbfc.flip=true;render()">${front}${f.flip ? back : `<div class="sub">點一下看答案</div>`}</div>
    ${f.flip ? `<div class="selfjudge mt"><button class="btn btn-primary" onclick="bbFCMark(1)">⭕ 會</button><button class="btn btn-line" onclick="bbFCMark(0)">❌ 不熟</button></div>` : ''}
    <div class="muted small mt">已會 ${d.cards.filter((x, i) => bbKnown(m, i)).length}／${d.cards.length}</div>`;
}
function bbFCMark(ok){ const f = ST.bbfc, m = BBS.fc[f.k] = BBS.fc[f.k] || {}, ci = f.q[f.i];
  m[ci] = ok ? (m[ci] || 0) + 1 : 0; bbSave();
  if (!ok) f.q.splice(Math.min(f.q.length, f.i + 4), 0, ci);   // 不熟：幾張後再出現
  f.i++; f.flip = false; render(); }
// ---------- B 化學式組合 ----------
const BB_SUB = s => s.replace(/\d/g, d => '₀₁₂₃₄₅₆₇₈₉'[d]);
function bbIon(n){ return BB.ions.find(x => x.n === n); }
function bbBuild(c, nc, a, na){ if (!c || !a) return '';
  const part = (x, n) => n === 1 ? x.s : (x.poly ? `(${x.s})${n}` : x.s + n);
  if (c.s === 'H' && a.s === 'CH3COO') return 'CH3COOH';
  return part(c, nc) + part(a, na); }
function bbCBStart(){ const un = bbShuffle(BB.combos.filter(c => !bbKnown(BBS.cb, c.n))), kn = bbShuffle(BB.combos.filter(c => bbKnown(BBS.cb, c.n)));
  ST.bbcb = { q: (un.length ? un : kn).map(c => c.n), i: 0, c: '', a: '', nc: 1, na: 1, res: null }; go('bb', { bbv: 'cb' }); }
function bbCB(){
  const z = ST.bbcb;
  if (z.i >= z.q.length){ const k = BB.combos.filter(c => bbKnown(BBS.cb, c.n)).length;
    $('#app').innerHTML = `<div class="card"><div class="h2">這一輪結束 🎉</div><div class="mt1">已熟 ${k}／${BB.combos.length}</div><div class="bbrow mt2"><button class="btn btn-primary" onclick="bbCBStart()">再來一輪</button><button class="btn btn-line" onclick="go('bb',{bbv:'menu'})">回必背首頁</button></div></div>`; return; }
  const t = BB.combos.find(c => c.n === z.q[z.i]), C = bbIon(z.c), A = bbIon(z.a), f = bbBuild(C, z.nc, A, z.na);
  const ionBtn = (x, side) => `<button class="bbion ${(side === 'c' ? z.c : z.a) === x.n ? 'on' : ''}" ${z.res ? 'disabled' : ''} onclick="ST.bbcb.${side}='${x.n}';render()">${x.t}<small>${x.n}</small></button>`;
  const num = side => [1, 2, 3].map(n => `<button class="${(side === 'c' ? z.nc : z.na) === n ? 'on' : ''}" ${z.res ? 'disabled' : ''} onclick="ST.bbcb.n${side}=${n};render()">${n}</button>`).join('');
  let fb = '';
  if (z.res){ const tc = bbIon(t.c), ta = bbIon(t.a), cc = tc.c, ac = -ta.c;
    fb = `<div class="card mt ${z.res === 'ok' ? '' : ''}"><div class="h2 ${z.res === 'ok' ? 'bbok' : 'bbng'}">${z.res === 'ok' ? '⭕ 正確！' : '❌ 再看一次'}</div>
      <div class="bbform">${BB_SUB(t.f)}</div>
      <div class="small" style="line-height:1.9">第一步：${t.n} 由 <b>${tc.t}</b>（${tc.n}）和 <b>${ta.t}</b>（${ta.n}）組成，正離子寫前面。<br>
      第二步：電荷 +${cc} 和 −${ac}，要讓正負電荷加起來等於 0。<br>
      第三步：${BB_SUB(tc.s)} 取 ${t.nc} 個、${BB_SUB(ta.s)} 取 ${t.na} 個 → ${t.nc}×(+${cc})＋${t.na}×(−${ac})＝0。${ta.poly && t.na > 1 ? `<br>第四步：${ta.n}是多個原子組成的根，超過 1 個要加括號。` : ''}${tc.poly && t.nc > 1 ? `<br>第四步：${tc.n}是根，超過 1 個要加括號。` : ''}</div>
      <button class="btn btn-primary mt2" style="width:100%" onclick="ST.bbcb.i++;Object.assign(ST.bbcb,{c:'',a:'',nc:1,na:1,res:null});render()">下一題</button></div>`; }
  $('#app').innerHTML = `
    <div class="bbrow"><b style="flex:1">化學式組合　${z.i + 1}／${z.q.length}</b><span class="muted small">已熟 ${BB.combos.filter(c => bbKnown(BBS.cb, c.n)).length}／${BB.combos.length}</span></div>
    <div class="card mt"><div class="muted small">組出這個化合物的化學式</div><div class="h2" style="font-size:1.6rem;margin-top:.2rem">${t.n}</div>
      <div class="bbform">${f ? BB_SUB(f) : '<span class="muted" style="font-size:1rem">先選正離子和負離子</span>'}</div></div>
    <div class="card mt"><div class="bbrow"><b style="flex:1">① 正離子</b><span class="muted small">個數</span><div class="bbnum">${num('c')}</div></div>
      <div class="bbions mt2">${BB.ions.filter(x => x.c > 0).map(x => ionBtn(x, 'c')).join('')}</div></div>
    <div class="card mt"><div class="bbrow"><b style="flex:1">② 負離子</b><span class="muted small">個數</span><div class="bbnum">${num('a')}</div></div>
      <div class="bbions mt2">${BB.ions.filter(x => x.c < 0).map(x => ionBtn(x, 'a')).join('')}</div></div>
    ${z.res ? fb : `<button class="btn btn-primary mt" style="width:100%" ${f ? '' : 'disabled'} onclick="bbCBCheck()">檢查</button>`}`;
}
function bbCBCheck(){ const z = ST.bbcb, t = BB.combos.find(c => c.n === z.q[z.i]);
  const ok = z.c === t.c && z.a === t.a && z.nc === t.nc && z.na === t.na;
  BBS.cb[t.n] = ok ? (BBS.cb[t.n] || 0) + 1 : 0; bbSave();
  if (!ok) z.q.splice(Math.min(z.q.length, z.i + 4), 0, t.n);
  z.res = ok ? 'ok' : 'ng'; render(); }
// ---------- 互動週期表 ----------
const bbTime = s => `${Math.floor(s / 60)} 分 ${s % 60} 秒`;
function bbPTStart(){ ST.bbpt = { v: {}, chk: false, t0: 0 }; go('bb', { bbv: 'pt' }); }
function bbPT(){
  const z = ST.bbpt, G = BB.table, rows = [1, 2, 3, 4, 5, 6, 7];
  const cell = (g, p) => { const e = g.els.find(x => x.p === p); if (!e) return '<td class="x"></td>';
    const k = g.g + p, v = z.v[k] || '', st = z.chk ? (v === e.s ? 'ok' : 'ng') : '';
    return `<td><div class="zh">${e.n}</div><input id="pt-${k}" data-k="${k}" value="${esc(v)}" class="${st}" autocapitalize="none" autocomplete="off" autocorrect="off" spellcheck="false" maxlength="2" oninput="bbPTIn(this)" onkeydown="if(event.key==='Enter'){event.preventDefault();bbPTNext('${k}')}"></td>`; };
  const all = G.reduce((n, g) => n + g.els.length, 0), right = G.reduce((n, g) => n + g.els.filter(e => z.v[g.g + e.p] === e.s).length, 0);
  $('#app').innerHTML = `
    <div class="bbrow"><b style="flex:1">空白週期表（A 族）</b><span class="muted small">${BBS.pt.best ? '最快 ' + bbTime(BBS.pt.best) : ''}</span></div>
    <div class="muted small mt1">在格子裡打元素符號，按 Enter 跳下一格。第一個字母大寫、第二個小寫。</div>
    <div class="card mt" style="overflow-x:auto;padding:.5rem"><table class="bbpt"><tr><th></th>${G.map(g => `<th>${g.g}</th>`).join('')}</tr>
      ${rows.map(p => `<tr><th>${p}</th>${G.map(g => cell(g, p)).join('')}</tr>`).join('')}</table></div>
    ${z.chk ? `<div class="card mt"><b class="${right === all ? 'bbok' : 'bbng'}">${right === all ? `全對！用了 ${bbTime(z.sec)}${z.best ? '，刷新最快紀錄 🎉' : ''}` : `對 ${right}／${all} 格，紅色的再想想`}</b></div>` : ''}
    <div class="bbrow mt"><button class="btn btn-primary" onclick="bbPTCheck()">檢查</button>${z.chk && right < all ? `<button class="btn btn-line" onclick="bbPTClearWrong()">只重填錯的</button>` : ''}<button class="btn btn-line" onclick="bbPTStart()">全部重來</button></div>`;
}
function bbPTIn(el){ const z = ST.bbpt; if (!z.t0) z.t0 = Date.now(); z.v[el.dataset.k] = el.value.trim(); if (z.chk){ el.classList.remove('ok', 'ng'); } }
function bbPTNext(k){ const ins = [...document.querySelectorAll('.bbpt input')], i = ins.findIndex(x => x.dataset.k === k);
  const order = ins.slice(i + 1).concat(ins.slice(0, i)).find(x => !x.value || x.classList.contains('ng')); if (order) order.focus(); }
function bbPTCheck(){ const z = ST.bbpt; z.chk = true; const G = BB.table;
  const allok = G.every(g => g.els.every(e => z.v[g.g + e.p] === e.s));
  if (allok){ z.sec = Math.max(1, Math.round((Date.now() - (z.t0 || Date.now())) / 1000)); z.best = !BBS.pt.best || z.sec < BBS.pt.best; if (z.best){ BBS.pt.best = z.sec; bbSave(); } }
  const y = window.scrollY; render(); window.scrollTo(0, y); }
function bbPTClearWrong(){ const z = ST.bbpt; BB.table.forEach(g => g.els.forEach(e => { if (z.v[g.g + e.p] !== e.s) delete z.v[g.g + e.p]; })); z.chk = false; render();
  const f = [...document.querySelectorAll('.bbpt input')].find(x => !x.value); if (f) f.focus(); }
// ---------- 列印（A4 空白卷／答案卷） ----------
function bbPrint(i, ans){
  const s = BB.sheets[i], bl = (t, ans) => esc(t).replace(/【(.+?)】/g, (m, a) => ans ? `【<span class="bbr">${a}</span>】` : '【<u></u>】').replace(/\n/g, '<br>');
  let body = '';
  if (s.k === 't'){
    const G = BB.table;
    body = `<table class="bbp"><tr><th></th>${G.map(g => `<th>${g.g}</th>`).join('')}</tr>${[1, 2, 3, 4, 5, 6, 7].map(p => `<tr><th>${p}</th>${G.map(g => { const e = g.els.find(x => x.p === p);
      return e ? `<td>${e.n}【${ans ? `<span class="bbr">${e.s}</span>` : '&emsp;&emsp;'}】</td>` : '<td style="background:#eee"></td>'; }).join('')}</tr>`).join('')}</table>`;
  } else {
    body = s.ids.map((id, k) => `<div class="bbl">${k + 1}. ${bl(Q_BY_ID[id].full, ans)}</div>`).join('');
  }
  const head = s.pts ? `每格 ${s.pts} 分，總分 ${s.total}，${s.pas} 分以下罰寫＋補考` : '';
  let box = document.getElementById('hprint'); if (!box){ box = document.createElement('div'); box.id = 'hprint'; document.body.appendChild(box); }
  box.innerHTML = `<div class="hpbar noprint"><b>列印預覽</b><span class="muted small">${esc(s.name)}${ans ? '（答案）' : ''}</span><span style="flex:1"></span><button class="btn btn-primary btn-sm" onclick="hpPrint(this)">🖨 列印</button><button class="btn btn-line btn-sm" onclick="document.getElementById('hprint').remove();document.body.classList.remove('hprinting')">關閉</button></div>
    <div class="hpage"><div class="ph"><b>第六章必背：${esc(s.name)}${ans ? '（答案）' : ''}</b><span>班級：＿＿＿　座號：＿＿＿　姓名：＿＿＿＿＿＿</span></div>
    ${head ? `<div class="muted small" style="margin:1mm 0 2mm">${head}</div>` : ''}${body}</div>`;
  document.body.classList.add('hprinting'); window.scrollTo(0, 0);
}
/*BB-JS-END*/
"""


def main():
    h = open(P, encoding='utf-8').read()
    # CSS
    h = re.sub(r'\n/\*BB-CSS\*/.*?/\*BB-CSS-END\*/\n', '\n', h, flags=re.S)
    i = h.index('</style>'); h = h[:i] + CSS + h[i:]
    # JS：放在 render() 定義之前
    h = re.sub(r'\n/\*BB-JS\*/.*?/\*BB-JS-END\*/\n', '\n', h, flags=re.S)
    i = h.index('function render(){'); h = h[:i] + JS.lstrip('\n') + '\n' + h[i:]
    # 路由
    if 'bb: renderBB' not in h:
        h = h.replace('paperview: renderPaperView }[ST.view]', 'paperview: renderPaperView, bb: renderBB }[ST.view]', 1)
    # 單元首頁：第六章多一張卡
    tag = '<!--BB-TILE-->'
    if tag not in h:
        anchor = "    ${(() => { const ps = papersOf(u); return ps.length ?"
        assert h.count(anchor) == 1, 'anchor'
        h = h.replace(anchor, "    ${u.id === 'phy-6' && window.SCI_BB ? `" + tag + "<button class=\"card mt weakcard\" onclick=\"go('bb',{bbv:'menu'})\"><span class=\"ico\">🧠</span><span style=\"flex:1;text-align:left\"><b>第六章必背</b><br><span class=\"muted small\">閃卡・化學式組合・互動週期表・原卷填空 7 張</span></span><span class=\"muted\">›</span></button>` : ''}\n" + anchor, 1)
    # 填空提示文字：必背題不是計算題
    old = '<div class="tip">✏️ 這是計算題：先在紙上或用「手寫畫記」算好，再看答案。</div>'
    if old in h:
        h = h.replace(old, '<div class="tip">${q.bb ? \'✏️ 先在紙上或用「手寫畫記」寫出每個【　】的答案，再看答案。\' : \'✏️ 這是計算題：先在紙上或用「手寫畫記」算好，再看答案。\'}</div>', 1)
    open(P, 'w', encoding='utf-8').write(h)
    print('science/app.html 已加入第六章必背')


if __name__ == '__main__':
    main()
