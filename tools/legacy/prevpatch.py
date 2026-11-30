import sys
for f in sys.argv[1:]:
    s=open(f).read()
    if 'function prevBox(' in s: print('skip',f); continue
    a="DATA.forEach(u => u.questions.forEach(q => { q.unit = u.id; Q_BY_ID[q.id] = q; }));"
    assert a in s, f
    s=s.replace(a, a+'''
// 「承上題」：記下前面相關的題目，單獨出題時一起顯示
const CHAIN_RE = /^\\s*承(上題|上文|前題|第\\s*\\d+\\s*題)/;
DATA.forEach(u => u.questions.forEach((q, i) => {
  if (!CHAIN_RE.test(q.q || '')) return;
  const m = (q.q.match(/^\\s*承第\\s*(\\d+)\\s*題/) || [])[1];
  const chain = []; let j = i - 1;
  while (j >= 0){
    const p = u.questions[j];
    if (p.src && q.src && p.pk !== q.pk && p.st !== q.st) break;
    chain.unshift(p.id);
    if (m ? String(p.no || '').endsWith(m) || /\\(?一\\)?\\s*1$|題組.*\\b1$/.test(p.src || '') : !CHAIN_RE.test(p.q || '')) break;
    j--;
  }
  q.prev = chain;
}));''',1)
    a="      ${q.ctx ? `<div class=\"ctx\"><span class=\"lb\">題組資料</span>${esc(q.ctx)}</div>` : ''}\n      <div class=\"qtext\">"
    n=s.count(a); assert n>=1, f
    s=s.replace(a,"      ${prevBox(q)}\n"+a)
    s=s.replace("function showHint(){",'''function prevBox(q){
  if (!q.prev || !q.prev.length) return '';
  const ps = q.prev.map(id => Q_BY_ID[id]).filter(Boolean);
  if (!ps.length) return '';
  const ctxShown = ps.some(p => p.ctx && p.ctx === q.ctx);
  return `<details class="prevbox" open><summary>📎 前面的題目（這題要接著看）</summary>${ps.map(p => `
    ${p.ctx && !ctxShown && p.ctx !== q.ctx ? `<div class="ctx small"><span class="lb">題組資料</span>${esc(p.ctx)}</div>` : ''}
    <div class="pq">${esc(p.q)}</div>
    ${p.fig ? `<div class="fig small"><span class="lb">圖表內容</span>${esc(p.fig)}</div>` : ''}
    ${p.img ? `<div class="qimg"><img src="img/${p.img}.jpg" alt="" onclick="zoom(this.src)" onload="setupInk()"></div>` : ''}${p.fh || ''}
    ${(p.o || []).length ? `<div class="po small">${p.o.map((t, k) => `(${'ABCDE'[k]}) ${esc(t)}`).join('　')}</div>` : ''}`).join('<hr class="pdiv">')}</details>`;
}
function showHint(){''',1)
    s=s.replace('</style>','.prevbox{background:#f6f1ec;border:1px dashed var(--line);border-radius:12px;padding:.55rem .8rem;margin:0 0 .8rem;font-size:.92rem}\n.prevbox summary{cursor:pointer;color:var(--muted);font-weight:600}\n.prevbox .pq{margin-top:.5rem;line-height:1.7}\n.prevbox .po{margin-top:.3rem;color:var(--ink-2)}\n.prevbox .pdiv{border:0;border-top:1px dashed var(--line);margin:.5rem 0}\n</style>',1)
    open(f,'w').write(s); print('patched',f,n)
