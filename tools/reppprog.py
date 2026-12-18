# 2026-12-18：代表題區顯示題數與完成數（標題列＋進度條、每種考法 X / N 或 ✅ 全對）；練代表題做過的先選「只做未做／上次錯／整組重做」。
# 數學、理化頁（有 repCardHTML 的），可重複執行；需先有 progpatch。
import sys
for subj in (sys.argv[1:] or ['math', 'science']):
    p = f'{subj}/app.html'; s = open(p, encoding='utf-8').read()
    assert 'function progHTML' in s and 'function repCardHTML' in s, subj
    a = '<div class="card mt"><div class="h2">🎯 代表題</div>'
    b = ('<div class="card mt">${(st => `<div class="row" style="align-items:baseline"><div class="h2" style="flex:1">🎯 代表題</div>'
         '<span class="muted small" style="font-weight:600">${progHTML(st)}</span></div>${progBar(st)}`)'
         '(qStat(rs.flatMap(r => [r.id, r.trap]).filter(Boolean).map(id => Q_BY_ID[id]).filter(Boolean)))}')
    if a in s: s = s.replace(a, b)
    assert b in s, (subj, 'head')
    a = "${r.trap ? line(r.trap, '⚠ 陷阱') : ''}</span><b class=\"muted\">›</b></button>"
    b = ("${r.trap ? line(r.trap, '⚠ 陷阱') : ''}</span><b class=\"muted small\" style=\"white-space:nowrap;font-weight:600\">"
         "${(st => st.tried === st.total && st.right === st.total ? '<span class=\"pdone\">✅ 全對</span>' : `${st.tried} / ${st.total}`)"
         "(qStat([r.id, r.trap].filter(Boolean).map(id => Q_BY_ID[id]).filter(Boolean)))} ›</b></button>")
    if a in s: s = s.replace(a, b)
    assert b in s, (subj, 'row')
    a = "  startQuiz(rs.flatMap(r => [r.id, r.trap]).filter(Boolean).map(id => Q_BY_ID[id]).filter(Boolean), c.name"
    b = "  pickRun(rs.flatMap(r => [r.id, r.trap]).filter(Boolean).map(id => Q_BY_ID[id]).filter(Boolean), c.name"
    if a in s: s = s.replace(a, b)
    assert b in s, (subj, 'start')
    open(p, 'w', encoding='utf-8').write(s); print(subj, 'ok')
