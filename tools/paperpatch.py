# 2026-12-18：考卷完整性（數學、理化、社會、國文頁，可重複執行）
# 1. 115 卷重複題（dup）與原題共用作答紀錄：STAT／WRONG／HIST／MARK 以「原題 id」存（Proxy 對應），
#    第一次開啟時把 dup id 底下的舊紀錄併進原題（備份在 <PFX>_BAK1218），之後任一邊作答兩邊都算。
# 2. 依考卷練習：每份卷顯示 未做／上次錯／上次對，按鈕「做未做的」「做上次錯的」「整份照題號做」，全部做過且都對 → ✅ 全部完成。
# 3. 整份解析：每題標 未做／✔ 上次對／✘ 上次錯。
import re, sys
PFX = {'math': 'MATH', 'science': 'SCI', 'social': 'SOCIAL', 'chinese': 'CHI'}

SHARE = r'''
/*SHARE-JS*/
// 115 卷重複題（q.dup）和原題是同一題：作答紀錄一律存在原題 id（2026-12-18）
const CID = id => { let q = Q_BY_ID[id], g = 0; while (q && q.dup && Q_BY_ID[q.dup] && g++ < 5) q = Q_BY_ID[q.dup]; return q ? q.id : id; };
function shareRec(obj, merge, key){
  let ch = false;
  Object.keys(obj).forEach(k => { const c = CID(k); if (c === k) return; obj[c] = obj[c] ? merge(obj[c], obj[k]) : obj[k]; delete obj[k]; ch = true; });
  if (ch && key) LS.set(key, obj);
  const K = k => typeof k === 'string' ? CID(k) : k;
  return new Proxy(obj, { get: (t, k) => t[K(k)], set: (t, k, v) => { t[K(k)] = v; return true; }, has: (t, k) => K(k) in t, deleteProperty: (t, k) => { delete t[K(k)]; return true; } });
}
(function(){ const P = '%PFX%';
  if (localStorage.getItem(P + '_BAK1218') == null){ try { localStorage.setItem(P + '_BAK1218', JSON.stringify({ stat: STAT, wrong: WRONG, hist: LS.get(P + '_HIST', {}), mark: LS.get(P + '_MARK', {}) })); } catch (e) {} }
})();
STAT = shareRec(STAT, (a, b) => { const l = [a.l, b.l].filter(x => x === 0 || x === 1); return { r: (a.r || 0) + (b.r || 0), n: (a.n || 0) + (b.n || 0), ...(l.length ? { l: l.includes(0) ? 0 : 1 } : {}) }; }, '%PFX%_STAT');
WRONG = shareRec(WRONG, (a, b) => ({ w: (a.w || 0) + (b.w || 0), s: Math.min(a.s || 0, b.s || 0), t: Math.max(a.t || 0, b.t || 0) }), '%PFX%_WRONG');
/*SHARE-JS-END*/
'''
SHARE_H = r'''
/*SHARE-H*/
HIST = shareRec(HIST, (a, b) => ({ ...b, ...a, w: (a.w || 0) + (b.w || 0), t: Math.max(a.t || 0, b.t || 0), f: Math.min(a.f || a.t || 9e15, b.f || b.t || 9e15), ...(a.old && b.old ? { old: 1 } : { old: undefined }) }), HK);
MARK = shareRec(MARK, (a, b) => ({ ...b, ...a }), MK);
/*SHARE-H-END*/
'''
PAPER_JS = r'''
/*PAPERST-JS*/
// 考卷每題狀態：未做／上次錯／上次對（以最近一次作答為準，和重點卡共用）
function paperSplit(qs){ const o = { todo: [], bad: [], ok: [] }; qs.forEach(q => { const l = lastOk(q.id); (l == null ? o.todo : l ? o.ok : o.bad).push(q); }); return o; }
function pvMark(id){ const l = lastOk(id); return l == null ? '<span class="pvm no">未做</span>' : l ? '<span class="pvm ok">✔ 上次對</span>' : '<span class="pvm bad">✘ 上次錯</span>'; }
/*PAPERST-JS-END*/
'''
PAPER_CSS = '''/*PAPERST-CSS*/
.pvm{font-size:.78rem;font-weight:700;padding:.1rem .5rem;border-radius:999px;white-space:nowrap}
.pvm.no{background:#ece6df;color:#7d7268}.pvm.ok{background:#e1ebe0;color:#4f6b52}.pvm.bad{background:#f3dfdc;color:#a0524a}
.pcnt{display:flex;gap:.4rem;flex-wrap:wrap;margin-top:.3rem}.pdone{color:#4f6b52;font-weight:700}
/*PAPERST-CSS-END*/
'''
CARD = r'''    const sp = paperSplit(p.qs), wr = p.qs.filter(q => WRONG[q.id]).length;
    const all = !sp.todo.length && !sp.bad.length;
    return `<div class="paper" style="cursor:default"><span class="ico" style="font-size:1.4rem">${p.key === 'boss' ? '👹' : '📄'}</span>
      <span style="flex:1"><b>${esc(p.name)}</b>${all ? ' <span class="pdone">✅ 全部完成</span>' : ''}<br><span class="muted small">${p.parts.length > 1 ? p.parts.map(x => `${esc(x.ch)} ${x.n} 題`).join('＋') + '・' : ''}共 ${p.qs.length} 題${wr ? `・錯題本 ${wr}` : ''}</span>
      <span class="pcnt"><span class="pvm no">未做 ${sp.todo.length}</span><span class="pvm bad">✘ 上次錯 ${sp.bad.length}</span><span class="pvm ok">✔ 上次對 ${sp.ok.length}</span></span>
      <span class="bar" style="display:block"><i style="width:${Math.round((p.qs.length - sp.todo.length) / p.qs.length * 100)}%"></i></span>
      <span class="row mt2" style="flex-wrap:wrap">${sp.todo.length ? `<button class="btn btn-primary btn-sm" onclick="startPaper('${p.key}','todo')">✏️ 做未做的 ${sp.todo.length} 題</button>` : ''}${sp.bad.length ? `<button class="btn btn-primary btn-sm" onclick="startPaper('${p.key}','bad')">✏️ 做上次錯的 ${sp.bad.length} 題</button>` : ''}<button class="btn btn-soft btn-sm" onclick="go('paperview',{pv:'${p.key}'})">📖 整份解析</button><button class="btn btn-line btn-sm" onclick="startPaper('${p.key}')">整份照題號做</button></span></span></div>`;
'''
START = r'''function startPaper(key, mode){
  const u = unitOf(ST.unit), p = papersOf(u).find(x => x.key === key);
  if (!p) return;
  if (mode){ const L = paperSplit(p.qs)[mode]; startQuiz(L, p.name + (mode === 'todo' ? '・未做的題目' : '・上次錯的題目'), 'papers'); }
  else startQuiz(p.qs, p.name, 'papers');
}'''

