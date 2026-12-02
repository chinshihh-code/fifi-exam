#!/usr/bin/env python3
"""由數學頁（math/app.html）產生理化頁（science/app.html），兩頁功能一致（KaTeX、非選自評、115 卷整份解析、看出處、段考切換）。
作答紀錄的 localStorage 鍵用 SCI_ 開頭（與原理化頁相同，紀錄不會遺失）。
用法：python3 tools/mksci.py   （之後照常 mkunit / check / crypt lock）
理化資料檔清單：science/app.html 裡現有的 <script src="data/phy-*.js"> 會保留。
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = open(os.path.join(ROOT, 'math', 'app.html'), encoding='utf-8').read()
old = open(os.path.join(ROOT, 'science', 'app.html'), encoding='utf-8').read()
phy = re.findall(r'<script src="data/(phy-[^"]+\.js)"></script>', old)
s = m.replace('MATH_', 'SCI_').replace('數學段考複習', '理化段考複習')
s = s.replace('// 節次（數學以資料檔的 secs 分類）', '// 節次（理化以資料檔的 secs 分類）')
s = s.replace('/* ---------- 數學 ---------- */', '/* ---------- 算式（KaTeX） ---------- */')
# 資料檔
tags = re.findall(r'<script src="data/m[^"]+\.js"></script>\n?', s)
assert tags, 'math data tags not found'
first = s.index(tags[0])
for t in tags: s = s.replace(t, '', 1)
s = s[:first] + ''.join('<script src="data/%s"></script>\n' % f for f in phy) + s[first:]
# 段考分組：第三、四章是二段，第五章以後是三段
a = "/* 段考分組：2-x、3-x 是二段；4-x 以後（含第 5 章、期末總複習）是三段（期末） */"
assert a in s; s = s.replace(a, "/* 段考分組：第三、四章是二段；第五章以後是三段（期末） */")
a = "const stageOf = id => /^m[23]-/.test(id) ? '2' : '3';"
assert a in s; s = s.replace(a, "const stageOf = id => /-ch[34]$|-[34]$/.test(id) ? '2' : '3';")
s = s.replace("'重點題精選')\"><span class=\"ico\">⭐</span><b>重點題精選</b>", "'必考精選')\"><span class=\"ico\">⭐</span><b>必考精選</b>")
open(os.path.join(ROOT, 'science', 'app.html'), 'w', encoding='utf-8').write(s)
# KaTeX 檔案
dst = os.path.join(ROOT, 'science', 'katex')
if not os.path.exists(dst): shutil.copytree(os.path.join(ROOT, 'math', 'katex'), dst)
print('science/app.html ← math/app.html；理化資料檔：', phy)
