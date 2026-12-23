#!/usr/bin/env python3
"""列印整份考卷（照原卷：A4 直式兩欄、大題配分、題組框、答案括號、填充底線、計算留白）。可重複執行。
  python3 tools/examprint.py [math ...]
配分表：tools/units/examsecs.py；只有列在表裡的考卷才有列印按鈕。
自己量高度分頁（.xpage 固定 A4），不靠瀏覽器分欄。iPad／主畫面 App 產生 PDF；電腦直接 window.print()。"""
import json, re, runpy, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECS = runpy.run_path(R + '/tools/units/examsecs.py')['SECS']
CSS = r"""/*XP-CSS*/
@font-face{font-family:"ExamSerif";src:url(../lib/exam-serif.woff2) format("woff2");font-display:block}
.xpage{position:relative;box-sizing:border-box;width:210mm;height:296.5mm;margin:1rem auto;background:#fff;color:#000;overflow:hidden;font-family:"Times New Roman","Songti TC","ExamSerif",serif;line-height:1.52;text-align:left}
.xpage *{box-sizing:border-box}
.xhd{position:absolute;left:10mm;right:10mm;top:9mm;height:14mm;border-bottom:.5mm solid #000;display:flex;align-items:flex-end;gap:4mm;padding-bottom:1.6mm;font-size:10pt}
.xhd b{font-size:14pt;flex:1;font-family:"PingFang TC","Noto Sans CJK TC","Microsoft JhengHei",sans-serif;line-height:1.25}
.xhd span{white-space:nowrap}
.xcol{position:absolute;width:91.5mm}
.xcol.c0{left:10mm}.xcol.c1{left:108.5mm}
.xmid{position:absolute;left:105mm;border-left:.25mm dashed #777}
.xft{position:absolute;left:0;right:0;bottom:5mm;text-align:center;font-size:8.5pt}
.xb{display:flow-root;padding-bottom:.32em}
.xs{font-weight:700;padding-top:.25em}
.xq{position:relative;padding-left:4.6em}.xq.nf{padding-left:1.7em}
.xq .xno{position:absolute;left:0;top:0;white-space:nowrap}
.xq .xno i{font-style:normal;display:inline-block;width:1.9em;text-align:center}
.xq .xno u{text-decoration:none;display:inline-block;width:1.65em;text-align:right}.xq.nf .xno u{width:1.3em}
.xt{white-space:pre-line}
.xo{display:grid;gap:0 .8em}.xo>span{display:block;padding-left:1.55em}.xo>span>em{font-style:normal;display:inline-block;width:1.55em;margin-left:-1.55em}
.xo.run{display:block}.xo.run>span{display:inline;padding:0;margin-right:.9em}.xo.run>span>em{width:auto;margin:0 .1em 0 0}
.xim{display:block;margin:.2em 0;max-width:100%}.xim.fr{float:right;margin:.1em 0 .2em .6em}
.xbox{border:.3mm solid #000;padding:.35em .6em;margin:.1em 0 .2em;display:flow-root;white-space:pre-line}
.xfig{border:.2mm solid #888;padding:.2em .5em;margin:.2em 0;white-space:pre-line}
.xbl{display:inline-block;min-width:5em;border-bottom:.25mm solid #000;text-align:center;line-height:1.25;padding-bottom:.3em}
.xr,.xr .katex{color:#d0021b!important;font-weight:700}
.xe{white-space:pre-line;font-size:.94em;padding-left:1.7em;color:#123c69}.xe.last{padding-bottom:.5em}
.xsrc{font-size:.78em;color:#555;white-space:nowrap}
.xpage .katex{font-size:1.04em}.xpage .mfig{float:right;width:40mm;margin:0 0 .3em .6em;padding:0;border:0;background:none;text-align:center;line-height:1.2;font-size:.85em}.xpage .mfig svg{width:100%;max-height:44mm;height:auto}
.xtwo{display:grid;grid-template-columns:1fr 1fr}
.xmeas{position:absolute;left:-9999px;top:0;height:auto;overflow:visible;margin:0}
#hprint .xwrap{overflow-x:auto}
@media print{@page xp{size:A4;margin:0}body.hprinting.xprint{page:xp;margin:0;padding:0}body.hprinting.xprint .xpage{page:xp;margin:0;break-after:page;page-break-after:always}body.hprinting.xprint .xpage:last-child{break-after:auto;page-break-after:auto}}
/*XP-CSS-END*/
"""
JS = r"""
/*XP-JS*/
// 列印整份考卷：照原卷排版（tools/examprint.py 產生，勿直接改）
const XP_SECS = __SECS__, XP_SUBJ = '__SUBJ__', XP_NAME = '__NAME__';
const XP_SAME = __SAME__, xpSame = x => XP_SAME[x] || x;   // 同一題組重複截的同一張圖
const xpMath = el => { if (typeof renderMath === 'function') renderMath(el); };
const xpAns = q => (Array.isArray(q.a) ? q.a : [q.a]).map(k => 'ABCDE'[k]).join('');
const xpFill = q => q.fill || !(q.o || []).length;
function xpBlanks(q, ans){   // ＿＿ → 底線；解析版把答案寫在線上（空格數和答案數對得起來才填）
  let t = qh(q.pq || q.q); const n = (t.match(/＿+/g) || []).length;
  let A = null;
  if (ans && n){ if (n === 1) A = [q.ans]; else { const p = String(q.ans).split(/\s*[(（]\d+[)）]\s*/).filter(x => x.trim()); if (p.length === n) A = p.map(x => x.replace(/[\s　]+$/, '')); } }
  let i = 0; t = t.replace(/＿+/g, x => { const w = q.pq && x.length === 2 && !/【/.test(t) ? ' style="min-width:3.4em"' : x.length > 2 ? ` style="min-width:${Math.min(x.length * (q.pq ? 1.35 : 1), 26)}em;max-width:100%"` : ''; return A ? `<span class="xbl xr"${w}>${A[i++]}</span>` : `<span class="xbl"${w}>&nbsp;</span>`; });
  return { t, done: !!A };
}
function xpImg(id){ return `<img class="xim" src="img/${id}.jpg" alt="">`; }
function xpQ(q, no, ans, o){
  const f = xpFill(q), b = f ? xpBlanks(q, ans) : { t: qh(q.q) };
  const body = `<div class="xno">${f ? '' : `(<i class="${ans ? 'xr' : ''}">${ans ? xpAns(q) : ''}</i>)`}<u>${no}.</u></div>
    ${q.img && !o.noimg ? xpImg(q.img) : ''}${q.fh || ''}<div class="xt">${b.t}${o.src ? ` <span class="xsrc">〔${esc(o.src)}〕</span>` : ''}</div>
    ${q.fig ? `<div class="xfig">${esc(q.fig)}</div>` : ''}
    ${f || q.o.every((t, k) => String(t).replace(/[()（）\s]/g, '') === 'ABCDE'[k]) ? '' : `<div class="xo">${q.o.map((t, k) => `<span><em>(${'ABCDE'[k]})</em>${qh(t)}</span>`).join('')}</div>`}
    ${o.calc ? `<div>【解】${ans ? `<span class="xr">${q.ans}</span>` : ''}</div>` : (f && !b.done && (ans || !/＿/.test(q.pq || q.q)) ? (ans ? `<div class="xr">答：${q.ans}</div>` : '<div>答：<span class="xbl" style="min-width:70%">&nbsp;</span></div>') : '')}`;
  return { h: `<div class="xq${f ? ' nf' : ''}">${body}</div>`, gap: ans ? 0 : o.calc ? 1 : (f && !q.pq ? .2 : 0) };
}
function xpBlocks(items, ans){   // items: [{sec}] 或 [{q,no,calc,src}]；keep＝不可和下一塊分開
  const B = [];
  items.forEach((it, i) => {
    if (it.sec){ B.push({ h: `<div class="xs">${esc(it.sec)}</div>`, keep: 1 }); return; }
    const q = it.q; let noimg = false;
    if (q.ctx){
      let a = i; while (a && items[a - 1].q && items[a - 1].q.ctx === q.ctx) a--;
      let z = i; while (items[z + 1] && items[z + 1].q && items[z + 1].q.ctx === q.ctx) z++;
      noimg = z > a && !!q.img && items.slice(a, z + 1).every(x => xpSame(x.q.img) === xpSame(q.img));
      if (a === i) B.push({ h: `<div>※ ${/^參考選項/.test(q.ctx) ? '請依句意選填' : '請閱讀下列敘述，回答'}第 ${it.no}${z > a ? `～${items[z].no}` : ''} 題：</div><div class="xbox">${noimg ? xpImg(xpSame(q.img)) : ''}${esc(q.ctx)}</div>`, keep: 1 });
    }
    if ((it.prev || []).length) B.push({ h: `<div class="xbox"><b>前面的題目（下一題要接著看）</b>${it.prev.map(p => `<div>${p.ctx && p.ctx !== q.ctx ? esc(p.ctx) + '<br>' : ''}${p.img ? xpImg(p.img) : ''}${qh(p.q)}${p.fig ? `<div class="xfig">${esc(p.fig)}</div>` : ''}${p.fh || ''}${(p.o || []).length ? '<br>' + p.o.map((t, k) => `(${'ABCDE'[k]}) ${qh(t)}`).join('　') : ''}</div>`).join('')}</div>`, keep: 1 });
    if (it.cols && !ans){ if (it.skip) return; const nx = items[i + 1], two = nx && nx.cols; if (two) nx.skip = 1; B.push({ h: `<div class="xtwo">${xpQ(q, it.no, 0, {}).h}${two ? xpQ(nx.q, nx.no, 0, {}).h : ''}</div>` }); return; }
    const r = xpQ(q, it.no, ans, { calc: it.calc, src: it.src, noimg });
    B.push({ h: r.h, gap: r.gap, keep: ans ? 1 : 0 });
    if (ans){ const L = String(q.e || '').split('\n').filter(x => x.trim()); if (!L.length) B[B.length - 1].keep = 0;
      L.forEach((x, k) => B.push({ h: `<div class="xe${k === L.length - 1 ? ' last' : ''}">${k ? '' : '<b>解析　</b>'}${qh(x).replace(/★/g, '<b>★</b>')}</div>` })); }
  });
  return B;
}
// 產生 PDF 的 html2canvas 畫不出 KaTeX 的根號（內嵌 SVG）→ 先轉成圖片，否則 √7 會印成 7
async function xpRoots(m){
  for (const v of m.querySelectorAll('.sqrt svg')){
    const h = v.parentNode, r = h.getBoundingClientRect(), fs = parseFloat(getComputedStyle(h).fontSize), vb = (v.getAttribute('viewBox') || '').split(' ').map(Number);
    if (!r.width || !r.height || vb.length < 4) continue;
    const H = parseFloat(v.getAttribute('height')) * fs || r.height, d = v.querySelector('path').getAttribute('d'), k = 8;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${r.width * k}" height="${H * k}" viewBox="0 0 ${vb[3] * r.width / H} ${vb[3]}"><path d="${d}" fill="${getComputedStyle(h).color}"/></svg>`;
    const im = new Image(); im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    try { await im.decode(); } catch (e) { continue; }
    const c = document.createElement('canvas'); c.width = r.width * k; c.height = H * k; c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
    const o = document.createElement('img'); o.src = c.toDataURL(); o.className = 'xroot'; o.style.cssText = `position:absolute;left:0;top:0;max-width:none;width:${r.width / fs}em;height:${H / fs}em`;
    v.replaceWith(o);
  }
}
const XP_MM = 96 / 25.4, XP_TOP = 26, XP_TOP2 = 10, XP_BOT = 286;   // 內容區（mm）
function xpFlow(B, g){   // 依量好的高度分欄分頁
  const cols = [[]]; let y = 0; const H = c => (XP_BOT - (c < 2 ? XP_TOP : XP_TOP2)) * XP_MM;
  for (let i = 0; i < B.length;){
    let j = i, h = 0; do { h += B[j].ht + (B[j].gap || 0) * g * XP_MM; } while (B[j++].keep && j < B.length);
    if (y && y + h > H(cols.length - 1)){ cols.push([]); y = 0; }
    for (; i < j; i++){
      const bh = B[i].ht + (B[i].gap || 0) * g * XP_MM;
      if (y && y + bh > H(cols.length - 1) + 1){ cols.push([]); y = 0; }
      cols[cols.length - 1].push(i); y += bh;
    }
  }
  return cols;
}
async function xpRender(title, items, ans, opt){
  opt = opt || {};
  let box = document.getElementById('hprint'); if (!box){ box = document.createElement('div'); box.id = 'hprint'; document.body.appendChild(box); }
  const close = "document.getElementById('hprint').remove();document.body.classList.remove('hprinting','xprint')";
  box.innerHTML = `<div class="hpbar noprint"><b>列印預覽</b><span class="muted small" id="xpinfo">排版中…</span><span style="flex:1"></span><button class="btn btn-primary btn-sm" id="xpbtn" disabled onclick="xpPrint(this)">🖨 列印</button><button class="btn btn-line btn-sm" onclick="${close}">關閉</button></div><div class="xwrap" id="xwrap"></div>`;
  document.body.classList.add('hprinting', 'xprint'); window.scrollTo(0, 0);
  const B = xpBlocks(items, ans), m = document.createElement('div'); m.className = 'xpage xmeas';
  m.innerHTML = `<div class="xcol c0" style="position:static">${B.map(b => `<div class="xb">${b.h}</div>`).join('')}</div>`; box.appendChild(m);
  const tw = document.createTreeWalker(m, 4); while (tw.nextNode()) if (tw.currentNode.data.includes('\\frac')) tw.currentNode.data = tw.currentNode.data.replace(/\\frac/g, '\\dfrac');
  xpMath(m);
  m.style.fontSize = '10pt';
  await xpRoots(m);
  try { await document.fonts.load('10pt ExamSerif', '國'); } catch (e) {}
  await Promise.all([...m.querySelectorAll('img')].map(im => im.complete ? 0 : new Promise(r => { im.onload = im.onerror = r; })));
  try { await document.fonts.ready; } catch (e) {}
  const W = 91.5 * XP_MM;
  m.querySelectorAll('img.xim').forEach(im => { const w = im.naturalWidth / 220 * 25.4 * .785 * XP_MM; if (!w) return; const fr = w <= W * .56; im.style.width = Math.min(w, W * (fr ? .46 : .84)) + 'px'; if (fr) im.classList.add('fr'); });
  const el = [...m.querySelectorAll('.xb')], ops = [...m.querySelectorAll('.xo')];
  const measure = f => {
    m.style.fontSize = f + 'pt';
    ops.forEach(o => { o.style.gridTemplateColumns = 'repeat(4,max-content)'; });
    const wi = ops.map(o => [Math.max(...[...o.children].map(c => c.getBoundingClientRect().width)), o.parentNode.clientWidth - parseFloat(getComputedStyle(o.parentNode).paddingLeft), (o.parentNode.querySelector('img.fr') || {}).offsetWidth || 0, o.children.length]);
    ops.forEach((o, i) => { const [w, c, fl, n] = wi[i], av = c - fl - (fl ? f : 0), gp = f * 1.07; o.style.gridTemplateColumns = (w + gp) * n - gp <= av ? `repeat(${n},minmax(0,1fr))` : w * 2 + gp <= av ? 'repeat(2,minmax(0,1fr))' : 'minmax(0,1fr)'; });
    el.forEach((e, i) => { B[i].ht = e.getBoundingClientRect().height; });
  };
  const pages = g => Math.ceil(xpFlow(B, g).length / 2);
  let f = 9.5, g = 0;
  if (opt.hist){ f = 10; measure(f); g = ans ? 0 : 40; }
  else if (!ans){
    const G0 = 32; let P = 2; f = 0;   // 計算題至少留 32mm；字最小 8.2pt；放不下先把選項改成接著排（像原卷國文），再不行才加一頁
    const tryP = () => { for (let t = 10.5; t >= 8.2; t -= .23){ measure(t); if (pages(G0) <= P) return f = t; } return 0; };
    if (!tryP()){ ops.forEach(o => o.classList.add('run')); if (!tryP()){ ops.forEach(o => o.classList.remove('run')); for (P = 3; !tryP(); P++); } }
    measure(f); P = pages(G0); g = G0;
    if (B.some(b => b.gap)) while (g < 95 && pages(g + 2) <= P) g += 2;   // 剩下的空白平均留給計算、填充
  } else measure(f);
  const cols = xpFlow(B, g), np = Math.ceil(cols.length / 2);
  let html = '';
  for (let p = 0; p < np; p++){
    const top = p ? XP_TOP2 : XP_TOP;
    html += `<div class="xpage" style="font-size:${f}pt">${p ? '' : `<div class="xhd"><b${title.length > 22 && !ans ? ' style="font-size:11.5pt"' : ''}>${esc(title)}${ans ? '　解析' : ''}</b>${ans ? '' : '<span>＿＿年＿＿班＿＿號</span><span>姓名：＿＿＿＿＿＿</span>' + (opt.hist ? '' : '<span>得分：＿＿＿</span>')}</div>`}<div class="xmid" style="top:${top}mm;height:${XP_BOT - top}mm"></div><div class="xcol c0" style="top:${top}mm"></div><div class="xcol c1" style="top:${top}mm"></div><div class="xft">第 ${p + 1} 頁／共 ${np} 頁</div></div>`;
  }
  const wrap = document.getElementById('xwrap'); if (!wrap) return; wrap.innerHTML = html;
  const cs = wrap.querySelectorAll('.xcol');
  cols.forEach((c, i) => c.forEach(k => { const e = el[k]; if (B[k].gap) e.style.paddingBottom = `calc(.32em + ${B[k].gap * g}mm)`; cs[i].appendChild(e); }));
  m.remove();
  document.getElementById('xpinfo').textContent = `A4 共 ${np} 頁`;
  const b = document.getElementById('xpbtn'); b.disabled = false; b.dataset.t = title + (ans ? ' 解析' : '');
  window._XP = { f, g, np, cols: cols.length };
}
let _xpFile = null;
async function xpPrint(btn){
  const ios = hpIsApp() || navigator.maxTouchPoints > 1;
  if (!ios && !window.HP_FORCE_PDF) return window.print();
  const t = btn.dataset.t.replace(/[\\/:*?"<>|]/g, ' ').trim();
  if (btn.dataset.ok){   // PDF 已產生：這一下才跳分享選單（iPad 規定要由點擊直接觸發）
    const f = _xpFile;
    if (navigator.canShare && navigator.canShare({ files: [f] })){ try { await navigator.share({ files: [f], title: t }); } catch (e) { if (e.name !== 'AbortError') alert('分享選單打不開，請再點一次。'); } }
    else { const a = document.createElement('a'); a.href = URL.createObjectURL(f); a.download = f.name; document.body.appendChild(a); a.click(); a.remove(); }
    return;
  }
  btn.disabled = true; const P = [...document.querySelectorAll('#xwrap .xpage')];
  try {
    await hpLoadLib(); let pdf = null;
    for (let i = 0; i < P.length; i++){
      btn.textContent = `產生 PDF 中…${i + 1}/${P.length}`;
      const mg = P[i].style.margin; P[i].style.margin = '0';
      const w = html2pdf().set({ margin: 0, image: { type: 'jpeg', quality: .95 }, html2canvas: { scale: 3, useCORS: true, backgroundColor: '#ffffff', scrollY: 0, scrollX: 0 }, jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' }, pagebreak: { mode: [] } }).from(P[i]);
      const c = await w.toCanvas().get('canvas'); P[i].style.margin = mg;
      const img = c.toDataURL('image/jpeg', .93);
      if (!pdf) pdf = await w.toPdf().get('pdf').then(p => { while (p.internal.getNumberOfPages() > 1) p.deletePage(2); return p; }); else pdf.addPage('a4', 'portrait');
      pdf.setPage(i + 1); pdf.addImage(img, 'JPEG', 0, 0, 210, 210 * c.height / c.width); c.width = c.height = 0;
    }
    _xpFile = new File([pdf.output('blob')], t + '.pdf', { type: 'application/pdf' });
    btn.dataset.ok = 1; btn.textContent = '✅ PDF 好了，點這裡列印／存檔';
  } catch (e) { console.error(e); btn.textContent = '🖨 列印'; alert('PDF 產生失敗，請確認網路後再試一次。'); }
  btn.disabled = false;
}
function xpLab(q){   // → [大題開頭, 題號]
  let t = String(q.no || ''), m = q.pk && t.match(/^(\D+?)\s*(\d+)$/); if (m) return [m[1], +m[2]];
  t = String(q.src || '').replace(/^.*?卷\s*\d+\s*(（.*?複習）)?\s*/, '');
  m = t.match(/^(.*?)\s*(\d+)\s*題?$/); return m ? [m[1].replace(/\s*第$/, '').replace(/\s*[(（][一二三四五][)）]\s*$/, '').trim() || '第', +m[2]] : ['', 0];
}
function xpItems(qs, S){
  const items = [], used = new Set();
  S.forEach(([k, h, op]) => { op = op || {}; const L = qs.map(q => [q, xpLab(q)]).filter(x => x[1][0] === k); if (!L.length) return;
    items.push({ sec: h }); L.sort((a, b) => a[1][1] - b[1][1]).forEach(([q, l]) => { used.add(q.id); items.push({ q, no: l[1], calc: op.calc, cols: op.cols }); }); });
  if (used.size !== qs.length) console.error('XP 題數不符', used.size, qs.length, qs.filter(q => !used.has(q.id)).map(q => q.src).slice(0, 3).join('|'));
  return items;
}
function xpPaper(key, ans){
  const p = papersOf(unitOf(ST.unit)).find(x => x.key === key), S = XP_SECS[key]; if (!p || !S) return;
  return xpRender(`${XP_SUBJ === 'social' ? unitOf(ST.unit).subject : XP_NAME}　${p.name}`, xpItems(p.qs, S), ans);
}
const xpBtns = p => XP_SECS[p.key] ? `<button class="btn btn-soft btn-sm" onclick="xpPaper('${p.key}',0)">🖨 列印整份考卷</button><button class="btn btn-soft btn-sm" onclick="xpPaper('${p.key}',1)">🖨 列印解析</button>` : '';
// 歷史錯題：同樣的原卷排版（依題型分大題、題號重編、標出處、不標配分）
const xpSrc = q => String(q.src || '').replace(/^考卷\s*/, '').replace(/^115\s*(上|年)?\s*/, '').replace(/社會2上/, '').replace(/^(翰林|金安)\s*([ABC])卷[・\s]*/, '$1$2 ').replace(/（[^）]*複習）/, '').replace(/\s*第\s*(\d+)\s*題/, ' 第$1題').trim();
function xpHist(L, ans){
  const T = [['選擇題', q => !xpFill(q)], ['填充題', q => xpFill(q) && !/計算/.test(q.src + q.no) && XP_SUBJ !== 'chinese'], ['計算題', q => xpFill(q) && XP_SUBJ !== 'chinese'], ['填寫題', () => true]];
  const seen = new Set(), items = []; let n = 0, s = 0;
  T.forEach(([t, f]) => { const G = L.filter(q => !seen.has(q.id) && f(q)); if (!G.length) return; G.forEach(q => seen.add(q.id));
    items.push({ sec: `${'一二三四'[s++]}、${t}（共 ${G.length} 題）` });
    G.forEach((q, i) => items.push({ q, no: ++n, calc: t === '計算題', src: xpSrc(q), prev: (q.prev || []).filter(id => !(i && G[i - 1].id === id)).map(id => Q_BY_ID[id]).filter(Boolean) })); });
  const d = new Date();
  return xpRender(`${XP_SUBJ === 'social' ? unitOf(ST.unit).subject : XP_NAME}　歷史錯題（${d.getMonth() + 1}/${d.getDate()}・${L.length} 題）`, items, ans, { hist: 1 });
}
/*XP-JS-END*/
"""
# 同一題組、重複截的同一張圖 → 印一次（人工看過）
SAME = {'h6-132-115B9': 'h6-115B9-1', 'g6-115B8-13': 'g6-65-115B8', 'g6-115B8-14': 'g6-68-115B8', 'g5-115B9-4': 'g5-133-115B9'}
for s in (sys.argv[1:] or [k for k in SECS]):
    f = f'{R}/{s}/app.html'; h = open(f, encoding='utf-8').read()
    h = re.sub(r'\n?/\*XP-JS\*/.*?/\*XP-JS-END\*/\n?', '\n', h, flags=re.S)
    h = re.sub(r'/\*XP-CSS\*/.*?/\*XP-CSS-END\*/\n?', '', h, flags=re.S)
    i = h.index('</script>', h.index('function renderQuiz(){'))
    h = h[:i] + JS.replace('__SECS__', json.dumps(SECS[s], ensure_ascii=False)).replace('__SUBJ__', s).replace('__SAME__', json.dumps(SAME if s == 'social' else {})).replace('__NAME__', {'math': '數學', 'science': '理化', 'social': '社會', 'chinese': '國文'}[s]) + h[i:]
    i = h.index('</style>'); h = h[:i] + CSS + h[i:]
    if '${xpBtns(p)}' not in h:
        a = """onclick="startPaper('${p.key}')">整份照題號做</button>"""; assert h.count(a) == 1, (s, h.count(a))
        h = h.replace(a, a + '${xpBtns(p)}')
    a = "function hPrint(withAns){\n  const L = hPicked(); if (!L.length) return;\n"   # 歷史錯題列印改走原卷排版
    if 'return xpHist(L, withAns);' not in h: assert h.count(a) == 1, s; h = h.replace(a, a + "  return xpHist(L, withAns);\n")
    open(f, 'w', encoding='utf-8').write(h); print(s, len(SECS[s]), '份卷')
