# 「看出處」手寫畫記：把 Drive 預覽（iframe）改成圖片＋畫布，可用 Apple Pencil／手指畫記，存在 iPad（localStorage INK:<檔案ID>）。
# 用法：python3 tools/inkpatch.py   （social、math、science 三頁一起改；可重複執行）
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS = r""".srcview iframe{display:block;width:100%;aspect-ratio:.72;max-height:85vh;border:1px solid var(--line);border-radius:12px;background:#fff;margin-top:.5rem}
/*INK-CSS*/.inkbar{display:flex;flex-wrap:wrap;gap:.3rem;align-items:center;margin-top:.5rem;position:sticky;top:0;z-index:5;background:var(--bg,#fff);padding:.3rem 0}
.inkbar button{border:1px solid var(--line);background:#fff;border-radius:999px;padding:.32rem .65rem;font-size:.92rem;line-height:1.1;cursor:pointer}
.inkbar button.on{background:var(--sage-deep);color:#fff;border-color:var(--sage-deep)}
.inkbar .dot{display:inline-block;width:.8rem;height:.8rem;border-radius:50%;vertical-align:-1px;margin-right:.2rem}
.inkwrap{overflow:auto;max-height:85vh;border:1px solid var(--line);border-radius:12px;background:#fff;margin-top:.3rem;-webkit-overflow-scrolling:touch}
.inkpage{position:relative;width:100%;transform-origin:0 0}
.inkpage img{display:block;width:100%;height:auto;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;pointer-events:none}
.inkpage canvas{position:absolute;left:0;top:0;width:100%;height:100%}
.inkwrap.draw canvas{touch-action:none}
.inkmsg{padding:1.2rem;text-align:center}/*INK-CSS-END*/"""

