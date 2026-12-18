# 2026-12-18：有代表題的重點卡（數學三段、理化三段）改順序：說明 → 出處 → 🎯 代表題 → 🧠 觀念自我檢查 → 常見考法 → 我的熟練度；
# 拿掉「練這個觀念」（題目都已在常見考法裡）。沒有代表題的卡維持原樣。數學、理化頁，可重複執行。
import sys
for subj in (sys.argv[1:] or ['math', 'science']):
    p = f'{subj}/app.html'; s = open(p, encoding='utf-8').read()
    if '/*CARDORDER*/' in s: print(subj, 'already'); continue
    i = s.index('function renderCard(){'); j = s.index('\n}', i)
    f = s[i:j]
    MB = '    <div class="card mt">${mBar(cKey(u, c))}</div>\n'
    a = f.index(MB); b = f.index('    ${repCardHTML(u, c)}${chkCardHTML(c)}\n')
    CL = f[a + len(MB):b]
    RC = '    ${repCardHTML(u, c)}${chkCardHTML(c)}\n'
    pr0 = b + len(RC); assert f[pr0:].startswith('    <div class="row mt">\n      <button class="btn btn-primary" style="flex:1" onclick="startQuiz(shuffle(')
    pr1 = f.index('    </div>\n', pr0) + len('    </div>\n'); PR = f[pr0:pr1]
    assert '練這個觀念' in PR
    new = ('    ${(c.reps || []).length ? `\n' + RC + CL + MB + '` : `\n' + MB + CL + RC + PR + '`}\n')
    f = f[:a] + new + f[pr1:]
    s = s[:i] + f + s[j:]
    s = s.replace('function renderCard(){', '/*CARDORDER*/\nfunction renderCard(){', 1)
    open(p, 'w', encoding='utf-8').write(s); print(subj, 'ok')