def patch(subj):
    path = f'{subj}/app.html'; s = open(path, encoding='utf-8').read()
    def cut(a, b):
        nonlocal s
        s = re.sub(re.escape(a) + r'.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)
    cut('\n/*SHARE-JS*/', '/*SHARE-JS-END*/'); cut('\n/*SHARE-H*/', '/*SHARE-H-END*/')
    cut('\n/*PAPERST-JS*/', '/*PAPERST-JS-END*/'); cut('/*PAPERST-CSS*/', '/*PAPERST-CSS-END*/')
    a = 'DATA.forEach(u => u.questions.forEach(q => { q.unit = u.id; Q_BY_ID[q.id] = q; }));'
    assert s.count(a) == 1, (subj, 'qbyid'); s = s.replace(a, a + SHARE.replace('%PFX%', PFX[subj]).rstrip('\n'))
    a = 'let HIST = LS.get(HK, {}), MARK = LS.get(MK, {});'
    assert s.count(a) == 1, (subj, 'hist'); s = s.replace(a, a + SHARE_H.rstrip('\n'))
    i = s.index('</style>'); s = s[:i] + PAPER_CSS + s[i:]
    # 考卷清單
    i = s.index('function renderPapers(){'); j = s.index('function renderPaperView(){')
    seg = s[i:j]
    seg2 = re.sub(r"    const (st = qStat\(p\.qs\)|sp = paperSplit\(p\.qs\)).*?</span></span></div>`;\n", lambda m: CARD, seg, count=1, flags=re.S)
    assert seg2 != seg or 'paperSplit' in seg, (subj, 'card')
    s = s[:i] + seg2 + s[j:]
    i = s.index('function renderPapers(){'); s = s[:i] + PAPER_JS.lstrip('\n') + s[i:]
    # 整份解析
    i = s.index('function renderPaperView(){'); j = s.index('function startPaper(')
    seg = s[i:j]
    a = "${WRONG[q.id] ? '<span>📕</span>' : ''}</div>"
    if 'pvMark(q.id)' not in seg:
        assert seg.count(a) == 1, (subj, 'pv'); seg = seg.replace(a, "<span style=\"flex:1\"></span>${pvMark(q.id)}" + a)
    seg = seg.replace('答錯過的題目標 📕', '每題標未做／上次對／上次錯，在錯題本裡的標 📕')
    s = s[:i] + seg + s[j:]
    s = re.sub(r'function startPaper\(key(, mode)?\)\{.*?\n\}', lambda m: START, s, count=1, flags=re.S)
    open(path, 'w', encoding='utf-8').write(s); print(subj, 'ok')

for subj in (sys.argv[1:] or PFX):
    patch(subj)