JS = r"""function toggleSrc(btn){
  const box = btn.closest('.srcpg'), v = box.querySelector('.srcview'), on = btn.classList.contains('on');
  box.querySelectorAll('button.on').forEach(b => b.classList.remove('on'));
  if (on) { v.innerHTML = ''; return; }
  btn.classList.add('on');
  srcInkOpen(v, btn.dataset.id);
}
/*INK-JS*/
/* ---------- 看出處：圖片＋手寫畫記（筆跡以頁寬為 1 的座標存，放大縮小都對得上） ---------- */
const SRCINK_COL = { r: '#c0392b', b: '#2c5d8f', y: '#f2c94c' };
function srcInkLoad(id){ try{ return JSON.parse(localStorage.getItem('INK:' + id) || '[]'); }catch(e){ return []; } }
function srcInkSave(id, s){ try{ if (s.length) localStorage.setItem('INK:' + id, JSON.stringify(s)); else localStorage.removeItem('INK:' + id); }catch(e){} }
function srcInkOpen(v, id){
  v.innerHTML = `<div class="inkbar">
      <button data-t="r" class="on"><span class="dot" style="background:${SRCINK_COL.r}"></span>紅筆</button>
      <button data-t="b"><span class="dot" style="background:${SRCINK_COL.b}"></span>藍筆</button>
      <button data-t="y"><span class="dot" style="background:${SRCINK_COL.y}"></span>螢光筆</button>
      <button data-t="e">🧽 橡皮擦</button>
      <button data-t="m">✋ 捲動</button>
      <button data-z="-1">－</button><button data-z="1">＋</button>
      <button data-a="undo">↩︎ 復原</button><button data-a="clear">🗑 清除</button>
      <button data-a="drive">原始預覽</button>
    </div>
    <div class="inkwrap draw"><div class="inkpage"><img alt="自修／講義出處" src="https://drive.google.com/thumbnail?id=${id}&sz=w2000"><canvas></canvas></div></div>
    <div class="small muted mt2">✏️ Apple Pencil 隨時可畫；選「✋ 捲動」時手指可捲動頁面。兩指可放大縮小。畫記存在這台 iPad 上。</div>`;
  const bar = v.querySelector('.inkbar'), wrap = v.querySelector('.inkwrap'), page = v.querySelector('.inkpage'),
        img = page.querySelector('img'), cv = page.querySelector('canvas'), ctx = cv.getContext('2d');
  let tool = 'r', zoom = 1, strokes = srcInkLoad(id), cur = null, pts = new Map(), pinch = null;
  function setZoom(z, cx, cy){
    const old = zoom; zoom = Math.max(1, Math.min(4, z));
    const sl = wrap.scrollLeft, st = wrap.scrollTop;
    page.style.width = (zoom * 100) + '%'; fit();
    if (cx != null){ const k = zoom / old; wrap.scrollLeft = (sl + cx) * k - cx; wrap.scrollTop = (st + cy) * k - cy; }
  }
  function fit(){
    const r = window.devicePixelRatio || 1, w = page.clientWidth, h = img.clientHeight || w * 1.46;
    cv.width = Math.round(w * r); cv.height = Math.round(h * r); ctx.setTransform(r * w, 0, 0, r * w, 0, 0); draw();
  }
  function line(s){
    if (!s.p || !s.p.length) return;
    ctx.save();
    if (s.t === 'y'){ ctx.globalAlpha = .38; ctx.globalCompositeOperation = 'multiply'; }
    ctx.strokeStyle = SRCINK_COL[s.t]; ctx.lineWidth = s.t === 'y' ? .022 : .0035; ctx.lineCap = ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(s.p[0][0], s.p[0][1]);
    if (s.p.length === 1) ctx.lineTo(s.p[0][0] + .0005, s.p[0][1]);
    for (let i = 1; i < s.p.length; i++) ctx.lineTo(s.p[i][0], s.p[i][1]);
    ctx.stroke(); ctx.restore();
  }
  function draw(){ ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cv.width, cv.height); ctx.restore(); strokes.forEach(line); if (cur) line(cur); }
  function pos(e){ const b = cv.getBoundingClientRect(); return [(e.clientX - b.left) / b.width, (e.clientY - b.top) / b.width]; }
  function erase(p){
    const n = strokes.length, R = .015 / zoom * 1.5;
    strokes = strokes.filter(s => !s.p.some(q => Math.hypot(q[0] - p[0], q[1] - p[1]) < R + (s.t === 'y' ? .011 : 0)));
    if (strokes.length !== n){ srcInkSave(id, strokes); draw(); }
  }
  const canDraw = e => e.pointerType === 'pen' || tool !== 'm';
  cv.addEventListener('pointerdown', e => {
    if (e.pointerType === 'touch'){ pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 2){ cur = null; draw(); const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: zoom }; return; } }
    if (!canDraw(e) || pinch) return;
    e.preventDefault(); cv.setPointerCapture(e.pointerId);
    const p = pos(e);
    if (tool === 'e') { cur = { erase: true }; erase(p); } else { cur = { t: tool === 'm' ? 'r' : tool, p: [p] }; draw(); }
  });
  cv.addEventListener('pointermove', e => {
    if (pts.has(e.pointerId)) pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pinch && pts.size === 2){
      e.preventDefault(); const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), w = wrap.getBoundingClientRect();
      setZoom(pinch.z * d / pinch.d, (a[0] + b[0]) / 2 - w.left, (a[1] + b[1]) / 2 - w.top); return;
    }
    if (!cur) return; e.preventDefault();
    const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e];
    if (cur.erase){ evs.forEach(x => erase(pos(x))); return; }
    evs.forEach(x => cur.p.push(pos(x))); draw();
  });
  const up = e => {
    pts.delete(e.pointerId); if (pts.size < 2) pinch = null;
    if (!cur) return;
    if (!cur.erase && cur.p.length){ cur.p = cur.p.map(q => [Math.round(q[0] * 1e4) / 1e4, Math.round(q[1] * 1e4) / 1e4]); strokes.push(cur); srcInkSave(id, strokes); }
    cur = null; draw();
  };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  bar.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return; e.stopPropagation();
    if (b.dataset.t){ tool = b.dataset.t; bar.querySelectorAll('[data-t]').forEach(x => x.classList.toggle('on', x === b)); wrap.classList.toggle('draw', tool !== 'm'); }
    else if (b.dataset.z) setZoom(zoom + (+b.dataset.z) * .5, wrap.clientWidth / 2, wrap.clientHeight / 2);
    else if (b.dataset.a === 'undo'){ strokes.pop(); srcInkSave(id, strokes); draw(); }
    else if (b.dataset.a === 'clear'){ if (strokes.length && confirm('清除這一頁的所有畫記？')){ strokes = []; srcInkSave(id, strokes); draw(); } }
    else if (b.dataset.a === 'drive'){ v.innerHTML = `<iframe src="https://drive.google.com/file/d/${id}/preview" title="自修／講義出處" loading="lazy"></iframe><div class="small muted mt2"><a href="#" onclick="event.preventDefault();srcInkOpen(this.closest('.srcview'),'${id}')">← 回到畫記模式</a>　<a href="https://drive.google.com/file/d/${id}/view" target="_blank" rel="noopener">在新分頁開啟</a></div>`; }
  });
  img.addEventListener('load', fit);
  img.addEventListener('error', () => { wrap.innerHTML = `<div class="inkmsg small muted">頁面載入失敗（需要網路）。<a href="https://drive.google.com/file/d/${id}/view" target="_blank" rel="noopener">在新分頁開啟</a></div>`; });
  window.addEventListener('resize', () => { if (cv.isConnected) fit(); });
  if (img.complete && img.naturalWidth) fit();
}
/*INK-JS-END*/"""

OLD_JS = re.compile(r"function toggleSrc\(btn\)\{.*?\n\}\n(?:/\*INK-JS\*/.*?/\*INK-JS-END\*/\n?)?", re.S)
OLD_CSS = re.compile(r"\.srcview iframe\{[^}]*\}(?:\n/\*INK-CSS\*/.*?/\*INK-CSS-END\*/)?", re.S)
for subj in ('social', 'math', 'science'):
    p = os.path.join(ROOT, subj, 'app.html'); s = open(p, encoding='utf8').read()
    s, n1 = OLD_CSS.subn(lambda m: CSS, s, count=1)
    s, n2 = OLD_JS.subn(lambda m: JS + '\n', s, count=1)
    assert n1 == 1 and n2 == 1, (subj, n1, n2)
    open(p, 'w', encoding='utf8').write(s)
    print(subj, 'ok')
