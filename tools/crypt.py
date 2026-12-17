#!/usr/bin/env python3
"""整站加密（2026-12-02 起）。repo 是公開的，所以題庫、頁面、出處連結都只以加密形式放上 GitHub。

工作檔（明文，不進 git）：app.html、<科>/app.html、<科>/data/*.js、tools/units/、tools/p115/、tools/legacy/
公開檔（進 git）：index.html（密碼閘門）、<科>/index.html、<科>/app.enc（頁面＋資料，加密）、_secret/src.enc（全部工作檔，加密）

用法（密碼向家長確認，放在環境變數 FIFI_PW，不要寫進任何檔案）：
  FIFI_PW=xxxx python3 tools/crypt.py unlock   # clone 之後先解開工作檔
  FIFI_PW=xxxx python3 tools/crypt.py lock     # 改完、commit 之前：重新產生 app.enc／index.html／src.enc，並更新 sw.js
"""
import base64, glob, hashlib, io, json, os, re, sys, tarfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALT = base64.b64decode('ZmlmaS1leGFtLXNhbHQtMjAyNg==')   # 固定 salt：全站共用一把金鑰，輸入一次密碼就能開每一科
ITER = 600000
PAGES = {'': '段考複習', 'math': '數學段考複習', 'science': '理化段考複習', 'social': '社會段考複習', 'chinese': '國文段考複習', 'guowen': '國文講義練習'}
SECRET_DIRS = ['tools/units', 'tools/p115', 'tools/legacy']
SRC = os.path.join(ROOT, '_secret', 'src.enc')


def key():
    pw = os.environ.get('FIFI_PW')
    if not pw: sys.exit('請先設定環境變數 FIFI_PW（網站密碼，向家長確認）')
    return hashlib.pbkdf2_hmac('sha256', pw.encode(), SALT, ITER, 32)


def enc(k, data):
    iv = os.urandom(12)
    return json.dumps({'iv': base64.b64encode(iv).decode(), 'ct': base64.b64encode(AESGCM(k).encrypt(iv, data, None)).decode()})


def dec(k, s):
    o = json.loads(s)
    return AESGCM(k).decrypt(base64.b64decode(o['iv']), base64.b64decode(o['ct']), None)


# 頁面在 document.write 之後才「載入」：DOMContentLoaded／load 改由這段在解析完時呼叫（之後才註冊的也會馬上執行）
SHIM = r"""<script>(function(){var q={DOMContentLoaded:[],load:[]},done=false,wa=window.addEventListener.bind(window),da=document.addEventListener.bind(document);
function run(t,f){try{f.call(window,new Event(t))}catch(e){console.error(e)}}
function hook(o){return function(t,f,x){if(t in q){if(done)setTimeout(function(){run(t,f)},0);else q[t].push(f);return}return o(t,f,x)}}
window.addEventListener=hook(wa);document.addEventListener=hook(da);
window.__fifiReady=function(){if(done)return;done=true;['DOMContentLoaded','load'].forEach(function(t){q[t].splice(0).forEach(function(f){run(t,f)})})};})();</script>
"""


def bundle(subj):
    d = os.path.join(ROOT, subj)
    h = open(os.path.join(d, 'app.html'), encoding='utf-8').read()
    def inline(m):
        js = open(os.path.join(d, m.group(1)), encoding='utf-8').read().replace('</script', '<\\/script')
        return '<script>\n' + js + '\n</script>'
    h = re.sub(r'<script src="(data/[^"]+\.js)"></script>', inline, h)
    h = re.sub(r'(<head[^>]*>)', lambda m: m.group(1) + '\n' + SHIM, h, count=1)
    h = h.replace('</body>', '<script>setTimeout(function(){window.__fifiReady&&__fifiReady()},0)</script>\n</body>', 1)
    return h.encode('utf-8')


LOADER = open(os.path.join(ROOT, 'tools', 'loader.html'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'tools', 'loader.html')) else None


def fix_sw(subj, ver):
    sp = os.path.join(ROOT, subj, 'sw.js')
    if not os.path.exists(sp): return
    s = open(sp, encoding='utf-8').read()
    m = re.search(r'const FILES = (\[.*?\]);', s, re.S)
    files = [f for f in json.loads(m.group(1)) if not f.startswith('data/') and f != 'app.html']
    if 'app.enc' not in files: files.insert(files.index('index.html') + 1, 'app.enc')
    s = s[:m.start(1)] + json.dumps(files, ensure_ascii=False) + s[m.end(1):]
    s = re.sub(r"const VER = '([a-z]+)-[^']*'", lambda m: "const VER = '%s-%s'" % (m.group(1), ver), s, count=1)
    # app.enc 和頁面一樣先抓網路（拿到最新內容），沒網路才用離線版
    s = s.replace(r"/\/data\/|index\.html$|", r"/\/data\/|app\.enc$|index\.html$|", 1)
    open(sp, 'w', encoding='utf-8').write(s)


def lock():
    k = key()
    for subj, title in PAGES.items():
        d = os.path.join(ROOT, subj)
        plain = bundle(subj); sha = hashlib.sha256(plain).hexdigest()[:12]
        shap = os.path.join(d, 'app.sha')
        old = open(shap).read().strip() if os.path.exists(shap) else ''
        if old != sha or not os.path.exists(os.path.join(d, 'app.enc')):
            open(os.path.join(d, 'app.enc'), 'w').write(enc(k, plain)); open(shap, 'w').write(sha + '\n')
            print('  %-8s 已加密（%s）' % (subj or '首頁', sha))
        else:
            print('  %-8s 沒有變動' % (subj or '首頁'))
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
            LOADER.replace('{{TITLE}}', title).replace('{{SALT}}', base64.b64encode(SALT).decode()).replace('{{ITER}}', str(ITER)))
        fix_sw(subj, sha[:8])
    # 全部工作檔另存一份加密備份，下次 clone 後用 unlock 還原
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as t:
        names = ['app.html'] + ['%s/app.html' % s for s in PAGES if s] + \
            sorted(os.path.relpath(f, ROOT) for s in PAGES if s for f in glob.glob(os.path.join(ROOT, s, 'data', '*.js')))
        for dd in SECRET_DIRS:
            for f in sorted(glob.glob(os.path.join(ROOT, dd, '**', '*'), recursive=True)):
                if os.path.isfile(f) and '__pycache__' not in f: names.append(os.path.relpath(f, ROOT))
        for n in names: t.add(os.path.join(ROOT, n), arcname=n)
    os.makedirs(os.path.dirname(SRC), exist_ok=True)
    open(SRC, 'w').write(enc(k, buf.getvalue()))
    print('  工作檔備份 %d 個 → _secret/src.enc' % len(names))


def unlock():
    k = key()
    try: data = dec(k, open(SRC).read())
    except Exception: sys.exit('密碼錯誤，解不開')
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as t:
        t.extractall(ROOT, filter='data')
        print('  已還原 %d 個工作檔' % len(t.getnames()))


if __name__ == '__main__':
    {'lock': lock, 'unlock': unlock}[sys.argv[1]]()
