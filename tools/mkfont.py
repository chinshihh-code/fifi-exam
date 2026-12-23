#!/usr/bin/env python3
"""列印用備援明體：思源宋體（Noto Serif CJK TC，SIL OFL 1.1）子集 → lib/exam-serif.woff2。
iPad 有內建「宋體-繁」就用內建的；沒有時才下載這個檔。題庫出現新字後可重跑：python3 tools/mkfont.py"""
import glob, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'
from fontTools.ttLib import TTCollection
idx = [i for i, f in enumerate(TTCollection(SRC).fonts) if f['name'].getDebugName(1) == 'Noto Serif CJK TC'][0]
cs = set()
for f in glob.glob(R + '/*/data/*.js') + glob.glob(R + '/*/app.html'): cs |= set(open(f, encoding='utf-8').read())
for a in range(0xA4, 0xC7):                       # Big5 常用字 5401 字
    for b in list(range(0x40, 0x7F)) + list(range(0xA1, 0xFF)):
        try: cs.add(bytes([a, b]).decode('big5'))
        except UnicodeDecodeError: pass
for a, b in ((0x20, 0x7F), (0x3000, 0x3030), (0x3105, 0x3130), (0x2460, 0x2474), (0xFF01, 0xFF5F)): cs |= {chr(c) for c in range(a, b)}
open('/tmp/chars.txt', 'w', encoding='utf-8').write(''.join(sorted(c for c in cs if ord(c) >= 32)))
subprocess.run([sys.executable, '-m', 'fontTools.subset', SRC, f'--font-number={idx}', '--text-file=/tmp/chars.txt', '--flavor=woff2', '--layout-features=', '--no-hinting', f'--output-file={R}/lib/exam-serif.woff2'], check=True)
print(len(cs), 'chars', os.path.getsize(R + '/lib/exam-serif.woff2') // 1024, 'KB')
