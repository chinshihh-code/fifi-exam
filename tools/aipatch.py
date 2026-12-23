# 2026-12-18：作答看完解析後「🤖 這題還有哪裡不懂？問 AI」（Gemini，金鑰只存在該台裝置 localStorage FIFI_GEMINI_KEY）。
# 四科頁面，可重複執行（需先有 paperpatch：用到 shareRec）。
# - 題目、選項、她的答案、正確答案、解析（有附圖就連圖）一起送給 AI；可點快捷問題或自己打字、可追問。
# - 做錯的題目：問答存進 <PFX>_AI（以原題 id 存，和重複題共用），歷史錯題那題下面顯示「🤖 問過 AI」。做對時問的不存。
# 2026-12-23：太慢太長 → 邊寫邊顯示（streamGenerateContent SSE）、思考調低（數學理化 LOW；國文社會用 Flash-Lite 預設最低）、
#   回答先 3～5 句、解題用「第一步、第二步…」一步一行；20 秒沒開始回答就換下一個型號；可按「停止」。
import re, sys
PFX = {'math': 'MATH', 'science': 'SCI', 'social': 'SOCIAL', 'chinese': 'CHI'}
SUBJ = {'math': '數學', 'science': '理化', 'social': '社會', 'chinese': '國文'}

JS = r'''
/*AI-JS*/
/* ---------- 問 AI（Gemini）：看完解析還有疑問，當下問 ---------- */
// 型號會被 Google 停用：依序試，能用的記在 FIFI_GEMINI_MODEL；錯誤訊息若建議新型號就改用（2026-12-18）
// 數學、理化先用 3.5-flash（講解較可靠），社會、國文先用 3.5-flash-lite（家長 2026-12-18 決定）
const AI_MODELS = /數學|理化/.test('%SUBJ%') ? ['gemini-3.5-flash', 'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite'] : ['gemini-3.5-flash-lite', 'gemini-3.5-flash', 'gemini-3.1-flash-lite'], AI_MKEY = 'FIFI_GEMINI_MODEL_%PFX%', AI_SUBJ = '%SUBJ%', AI_KEYNAME = 'FIFI_GEMINI_KEY';
let AILOG = shareRec(LS.get('%PFX%_AI', {}), (a, b) => b.concat(a), '%PFX%_AI');
const AICHAT = {}, AIOPEN = {}, AIPICS = {}, AISTREAM = {}, AIABORT = {};   // AISTREAM：正在寫的回答；AIABORT：停止用   // AIPICS：準備送出的算式照片（不存）
const aiKey = () => { try { return localStorage.getItem(AI_KEYNAME) || ''; } catch (e) { return ''; } };
const aiPlain = s => String(s || '').replace(/<\/?(b|i|u|em|strong|br|span|sub|sup|div)\b[^>]*>/gi, '');   // 只拿掉真的標籤（數學式裡的 < > 要留著）
function aiAnsTxt(q, v){
  if (v == null) return '（沒作答）';
  if (q.fill) return v === true || v === 1 ? '自評：算對' : '自評：算錯';
  const L = k => 'ABCDE'[k] + (q.o && q.o[k] != null ? '. ' + aiPlain(q.o[k]) : '');
  return Array.isArray(v) ? v.map(L).join('、') : (typeof v === 'number' ? L(v) : String(v));
}
function aiContext(q, picked, ok){
  const t = [`科目：國二${AI_SUBJ}`, `題目：${aiPlain(q.q)}`];
  if (q.ctx) t.push(`題組資料：${aiPlain(q.ctx)}`);
  if (q.fig) t.push(`圖表內容：${aiPlain(q.fig)}`);
  if ((q.o || []).length) t.push('選項：\n' + q.o.map((x, k) => `(${'ABCDE'[k]}) ${aiPlain(x)}`).join('\n'));
  if (q.fill || q.ans) t.push(`參考答案：${aiPlain(q.ans || '')}`);
  else t.push(`正確答案：${aiAnsTxt(q, q.a)}`);
  t.push(`學生的作答：${aiAnsTxt(q, picked)}（${ok ? '答對' : '答錯'}）`);
  t.push(`網站上的解析：\n${aiPlain(q.e)}`);
  return t.join('\n');
}
const AI_SYS = () => `你是一位很有耐心的國中家教，學生是台灣國二（八年級）的女生，正在用複習網站做${AI_SUBJ}題目。她看完解析後還有疑問來問你。
規則：
1. 一律用繁體中文、台灣用語，語氣親切但不囉嗦。
2. 回答要短：先用 3～5 句講重點，不要長篇大論。針對她說不懂的地方解釋，不要整題從頭重講。
   需要分步驟時，一律寫成「第一步：」「第二步：」「第三步：」……，一步一行、每步一句話（數學、理化加一行關鍵算式），平常最多 4 步。
   她說「第二步不懂」這類問題時，只把那一步再拆細講（也用第一步、第二步…）。只有她要求「一步一步講」時才完整詳細講。
3. 用國中課本學過的方法和名詞，不要用高中以上的方法。
4. 如果她答錯，幫她找出想法哪裡出錯（例如為什麼她選的選項很像對的），再說正確的想法。
5. ${/數學|理化/.test(AI_SUBJ) ? '數學式用 LaTeX，行內用 $...$ 包起來（例如 $x^2-4=0$），不要用 \\( \\)。' : '不要用 LaTeX 或程式碼格式。'}可以用 **粗體** 標重點，不要用表格。
6. 最後一行固定問：「哪一步還不懂？跟我說第幾步就好。」
7. 如果解析本身有錯，要老實說明。只回答和這題、這個觀念有關的問題。`;
async function aiImgPart(q){
  if (!q.img) return null;
  try { const r = await fetch(`img/${q.img}.jpg`); if (!r.ok) return null; const b = await r.blob();
    const d = await new Promise(res => { const f = new FileReader(); f.onload = () => res(f.result); f.readAsDataURL(b); });
    return { inlineData: { mimeType: 'image/jpeg', data: String(d).split(',')[1] } }; } catch (e) { return null; }
}
// 拍算式：縮到長邊 1600px 的 JPEG，最多 2 張；照片只在這次對話用，不存
function aiPickPics(id, el){
  const fs = [...(el.files || [])]; el.value = '';
  const cur = AIPICS[id] = AIPICS[id] || [];
  fs.slice(0, 2 - cur.length).forEach(f => {
    const img = new Image(), url = URL.createObjectURL(f);
    img.onload = () => { const k = Math.min(1, 1600 / Math.max(img.width, img.height)); const c = document.createElement('canvas');
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k); c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url); cur.push(c.toDataURL('image/jpeg', 0.85)); aiKeepText(() => aiRender(id)); };
    img.src = url;
  });
}
function aiKeepText(fn){ const t = document.getElementById('aiq'), v = t ? t.value : ''; fn(); const n = document.getElementById('aiq'); if (n && v) n.value = v; }
function aiPhotoAsk(id){ const t = document.getElementById('aiq'); if (t && !t.value.trim()) t.value = '幫我看我的算式哪一步錯了'; if (!(AIPICS[id] || []).length) document.getElementById('aifile').click(); }
function aiFmt(s){
  return esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
}
function aiBox(q, ok){
  const id = q.id, open = AIOPEN[id], msgs = AICHAT[id] || [];
  if (!open) return `<div id="aibox" class="aibox mt2"><button class="btn ${ok ? 'btn-line' : 'btn-primary'} btn-sm" onclick="aiOpen('${id}')">🤖 這題還有哪裡不懂？問 AI</button></div>`;
  if (!aiKey()) return `<div id="aibox" class="aibox mt2"><div class="aiwrap"><b>🤖 問 AI</b>
    <div class="small mt2">第一次使用要輸入 Gemini API 金鑰（只存在這台裝置，不會上傳到網站）。到 <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">Google AI Studio</a> 建立金鑰後貼上：</div>
    <div class="row mt2"><input id="aikeyin" type="password" class="aiin" placeholder="貼上金鑰（AIza 開頭）" style="flex:1"><button class="btn btn-primary btn-sm" onclick="aiSaveKey('${id}')">儲存</button></div></div></div>`;
  const pics = AIPICS[id] || [], busy = AICHAT[id + '_busy'];
  const chips = (ok ? [] : ['為什麼我選的不對？']).concat(['解析哪一步怎麼來的？請一步一步講', '可以換個更簡單的方法講嗎？', '這個觀念可以舉個例子嗎？']);
  return `<div id="aibox" class="aibox mt2"><div class="aiwrap"><div class="row" style="align-items:center"><b style="flex:1">🤖 問 AI</b><button class="pill" onclick="AIOPEN['${id}']=0;aiRender('${id}')">收起</button></div>
    ${msgs.length ? '' : `<div class="muted small mt2">說說看是哪裡不懂（例如「第 2 步為什麼要移項？」），或點下面的問題。</div>`}
    <div class="aimsgs">${msgs.map(m => `<div class="aim ${m.r === 'u' ? 'u' : 'm'}">${m.r === 'u' ? esc(m.x) + ((m.pics || []).length ? `<div class="aipics">${m.pics.map(d => `<img src="${d}" alt="">`).join('')}</div>` : '') : aiFmt(m.x)}</div>`).join('')}${busy ? `<div class="aim m" id="aistream">${AISTREAM[id] ? aiFmt(AISTREAM[id]) : '<span class="muted">思考中…</span>'}</div><div style="align-self:flex-start"><button class="pill" onclick="aiStop('${id}')">⏹ 停止</button></div>` : ''}</div>
    <div class="aichips">${chips.map(c => `<button class="pill" onclick="aiAsk('${id}', ${JSON.stringify(c).replace(/"/g, '&quot;')})" ${AICHAT[id + '_busy'] ? 'disabled' : ''}>${esc(c)}</button>`).join('')}</div>
    <div class="aichips"><button class="pill" onclick="aiPhotoAsk('${id}')" ${busy ? 'disabled' : ''}>📷 幫我看我的算式哪一步錯了</button></div>
    ${pics.length ? `<div class="aipics mt2">${pics.map((d, k) => `<span class="aipic"><img src="${d}" alt=""><button onclick="AIPICS['${id}'].splice(${k},1);aiKeepText(()=>aiRender('${id}'))">✕</button></span>`).join('')}</div>` : ''}
    <input id="aifile" type="file" accept="image/*" multiple style="display:none" onchange="aiPickPics('${id}', this)">
    <div class="row mt2"><button class="btn btn-soft btn-sm" title="拍算式或選照片（最多 2 張）" onclick="document.getElementById('aifile').click()" ${busy || pics.length >= 2 ? 'disabled' : ''}>📷${pics.length ? ` ${pics.length}/2` : ''}</button><textarea id="aiq" class="aiin" rows="2" placeholder="哪裡不懂？打字問，也可以拍算式…" style="flex:1"></textarea><button class="btn btn-primary btn-sm" onclick="aiAsk('${id}')" ${AICHAT[id + '_busy'] ? 'disabled' : ''}>送出</button></div>
    <div class="muted small mt2" style="text-align:right"><a href="javascript:void 0" onclick="if(confirm('要更換 Gemini 金鑰嗎？')){localStorage.removeItem(AI_KEYNAME);aiRender('${id}')}">更換金鑰</a></div></div></div>`;
}
function aiCur(id){ const z = ST.quiz; if (!z) return {}; const i = z.list.indexOf(id); const picked = i >= 0 ? (z.ans[i] ?? null) : null;
  const q = Q_BY_ID[id]; const ok = picked != null && (typeof sameAns === 'function' ? sameAns(picked, q.a) : picked === q.a); return { q, picked, ok }; }
function aiRender(id){ const el = document.getElementById('aibox'); if (!el) return; const { q, ok } = aiCur(id); el.outerHTML = aiBox(q, ok);
  const n = document.getElementById('aibox'); if (n && typeof renderMath === 'function') renderMath(n); }
function aiOpen(id){ AIOPEN[id] = 1; aiRender(id); const t = document.getElementById('aiq'); if (t) t.focus({ preventScroll: true }); }
function aiSaveKey(id){ const v = (document.getElementById('aikeyin') || {}).value || ''; if (!v.trim()) return; try { localStorage.setItem(AI_KEYNAME, v.trim()); } catch (e) {} aiRender(id); }
async function aiAsk(id, text){
  const ta = document.getElementById('aiq'); const pics = (AIPICS[id] || []).slice();
  const t = (text || (ta && ta.value) || '').trim() || (pics.length ? '幫我看我的算式哪一步錯了' : ''); if (!t || AICHAT[id + '_busy']) return;
  const { q, picked, ok } = aiCur(id); const msgs = AICHAT[id] = AICHAT[id] || [];
  msgs.push({ r: 'u', x: t, t: Date.now(), pics }); AIPICS[id] = []; AICHAT[id + '_busy'] = 1; aiRender(id);
  const picParts = m => (m.pics || []).map(d => ({ inlineData: { mimeType: 'image/jpeg', data: d.split(',')[1] } }));
  const picNote = m => (m.pics || []).length ? `\n（附上 ${m.pics.length} 張學生自己的算式照片，請逐行對照，指出從哪一行開始錯、為什麼錯，不要直接整題重算給她。）` : '';
  let reply;
  try {
    const first = [{ text: aiContext(q, picked, ok) + '\n\n學生的問題：' + msgs[0].x + picNote(msgs[0]) }]; const img = await aiImgPart(q); if (img) first.push(img); first.push(...picParts(msgs[0]));
    const contents = msgs.map((m, k) => k === 0 ? { role: 'user', parts: first } : { role: m.r === 'u' ? 'user' : 'model', parts: [{ text: m.x + (m.r === 'u' ? picNote(m) : '') }, ...(m.r === 'u' ? picParts(m) : [])] });
    // 型號：先用記住的（只有原型號被停用時才會記），再照 AI_MODELS 順序。邊寫邊顯示（SSE）。
    // 太忙（500/503）→ 等 2 秒重試一次再換下一個；額度用完（429）→ 換下一個；型號停用（404）→ 換下一個並記住；
    // 20 秒還沒開始回答 → 換下一個型號；思考層級不被接受（400 thinking）→ 同型號不帶思考設定再試。
    let saved = ''; try { saved = localStorage.getItem(AI_MKEY) || ''; } catch (e) {}
    const tryList = [...new Set([saved, ...AI_MODELS].filter(Boolean))]; let st = 0, em = '', retried = {}, gotDep = false, noThink = {}, text = '', stopped = false;
    for (let k = 0; k < tryList.length && k < 8; k++){
      const model = tryList[k], gc = {};
      if (/數學|理化/.test(AI_SUBJ) && !/lite/.test(model) && !noThink[model]) gc.thinkingConfig = { thinkingLevel: 'LOW' };
      const body = JSON.stringify({ systemInstruction: { parts: [{ text: AI_SYS() }] }, contents, generationConfig: gc });
      const ctl = AIABORT[id] = new AbortController(); let started = false, timedOut = false;
      const timer = setTimeout(() => { if (!started){ timedOut = true; ctl.abort(); } }, 20000);
      text = ''; AISTREAM[id] = '';
      try {
        const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:streamGenerateContent?alt=sse`, { method: 'POST',
          headers: { 'Content-Type': 'application/json', 'x-goog-api-key': aiKey() }, body, signal: ctl.signal });
        st = r.status;
        if (!r.ok){
          clearTimeout(timer); const j = await r.json().catch(() => ({})); em = (j.error && j.error.message) || '';
          if (r.status === 400 && /thinking/i.test(em) && gc.thinkingConfig){ noThink[model] = 1; k--; continue; }
          if (r.status === 404 || /no longer available|not found|not supported|deprecated|retired/i.test(em)){
            gotDep = true; if (model === saved) try { localStorage.removeItem(AI_MKEY); } catch (e) {}
            const sug = (em.match(/use (?:models\/)?(gemini-[\w.-]+)/i) || [])[1]; if (sug && !tryList.includes(sug)) tryList.splice(k + 1, 0, sug);
            continue;
          }
          if (r.status === 500 || r.status === 503 || /high demand|overloaded|unavailable/i.test(em)){
            if (!retried[model]){ retried[model] = 1; await new Promise(z => setTimeout(z, 2000)); k--; }
            continue;
          }
          if (r.status === 429) continue;
          break;
        }
        const rd = r.body.getReader(), dec = new TextDecoder(); let buf = '', last = 0;
        for (;;){
          const { value, done } = await rd.read(); if (done) break;
          buf += dec.decode(value, { stream: true }); let n;
          while ((n = buf.indexOf('\n')) >= 0){
            const line = buf.slice(0, n).trim(); buf = buf.slice(n + 1);
            if (!line.startsWith('data:')) continue;
            let d; try { d = JSON.parse(line.slice(5)); } catch (e) { continue; }
            const t = (((d.candidates || [])[0] || {}).content || {}).parts || [];
            const add = t.filter(x => !x.thought).map(x => x.text || '').join('');
            if (add){ if (!started){ started = true; clearTimeout(timer); } text += add; AISTREAM[id] = text;
              const now = Date.now(); if (now - last > 120){ last = now; aiStreamPaint(id, false); } }
          }
        }
        clearTimeout(timer);
        if (gotDep) try { localStorage.setItem(AI_MKEY, model); } catch (e) {}
        st = 200; break;
      } catch (e) {
        clearTimeout(timer);
        if (timedOut){ st = 'slow'; continue; }          // 20 秒沒開始 → 換下一個型號
        if (ctl.signal.aborted){ stopped = true; st = 200; break; }   // 按了停止
        st = 'net'; break;
      }
    }
    delete AIABORT[id]; delete AISTREAM[id];
    if (st === 200) reply = text.trim() ? text.trim() + (stopped ? '\n（已停止）' : '') : (stopped ? '（已停止）' : '⚠ AI 沒有回答，換個問法再試一次。');
    else { reply = st === 400 || st === 403 ? '⚠ 金鑰好像不正確或沒有權限。可以按下面「更換金鑰」重新輸入。'
        : st === 429 ? '⚠ 今天免費版的使用次數用完了，明天再問，或先把問題記下來。'
        : st === 500 || st === 503 || st === 'slow' || /high demand|overloaded|unavailable/i.test(em) ? '⚠ Gemini 現在太忙了，過一兩分鐘再按一次。'
        : st === 404 ? '⚠ 目前找不到能用的 Gemini 型號，請告訴媽媽，網站可能要更新。'
        : st === 'net' ? '⚠ 連不上 AI，請確認網路後再試。'
        : '⚠ AI 暫時沒有回應，等一下再試。'; console.warn('Gemini', st, em); }
  } catch (e) { delete AIABORT[id]; delete AISTREAM[id]; reply = '⚠ 連不上 AI，請確認網路後再試。'; }
  msgs.push({ r: 'm', x: reply, t: Date.now() }); delete AICHAT[id + '_busy'];
  if (!ok && !/^⚠/.test(reply)){ const u = msgs[msgs.length - 2]; const L = AILOG[id] = (AILOG[id] || []).concat([{ r: 'u', x: u.x + ((u.pics || []).length ? '（附了照片）' : ''), t: u.t }, msgs[msgs.length - 1]]).slice(-40); AILOG[id] = L; LS.set('%PFX%_AI', AILOG); }
  aiRender(id);
}
function aiStreamPaint(id, math){ const el = document.getElementById('aistream'); if (!el) return; el.innerHTML = aiFmt(AISTREAM[id] || '');
  if (math && typeof renderMath === 'function') renderMath(el); const bx = document.getElementById('aibox'); if (bx){ const r = bx.getBoundingClientRect(); if (r.bottom > innerHeight) scrollBy(0, Math.min(r.bottom - innerHeight + 20, 400)); } }
function aiStop(id){ const c = AIABORT[id]; if (c) c.abort(); }
function aiLogHTML(q){
  const L = AILOG[q.id]; if (!L || !L.length) return '';
  return `<details class="mt2"><summary class="muted small" style="cursor:pointer">🤖 問過 AI（${L.filter(m => m.r === 'u').length} 個問題）</summary>
    <div class="aimsgs small">${L.map(m => `<div class="aim ${m.r === 'u' ? 'u' : 'm'}">${m.r === 'u' ? esc(m.x) : aiFmt(m.x)}</div>`).join('')}</div></details>`;
}
/*AI-JS-END*/
'''
CSS = '''/*AI-CSS*/
.aiwrap{border:1px solid var(--line-soft,#e8e0d6);border-radius:14px;padding:.8rem;background:rgba(255,255,255,.55)}
.aimsgs{display:flex;flex-direction:column;gap:.5rem;margin-top:.6rem}
.aim{padding:.55rem .75rem;border-radius:12px;line-height:1.7;max-width:92%}
.aim.u{align-self:flex-end;background:#efe3d8}.aim.m{align-self:flex-start;background:#eef2ec}
.aichips{display:flex;flex-wrap:wrap;gap:.35rem;margin-top:.6rem}
.aipics{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.4rem}.aipics img{max-height:120px;max-width:180px;border-radius:8px;border:1px solid #e2d8cc}
.aipic{position:relative}.aipic button{position:absolute;top:-8px;right:-8px;border:0;border-radius:50%;width:24px;height:24px;background:#a0524a;color:#fff;font-size:.8rem}
.aiin{border:1px solid var(--line-soft,#e2d8cc);border-radius:10px;padding:.5rem .6rem;font:inherit;font-size:1rem;background:#fff;resize:vertical}
/*AI-CSS-END*/
'''
for subj in (sys.argv[1:] or list(PFX)):
    p = f'{subj}/app.html'; s = open(p, encoding='utf-8').read()
    for a, b in [('/*AI-JS*/', '/*AI-JS-END*/'), ('/*AI-CSS*/', '/*AI-CSS-END*/')]:
        s = re.sub(re.escape(a) + r'.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)
    assert 'function shareRec' in s, subj
    i = s.index("function renderQuiz(){"); s = s[:i] + ("" if s[i-1] == "\n" else "\n") + JS.lstrip("\n").replace('%PFX%', PFX[subj]).replace('%SUBJ%', SUBJ[subj]) + s[i:]
    i = s.index('</style>'); s = s[:i] + CSS + s[i:]
    # 作答畫面：解析框最後加問 AI
    i = s.index('function renderQuiz(){'); j = s.index('\nfunction ', i + 10)
    f = s[i:j]
    a = '        <div class="mt2">${flagBtn(q.id)}</div>\n      </div>` : \'\'}'
    if '${aiBox(q, ok)}' not in f:
        assert f.count(a) == 1, (subj, 'quiz')
        f = f.replace(a, '        <div class="mt2">${flagBtn(q.id)}</div>${aiBox(q, ok)}\n      </div>` : \'\'}')
    s = s[:i] + f + s[j:]
    # 歷史錯題：解析下面加問過 AI
    i = s.index('function renderHist(){'); j = s.index('\n}', i)
    f = s[i:j]
    a = '${reviewBox(q)}</details>\n'
    if 'aiLogHTML(q)' not in f:
        assert f.count(a) == 1, (subj, 'hist')
        f = f.replace(a, '${reviewBox(q)}</details>${aiLogHTML(q)}\n')
    s = s[:i] + f + s[j:]
    open(p, 'w', encoding='utf-8').write(s); print(subj, 'ok')
