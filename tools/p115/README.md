# 115 年考卷整理工具（社會科）

1. 把來源 PDF 用 device_stage_files 複製進來（翰林社會 A/B 學用＋簡答；金安各科單獨 PDF：`金安/社會/115上 金安 翰版 <科>科2上A卷_學用.pdf`）。
2. `pdftoppm -r 130` 把要做的頁轉成圖片看題目；翰林社會：地理 1–18、歷史 19–36、公民 37–54 頁，卷 n 在該科第 2n−1、2n 頁；金安單科 PDF 卷 n 在第 2n−1、2n 頁。
3. 每份卷寫一個轉錄檔（放 /home/claude/work，格式見 example_geo4_J5.py）：
   `P(卷, 卷號, '第 1 題'|'題組 (一) 1'|'進階思考題 1'|'實戰模擬題 1', 觀念id, 題目, [4 選項], 答案0起算, 解析, ctx=題組文章, fig=圖表文字, img=(卷,頁,(x1,y1,x2,y2)))`
   img 座標用 130 dpi 頁圖的像素。答案逐題驗算，簡答錯就改並記下告訴家長。
4. `python3 -I tools/p115/merge_unit.py social/data/<單元>.js <id前綴> <geo|hist> 模組...`（要先把 common.py 放到同一工作資料夾或用 P115_WORK 指定）
   → 以 220 dpi 截圖存到 social/img、append 題目、自動標重複（結果在 /tmp/dups.txt、新圖清單 /tmp/newimgs.txt）。
   **歷史的 PDF 設定要先在 merge_unit.py 的 PDF 字典確認路徑**。
5. 把新圖拼成縮圖檢查（裁到題目文字、▶圖(x) 標籤、缺一角的要重截）。
6. 看 /tmp/dups.txt 中標 `---` 但相似度高的，人工比對正確選項文字後，用
   `python3 -I tools/p115/finish_unit.py social/data/<單元>.js 'a=b,c=d'` 補標重複、加「115 年段考卷新題」叢集、重算題數、圖片加進 sw.js。
7. `mkunit.bump('social')` → `tools/check.py social` → commit／push。
