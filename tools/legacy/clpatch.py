import sys
for f in sys.argv[1:]:
    s=open(f).read()
    if 'function startCluster(' in s: print('skip',f); continue
    a='<div class="muted small">相似的題目歸成一組，數字是出現次數</div>\n      <div class="mt2">${c.clusters.map(k => `<div class="cluster"><span>${esc(k.t)}</span><b class="muted">${k.n} 題</b></div>`).join(\'\')}</div>'
    assert a in s, f
    s=s.replace(a,'<div class="muted small">相似的題目歸成一組，點一下就練這一組</div>\n      <div class="mt2">${c.clusters.map((k, i) => `<button class="cluster clbtn" onclick="startCluster(\'${c.id}\',${i})"><span>${esc(k.t)}</span><b class="muted">${statTxt(qStat(k.ids.map(id => Q_BY_ID[id]).filter(Boolean))).replace(/^已做 \\d+ \\/ /, \'\').replace(/・答對.*/, \'\')} ›</b></button>`).join(\'\')}</div>')
    s=s.replace("function showHint(){",'''function startCluster(cid, i){
  const u = DATA.find(u => u.concepts.some(c => c.id === cid)), c = u.concepts.find(c => c.id === cid), k = c.clusters[i];
  startQuiz(k.ids.map(id => Q_BY_ID[id]).filter(Boolean), c.name.replace(/（.*?）/g, '').split('：').pop() + '・' + k.t);
}
function showHint(){''',1)
    s=s.replace('</style>','.clbtn{width:100%;background:none;border:0;border-bottom:1px dashed var(--line);font:inherit;color:inherit;text-align:left;cursor:pointer}\n.clbtn:active{background:var(--line-soft)}\n</style>',1)
    open(f,'w').write(s); print('patched',f)
