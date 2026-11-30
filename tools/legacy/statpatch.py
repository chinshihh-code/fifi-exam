import re,sys
for f in sys.argv[1:]:
    s=open(f).read()
    if 'function lastOk(' in s: print('skip',f); continue
    key=re.search(r"LS\.set\('(\w+)_STAT', STAT\)",s).group(1)
    # 1) 作答時記錄「最近一次」對錯
    a="const s = STAT[q.id] || { r: 0, n: 0 }; s.n++; if (ok) s.r++; STAT[q.id] = s;"
    assert a in s; s=s.replace(a,"const s = STAT[q.id] || { r: 0, n: 0 }; s.n++; if (ok) s.r++; s.l = ok ? 1 : 0; STAT[q.id] = s;")
    # 2) 統計函式
    old=re.search(r"function conceptStat\(u, c\)\{.*?\n\}\n",s,re.S).group(0)
    new='''// 答對率：每題只算「最近一次」作答的對錯（舊紀錄沒有 l 時，用錯題本推回最近一次）
function lastOk(id){ const s = STAT[id]; if (!s) return null; if (s.l === 0 || s.l === 1) return s.l; const w = WRONG[id]; if (w) return w.s > 0 ? 1 : 0; return s.r > 0 ? 1 : 0; }
function qStat(qs){ const tried = qs.filter(q => STAT[q.id]); const right = tried.filter(q => lastOk(q.id) === 1).length; return { total: qs.length, tried: tried.length, right, rate: tried.length ? Math.round(right / tried.length * 100) : null }; }
function statTxt(st){ return `已做 ${st.tried} / ${st.total} 題${st.tried ? `・答對 ${st.right} 題（${st.rate}%）` : ''}`; }
function conceptStat(u, c){ return qStat(u.questions.filter(q => q.c === c.id)); }
'''
    s=s.replace(old,new)
    # 3) 首頁大卡片
    a="<span>·</span><span>已練習 ${done} 題</span>"
    assert a in s; s=s.replace(a,"<span>·</span><span>${statTxt(qStat(qs))}</span>")
    # 4) 重點卡清單按鈕
    a="${c.n} 題${s.rate !== null ? `<br>答對率 ${s.rate}%` : ''}"
    assert a in s; s=s.replace(a,"${c.n} 題${s.tried ? `<br>已做 ${s.tried}・對 ${s.right}（${s.rate}%）` : ''}")
    # 5) 重點卡內頁
    a="出現 ${c.n} 題${s.rate !== null ? `・答對率 ${s.rate}%` : ''}"
    assert a in s, f; s=s.replace(a,"出現 ${c.n} 題・${statTxt(s)}")
    # 6) 建議加入
    a="答對率 ${s.rate}%（${s.tried} 題）"
    assert a in s; s=s.replace(a,"已做 ${s.tried} 題・答對 ${s.right} 題（${s.rate}%）")
    # 7) 依考卷練習
    a="""    const tried = p.qs.filter(q => STAT[q.id]);
    const r = tried.reduce((a, q) => a + STAT[q.id].r, 0), n = tried.reduce((a, q) => a + STAT[q.id].n, 0);"""
    assert a in s; s=s.replace(a,"    const st = qStat(p.qs), tried = { length: st.tried };")
    a="共 ${p.qs.length} 題・已做 ${tried.length} / ${p.qs.length} 題${n ? `・答對率 ${Math.round(r / n * 100)}%` : ''}"
    assert a in s; s=s.replace(a,"${statTxt(st)}")
    open(f,'w').write(s); print('patched',f,key)
