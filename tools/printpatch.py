# 2026-12-18：iPad 從主畫面圖示開（standalone）時 window.print() 沒反應 → 改成產生 A4 PDF 後跳分享選單（可選列印、存到檔案）。
# Safari 開啟時仍用 window.print()。四科頁面，可重複執行。PDF 用 /lib/html2pdf.bundle.min.js（0.10.2，MIT，放在 repo 不靠 CDN）。
import re, sys
JS = r'''
/*HPPRINT-JS*/
const hpIsApp = () => navigator.standalone === true || (window.matchMedia && matchMedia('(display-mode: standalone)').matches);
function hpLoadLib(){ return window.html2pdf ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement('script'); s.src = '../lib/html2pdf.bundle.min.js'; s.onload = ok; s.onerror = no; document.head.appendChild(s); }); }
async function hpPrint(btn){
  if (!hpIsApp() && !window.HP_FORCE_PDF) return window.print();
  const pg = document.querySelector('#hprint .hpage'); if (!pg) return;
  const old = btn ? btn.textContent : ''; if (btn){ btn.disabled = true; btn.textContent = '產生 PDF 中…'; }
  const keep = pg.getAttribute('style') || '';
  try {
    await hpLoadLib();
    const t = ((pg.querySelector('.ph b') || {}).textContent || '列印').replace(/[\\/:*?"<>|]/g, ' ').trim();
    pg.setAttribute('style', keep + ';padding:0;margin:0;max-width:182mm;width:182mm');
    const blob = await html2pdf().set({ margin: [12, 14, 12, 14], filename: t + '.pdf', image: { type: 'jpeg', quality: 0.95 },
      html2canvas: { scale: 2, useCORS: true, backgroundColor: '#ffffff', scrollY: 0 },
      jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' },
      pagebreak: { mode: ['css', 'legacy'], avoid: ['.pq', '.cpnote', '.cpcalc', '.pu', '.ph', 'img', 'tr'] } }).from(pg).outputPdf('blob');
    pg.setAttribute('style', keep);
    const f = new File([blob], t + '.pdf', { type: 'application/pdf' });
    if (navigator.canShare && navigator.canShare({ files: [f] })){
      try { await navigator.share({ files: [f], title: t }); } catch (e) { if (e.name !== 'AbortError') throw e; }
    } else { const a = document.createElement('a'); a.href = URL.createObjectURL(f); a.download = f.name; a.target = '_blank'; document.body.appendChild(a); a.click(); a.remove(); }
  } catch (e) { pg.setAttribute('style', keep); alert('PDF 產生失敗，請確認網路後再試，或改用 Safari 開網站列印。'); }
  if (btn){ btn.disabled = false; btn.textContent = old; }
}
/*HPPRINT-JS-END*/
'''
CSS = """/*HPPRINT-CSS*/
.hpage .pprev .prevbox{background:#fff;border:1px dashed #999;border-radius:4px;padding:.3rem .55rem;margin:.1rem 0 .5rem;font-size:10.5pt}
.hpage .pprev .prevbox::before{content:"前面的題目（這題要接著看）";display:block;font-size:9pt;color:#555;font-weight:700}
.hpage .pprev .pq{display:block;margin:.15rem 0}
/*HPPRINT-CSS-END*/
"""
for subj in (sys.argv[1:] or ['math', 'science', 'social', 'chinese']):
    p = f'{subj}/app.html'; s = open(p, encoding='utf-8').read()
    s = re.sub(r'\n?/\*HPPRINT-JS\*/.*?/\*HPPRINT-JS-END\*/\n?', '\n', s, flags=re.S)
    n = s.count('onclick="window.print()">🖨 列印</button>')
    s = s.replace('onclick="window.print()">🖨 列印</button>', 'onclick="hpPrint(this)">🖨 列印</button>')
    assert 'hpPrint(this)' in s, subj
    i = s.index('</script>', s.index('function renderQuiz(){')); s = s[:i] + JS + s[i:]
    # 列印的「前面的題目」框：.pq 在列印版是 flex（題號＋內容），框裡的題目被擠成好幾欄 → 改成一般段落
    s = re.sub(r'/\*HPPRINT-CSS\*/.*?/\*HPPRINT-CSS-END\*/\n?', '', s, flags=re.S)
    i = s.index('</style>'); s = s[:i] + CSS + s[i:]
    open(p, 'w', encoding='utf-8').write(s); print(subj, n, 'buttons')
