"""重點卡列印（四科共用，可重複執行）。

- 每張重點卡下方：🖨 列印這張卡（題目卷）／答案與解析
- 重點卡列表上方：🖨 勾選列印 → 勾選多張卡一起印
- 內容：重點整理（卡片欄位）＋這張卡全部題目；答案卷另外一份
- 數學、理化：題目放左半邊、右半邊整欄空白寫算式（CALC=true）
沿用 histpatch 的 #hprint 全螢幕預覽與 A4 列印 CSS，所以要先套 histpatch。
用法：python3 tools/cardprint.py
"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CALC = {'math': True, 'science': True, 'social': False, 'chinese': False}

JS = r"""/*CPRINT-JS*/
const CP_CALC = __CALC__;
let CP_SEL = new Set();
const cpQs = (u, c) => u.questions.filter(q => q.c === c.id && (typeof inCard !== 'function' || inCard(q)));
function cpPrint(cids, withAns){
  const u = unitOf(ST.unit), cs = cids.map(id => u.concepts.find(c => c.id === id)).filter(Boolean);
  if (!cs.length) return;
  const d = new Date(), ds = `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()}`;
  const fmt = t => esc(t || '').replace(/\n/g, '<br>');
  let n = 0, total = 0;
  const body = cs.map(c => {
    const cd = c.card || {}, qs = cpQs(u, c); total += qs.length;
    const head = `<div class="pu">${esc(c.name)}<span class="cplv">${esc(c.level || '')}・${qs.length} 題</span></div>`;
    const notes = withAns ? '' : `<div class="cpnote">${Object.keys(cd).filter(k => k !== '標示' && cd[k]).map(k => `<div><b>${esc(k)}</b>　${cd[k]}</div>`).join('')}
      ${(c.imgs || []).map(m => `<img src="img/${m}.jpg" alt="">`).join('')}</div>`;
    const items = qs.map(q => { n++;
      if (withAns) return `<div class="pq"><div class="pn">${n}.</div><div class="pb"><div class="pa">答案：${hAnsTxt(q)}</div>
        <div class="pe">${fmt(q.e).replace(/★/g, '<b>★</b>')}</div><div class="ps">出處：${esc(q.src || '')}</div></div></div>`;
      const prev = typeof prevBox === 'function' ? prevBox(q) : '';
      const main = `${prev ? `<div class="pprev">${prev}</div>` : ''}${q.ctx ? `<div class="pctx">${fmt(q.ctx)}</div>` : ''}
        <div class="pt">${fmt(q.q)}</div>${q.fig ? `<div class="pfig">${fmt(q.fig)}</div>` : ''}
        ${q.img ? `<div class="pimg"><img src="img/${q.img}.jpg" alt=""></div>` : ''}${q.fh || ''}
        ${(q.o || []).length && !q.fill ? `<div class="po">${q.o.map((t, k) => `<span>(${'ABCDE'[k]}) ${esc(t)}</span>`).join('')}</div>` : (CP_CALC ? '<div class="pt">答：</div>' : '<div class="pfill">答：</div>')}`;
      return CP_CALC ? `<div class="pq cpcalc"><div class="cpL"><div class="pn">${n}.</div><div class="pb">${main}</div></div><div class="cpR"></div></div>`
                     : `<div class="pq"><div class="pn">${n}.</div><div class="pb">${main}</div></div>`;
    }).join('');
    return head + notes + items;
  }).join('');
  const title = `${esc(u.subject || '')} ${esc((u.chapter || '') + ' ' + (u.title || ''))}・重點卡${withAns ? '・答案與解析' : ''}`;
  let box = document.getElementById('hprint'); if (!box){ box = document.createElement('div'); box.id = 'hprint'; document.body.appendChild(box); }
  box.innerHTML = `<div class="hpbar noprint"><b>列印預覽</b><span class="muted small">${cs.length} 張卡・${total} 題</span><span style="flex:1"></span><button class="btn btn-primary btn-sm" onclick="window.print()">🖨 列印</button><button class="btn btn-line btn-sm" onclick="document.getElementById('hprint').remove();document.body.classList.remove('hprinting')">關閉</button></div>
    <div class="hpage${CP_CALC && !withAns ? ' cpwide' : ''}"><div class="ph"><b>${title}</b><span>${ds}・${cs.length} 張卡・共 ${total} 題</span>${withAns ? '' : '<span>姓名：＿＿＿＿＿＿</span>'}</div>${body}</div>`;
  document.body.classList.add('hprinting');
  if (typeof renderMath === 'function') renderMath(box);
  window.scrollTo(0, 0);
}
function renderCPrint(){
  setTitle('勾選重點卡列印', 'cards');
  const u = unitOf(ST.unit);
  const row = c => `<label class="hq ${CP_SEL.has(c.id) ? 'sel' : ''}" style="display:flex;gap:.6rem;align-items:center"><input type="checkbox" ${CP_SEL.has(c.id) ? 'checked' : ''} onchange="CP_SEL.has('${c.id}')?CP_SEL.delete('${c.id}'):CP_SEL.add('${c.id}');renderCPrint()">
    <span style="flex:1"><b>${esc(c.name)}</b></span><span class="chip lv-${c.level}">${c.level}</span><span class="muted small">${cpQs(u, c).length} 題</span></label>`;
  const nq = u.concepts.filter(c => CP_SEL.has(c.id)).reduce((s, c) => s + cpQs(u, c).length, 0);
  $('#app').innerHTML = `<div class="card hbar"><div class="row"><b>已勾 ${CP_SEL.size} 張・${nq} 題</b><span style="flex:1"></span>
      <button class="btn btn-line btn-sm" onclick="CP_SEL=new Set(unitOf(ST.unit).concepts.map(c=>c.id));renderCPrint()">全選</button>
      <button class="btn btn-line btn-sm" onclick="CP_SEL=new Set();renderCPrint()">全不選</button></div>
    <div class="row mt"><button class="btn btn-primary btn-sm" ${CP_SEL.size ? '' : 'disabled'} onclick="cpPrint(unitOf(ST.unit).concepts.filter(c=>CP_SEL.has(c.id)).map(c=>c.id),false)">🖨 印題目${CP_CALC ? '（右半邊留計算空間）' : ''}</button>
      <button class="btn btn-line btn-sm" ${CP_SEL.size ? '' : 'disabled'} onclick="cpPrint(unitOf(ST.unit).concepts.filter(c=>CP_SEL.has(c.id)).map(c=>c.id),true)">🖨 印答案與解析</button></div></div>
    <div class="card mt">${u.concepts.map(row).join('')}</div>`;
}
{ const _rc = renderCards; renderCards = function(){ _rc(); $('#app').insertAdjacentHTML('afterbegin', `<div class="row" style="justify-content:flex-end"><button class="btn btn-line btn-sm" onclick="go('cprint')">🖨 勾選重點卡列印</button></div>`); }; }
{ const _rd = renderCard; renderCard = function(){ _rd(); $('#app').insertAdjacentHTML('beforeend', `<div class="row mt"><button class="btn btn-line btn-sm" style="flex:1" onclick="cpPrint(['${ST.concept}'],false)">🖨 列印這張卡${CP_CALC ? '（含計算空間）' : ''}</button><button class="btn btn-line btn-sm" style="flex:1" onclick="cpPrint(['${ST.concept}'],true)">🖨 答案與解析</button></div>`); }; }
/*CPRINT-JS-END*/
"""

CSS = r"""/*CPRINT-CSS*/
.hpage .cplv{font-weight:400;font-size:9.5pt;margin-left:.8rem;color:#555}
.hpage .cpnote{border:1px solid #999;border-radius:4px;padding:.35rem .6rem;margin:.2rem 0 .5rem;font-size:10.5pt;break-inside:avoid;page-break-inside:avoid}
.hpage .cpnote > div{margin:.12rem 0}.hpage .cpnote img{max-width:45%;max-height:50mm;margin:.2rem .3rem 0 0}
.hpage .cpcalc{display:grid;grid-template-columns:1fr 1fr;gap:0;margin:0;border-top:1px solid #bbb}
.hpage .cpcalc .cpL{display:flex;gap:.4rem;padding:.45rem .6rem .7rem 0;border-right:1px dashed #999;min-height:38mm}
.hpage .cpcalc .cpR{min-height:38mm}
.hpage .cpcalc .pimg img{max-width:95%}
.hpage .cpcalc .po{gap:.1rem 1rem}
/*CPRINT-CSS-END*/
"""


def strip(s, a, b):
    return re.sub(re.escape(a) + r'.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)


for subj, calc in CALC.items():
    p = ROOT / subj / 'app.html'
    s = p.read_text(encoding='utf-8')
    assert '/*HIST-JS-END*/' in s, f'{subj}: 先跑 histpatch.py'
    s = strip(s, '/*CPRINT-JS*/', '/*CPRINT-JS-END*/')
    s = strip(s, '/*CPRINT-CSS*/', '/*CPRINT-CSS-END*/')
    s = s.replace('/*HIST-JS-END*/\n', '/*HIST-JS-END*/\n' + JS.replace('__CALC__', 'true' if calc else 'false'), 1)
    s = s.replace('/*HIST-CSS-END*/\n', '/*HIST-CSS-END*/\n' + CSS, 1)
    if 'cprint: renderCPrint' not in s:
        s = s.replace('hist: renderHist,', 'hist: renderHist, cprint: renderCPrint,', 1)
    p.write_text(s, encoding='utf-8')
    print(subj, 'ok', s.count('/*CPRINT-JS*/'), s.count('cprint: renderCPrint'))
