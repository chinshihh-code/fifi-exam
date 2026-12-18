#!/usr/bin/env python3
"""上線前檢查：① 數學式能不能顯示（KaTeX）② 各科頁面點過一輪有沒有錯誤或卡住。

用法： python3 tools/check.py            # 檢查四科
       python3 tools/check.py math       # 只檢查數學
需要：node、playwright（pip install playwright && playwright install chromium）
"""
import subprocess, sys, os, json, asyncio, threading, http.server, functools, socketserver

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBJ = {'math': 'MATH_DATA', 'science': 'SCI_DATA', 'social': 'SOCIAL_DATA', 'chinese': 'CHI_DATA'}
subs = sys.argv[1:] or list(SUBJ)

KJS = r"""
const katex=require(process.argv[2]);const fs=require('fs');global.window={};let bad=0,n=0;
for(const f of process.argv.slice(4)){eval(fs.readFileSync(f,'utf8'));}
for(const u of window[process.argv[3]]||[])for(const q of u.questions){
  const t=[q.q,q.e||'',q.ans||'',...(q.o||[])].join(' ');
  for(const m of t.matchAll(/\$([^$]+)\$|\\\((.+?)\\\)/g)){n++;const s=(m[1]||m[2]).replace(/\\frac/g,'\\dfrac');
    try{katex.renderToString(s,{throwOnError:true})}catch(e){bad++;console.log('  ✘',q.id,s.slice(0,60),'→',e.message.slice(0,70))}}}
console.log('  數學式',n,'個，錯誤',bad,'個');process.exit(bad?1:0);
"""

def katex_check(subj):
    kp = os.path.join(ROOT, 'math', 'katex', 'katex.min.js')
    data = sorted(os.path.join(ROOT, subj, 'data', f) for f in os.listdir(os.path.join(ROOT, subj, 'data')) if f.endswith('.js'))
    open('/tmp/_kc.js', 'w').write(KJS)
    return subprocess.run(['node', '/tmp/_kc.js', kp, SUBJ[subj]] + data).returncode == 0

async def smoke(subj, port):
    from playwright.async_api import async_playwright
    ok = True
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1024, 'height': 1366})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))   # 「放棄未完成測驗？」一律確定
        base = 'http://localhost:%d/%s/app.html' % (port, subj)
        await pg.goto(base); await pg.wait_for_timeout(1200)
        units = await pg.evaluate('DATA.map(u=>u.id)')
        for uid in units:
            await pg.evaluate("id=>{ST.unit=id;ST.quiz=null;go('home')}", uid)
            hs = await pg.evaluate("[...new Set([...document.querySelectorAll('[onclick]')].map(e=>e.getAttribute('onclick')).filter(s=>/^(go|startQuiz|startPaper|startCluster)\\(/.test(s)))]")
            for h in hs:
                try:
                    await asyncio.wait_for(pg.evaluate("h=>{eval(h)}", h), 8)
                    await asyncio.wait_for(pg.evaluate("()=>{const o=document.querySelector('.opt:not([disabled])');if(o)o.click();try{revealFill&&revealFill()}catch(e){}}"), 8)
                    await asyncio.wait_for(pg.evaluate("ST.unit"), 8)
                except Exception as e:
                    ok = False; print('  ✘', uid, h[:60], str(e)[:150])
                await pg.evaluate("id=>{ST.unit=id;go('home')}", uid)
            # 每張重點卡的「常見考法」按鈕都點一次（2026-12-07：社會頁曾漏了 startCluster，首頁測不到）
            cids = await pg.evaluate("id=>DATA.find(u=>u.id===id).concepts.map(c=>c.id)", uid)
            ncl = 0
            for cid in cids:
                await pg.evaluate("a=>{ST.unit=a[0];go('card',{concept:a[1]})}", [uid, cid])
                # 重點卡列印（2026-12-07）：題目卷、答案卷的題數要等於這張卡的題數
                r = await pg.evaluate("c=>{const u=unitOf(ST.unit),k=u.concepts.find(x=>x.id===c),n=cpQs(u,k).length,o=[];for(const a of [false,true]){cpPrint([c],a);o.push(document.querySelectorAll('#hprint .hpage > .pq').length);document.getElementById('hprint').remove();document.body.classList.remove('hprinting')}return [n,o]}", cid)
                if r[1] != [r[0], r[0]]: ok = False; print('  ✘ 重點卡列印題數不符', uid, cid, r)
                await pg.evaluate("a=>{ST.unit=a[0];go('card',{concept:a[1]})}", [uid, cid])
                cs = await pg.evaluate("[...document.querySelectorAll('[onclick^=startCluster]')].map(e=>e.getAttribute('onclick'))")
                for h in cs:
                    ncl += 1
                    try:
                        await asyncio.wait_for(pg.evaluate("h=>{eval(h)}", h), 8)
                        # 做過的組會先跳「只做未做的／上次錯的／整組重做」選擇（2026-12-18）→ 選整組重做
                        await pg.evaluate("()=>{ if (document.getElementById('prun')) prGo('all'); }")
                        if not await pg.evaluate("!!(ST.quiz&&ST.quiz.list.length)"): raise Exception('沒有進入測驗')
                    except Exception as e:
                        ok = False; print('  ✘', uid, cid, h[:60], str(e)[:150])
                    await pg.evaluate("a=>{ST.quiz=null;ST.unit=a[0];go('card',{concept:a[1]})}", [uid, cid])
            print('  %s：常見考法 %d 個' % (uid, ncl))
            # 各份考卷都開一次
            await pg.evaluate("id=>{ST.unit=id;go('papers')}", uid)
            ps = await pg.evaluate("[...document.querySelectorAll('[onclick^=startPaper]')].map(e=>e.getAttribute('onclick'))")
            for h in ps:
                try: await asyncio.wait_for(pg.evaluate("h=>{eval(h)}", h), 8)
                except Exception as e: ok = False; print('  ✘', uid, h, str(e)[:150])
            print('  %s：%d 個按鈕、%d 份考卷' % (uid, len(hs), len(ps)))
        if errs: ok = False; print('  ✘ 頁面錯誤：', errs[:5])
        await b.close()
    return ok

if __name__ == '__main__':
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    H = functools.partial(Q, directory=ROOT)
    srv = socketserver.TCPServer(('127.0.0.1', 0), H); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    allok = True
    for s in subs:
        print('【%s】' % s)
        allok &= katex_check(s)
        allok &= asyncio.run(smoke(s, port))
    srv.shutdown()
    print('全部通過 ✔' if allok else '有問題 ✘（見上方）')
    sys.exit(0 if allok else 1)
