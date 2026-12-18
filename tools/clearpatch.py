# 2026-12-18：單元首頁最下面「🗑 清除這個單元的作答紀錄」（四科，可重複執行；需先有 paperpatch、aipatch）。
# 確認兩次後清掉這個單元題目的 STAT、WRONG、HIST、MARK、AI 問答、熟練度（MASTER c:/x:單元）、未完成測驗；
# 清掉的內容備份在 <PFX>_CLR_<單元>，按鈕旁可「↩︎ 復原」（只留最近一次）。重複題（dup）以原題 id 存，只清原題也在本單元的。
import re, sys
PFX = {'math': 'MATH', 'science': 'SCI', 'social': 'SOCIAL', 'chinese': 'CHI'}
JS = r'''
/*CLR-JS*/
function clrUnitIds(u){ return [...new Set(u.questions.map(q => CID(q.id)))].filter(id => Q_BY_ID[id] && Q_BY_ID[id].unit === u.id); }
function clrHTML(u){
  const bak = LS.get('%PFX%_CLR_' + u.id, null);
  return `<div class="muted small mt" style="text-align:center;padding:1rem 0 .4rem"><a href="javascript:void 0" onclick="clrUnit('${u.id}')" style="color:#a0524a">🗑 清除這個單元的作答紀錄</a>${bak ? `　<a href="javascript:void 0" onclick="clrUndo('${u.id}')" style="color:#7d6b5d">↩︎ 復原 ${new Date(bak.t).toLocaleString('zh-TW', { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' })} 清除的紀錄</a>` : ''}</div>`;
}
function clrUnit(uid){
  const u = DATA.find(x => x.id === uid); if (!u) return;
  const nm = `${u.chapter || ''} ${u.title || ''}`.trim();
  if (!confirm(`要清除「${nm}」的所有作答紀錄嗎？\n（做題紀錄、錯題本、歷史錯題、問過 AI、⭐／🔀 標記、熟練度）`)) return;
  if (!confirm(`再確認一次：清除「${nm}」的作答紀錄？\n清除後可以按「↩︎ 復原」找回最近一次清除的內容。`)) return;
  const ids = clrUnitIds(u), bak = { t: Date.now(), stat: {}, wrong: {}, hist: {}, mark: {}, ai: {}, master: {}, resume: null };
  ids.forEach(id => {
    if (id in STAT){ bak.stat[id] = STAT[id]; delete STAT[id]; }
    if (id in WRONG){ bak.wrong[id] = WRONG[id]; delete WRONG[id]; }
    if (id in HIST){ bak.hist[id] = HIST[id]; delete HIST[id]; }
    if (id in MARK){ bak.mark[id] = MARK[id]; delete MARK[id]; }
    if (id in AILOG){ bak.ai[id] = AILOG[id]; delete AILOG[id]; }
  });
  Object.keys(MASTER).forEach(k => { if (k.startsWith(`c:${u.id}:`) || k.startsWith(`x:${u.id}:`)){ bak.master[k] = MASTER[k]; delete MASTER[k]; } });
  const r = LS.get('%PFX%_RESUME', null); if (r && r.list && r.list.some(id => ids.includes(CID(id)))){ bak.resume = r; LS.set('%PFX%_RESUME', null); }
  LS.set('%PFX%_STAT', STAT); LS.set('%PFX%_WRONG', WRONG); LS.set(HK, HIST); LS.set(MK, MARK); LS.set('%PFX%_AI', AILOG); LS.set('%PFX%_MASTER', MASTER);
  LS.set('%PFX%_CLR_' + u.id, bak);
  render(); alert(`已清除「${nm}」的作答紀錄（${Object.keys(bak.stat).length} 題做題紀錄）。`);
}
function clrUndo(uid){
  const bak = LS.get('%PFX%_CLR_' + uid, null); if (!bak || !confirm('要復原上次清除的作答紀錄嗎？')) return;
  Object.assign(STAT, bak.stat); Object.assign(WRONG, bak.wrong); Object.assign(HIST, bak.hist); Object.assign(MARK, bak.mark); Object.assign(AILOG, bak.ai); Object.assign(MASTER, bak.master);
  if (bak.resume && !LS.get('%PFX%_RESUME', null)) LS.set('%PFX%_RESUME', bak.resume);
  LS.set('%PFX%_STAT', STAT); LS.set('%PFX%_WRONG', WRONG); LS.set(HK, HIST); LS.set(MK, MARK); LS.set('%PFX%_AI', AILOG); LS.set('%PFX%_MASTER', MASTER);
  try { localStorage.removeItem('%PFX%_CLR_' + uid); } catch (e) {}
  render(); alert('已復原。');
}
/*CLR-JS-END*/
'''
for subj in (sys.argv[1:] or list(PFX)):
    p = f'{subj}/app.html'; s = open(p, encoding='utf-8').read()
    s = re.sub(r'\n?/\*CLR-JS\*/.*?/\*CLR-JS-END\*/\n?', '\n', s, flags=re.S)
    assert "LS.get('%s_MASTER'" % PFX[subj] in s and 'AILOG' in s and 'function CID' not in s, subj
    i = s.index('function renderHome(){'); s = s[:i] + JS.lstrip('\n').replace('%PFX%', PFX[subj]) + s[i:]
    i = s.index('function renderHome(){'); j = s.index('\n}', i); f = s[i:j]
    if 'clrHTML(u)' not in f:
        assert f.count('${offlineNote()}`;') == 1, subj
        f = f.replace('${offlineNote()}`;', '${offlineNote()}${clrHTML(u)}`;')
    s = s[:i] + f + s[j:]
    open(p, 'w', encoding='utf-8').write(s); print(subj, 'ok')
