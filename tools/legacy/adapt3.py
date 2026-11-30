import re
s=open('buildm3.py').read()
s=re.sub(r"def paper\(src\):.*?return None, None, 0\n", '''def paper(src):
    if '金安' in src: return 'ja8', '金安 A卷・第8次', 2
    if '翰林數學2上A卷 第8回' in src: return 'a8', '翰林 A卷・第8回（3-1）', 1
    return None, None, 0
''', s, flags=re.S)
old="""    if pk:
        cnt_in_paper[pk] += 1; src, st = pname.split('（')[0] + ' 第 %d 題' % cnt_in_paper[pk], '考卷'
    else:
        src, st = q['src'].replace('第 ', '第').replace(' 頁', '頁').replace('自修第', '自修 第').replace('講義第', '講義 第'), ('自修' if '自修' in q['src'] else '講義')"""
assert old in s
s=s.replace(old,"""    if pk:
        src, st = pname.split('（')[0] + ' ' + q['lab'], '考卷'
    else:
        src, st = q['src'].replace('第 ', '第').replace(' 頁', '頁').replace('自修第', '自修 第').replace('講義第', '講義 第') + '・' + q['lab'], ('自修' if '自修' in q['src'] else '講義')""")
old="text = q['q'].replace('如右圖，', '如圖，').replace('右圖', '下圖')"; assert old in s
s=s.replace(old,old+".replace('如右所示', '如下')\n    if no == 2: text = text.replace('3x^2-5x-2', '3x^2+5x-2')")
for a,b in [("unit = '2' if an['c'] in ('m1', 'm2', 'm3', 'm4', 'm5', 'm6') else '3'","unit = '1' if an['c'] in ('n1', 'n2', 'n3', 'n4', 'n5', 'n6') else '2'"),
            ("out = {'2': [], '3': []}","out = {'1': [], '2': []}"),("id='m2-%d' % no","id='m3-%d' % no"),
            ("for q in out['2'] + out['3']: del q['t']","for q in out['1'] + out['2']: del q['t']")]:
    assert a in s, a; s=s.replace(a,b)
s=re.sub(r"CON2 = \[.*?c2 = concepts_of[^\n]*\n", '''CON1 = [('n1', '因式、倍式與因式分解', '基礎', '觀念一：因式、倍式與因式分解的意義'), ('n2', '提公因式', '提公因式', '觀念二：提公因式法（單項與多項公因式）'),
        ('n3', '變號提公因式', '提公因式', '觀念三：變號法則在提公因式中的應用'), ('n4', '分組提公因式', '提公因式', '觀念四：分組提公因式法'),
        ('n5', '平方差公式', '乘法公式', '觀念五：利用平方差公式因式分解'), ('n6', '完全平方公式', '乘法公式', '觀念六：利用完全平方公式因式分解')]
CON2 = [('n7', '十字交乘（首項為 1）', '十字交乘', '觀念七：二次項係數為 1 的十字交乘法'), ('n8', '十字交乘（首項不為 1）', '十字交乘', '觀念八：二次項係數不為 1 的十字交乘法'),
        ('n9', '先提公因式或負號', '技巧', '觀念九：先提公因式或負號再十字交乘'), ('n10', '代換法', '技巧', '觀念十：代換法（變數變換）因式分解')]
c2 = concepts_of(out['1'], CON1, {'必考': 6, '常考': 3}); c3 = concepts_of(out['2'], CON2, {'必考': 8, '常考': 4})
''', s, flags=re.S)
start=s.index("cmp_rows = csv_rows"); end=s.index("def write(fn, unit)")
s=s[:start]+open('ex3.py').read()+s[end:]
s=s[:s.index("write('m2-2.js'")]+'''write('m3-1.js', dict(id='m3-1', subject='數學', chapter='3-1', title='提公因式與乘法公式', total=len(out['1']), levels={'必考': 6, '常考': 3},
      secs={'基礎': '因式與倍式', '提公因式': '提公因式・變號・分組', '乘法公式': '平方差・完全平方'}, mapname={}, concepts=c2, questions=out['1'], extras=ex1))
write('m3-2.js', dict(id='m3-2', subject='數學', chapter='3-2', title='十字交乘法', total=len(out['2']), levels={'必考': 8, '常考': 4},
      secs={'十字交乘': '首項為 1／不為 1', '技巧': '先提公因式・代換法'}, mapname={}, concepts=c3, questions=out['2'], extras=ex2))
print('3-1', len(out['1']), [(c['id'], c['n'], c['level']) for c in c2]); print('3-2', len(out['2']), [(c['id'], c['n'], c['level']) for c in c3])
for k in cards: print(k, '|', cards[k].get('出處'), '|', cards[k].get('標示'))
print(cmp_rows[0], len(cmp_rows), len(fig_rows))
'''
open('buildm3.py','w').write(s)
