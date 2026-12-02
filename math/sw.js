// 自動產生，勿手改
const VER = 'math-baf4ef31';
const FILES = ["./", "index.html", "data/srcpages.js", "data/m2-2.js", "data/m2-3.js", "data/m3-1.js", "data/m3-2.js", "data/m4-1.js", "data/m4-2.js", "data/m4-3.js", "data/m5.js", "katex/auto-render.min.js", "katex/katex.min.css", "katex/katex.min.js", "katex/fonts/KaTeX_AMS-Regular.woff2", "katex/fonts/KaTeX_Caligraphic-Bold.woff2", "katex/fonts/KaTeX_Caligraphic-Regular.woff2", "katex/fonts/KaTeX_Fraktur-Bold.woff2", "katex/fonts/KaTeX_Fraktur-Regular.woff2", "katex/fonts/KaTeX_Main-Bold.woff2", "katex/fonts/KaTeX_Main-BoldItalic.woff2", "katex/fonts/KaTeX_Main-Italic.woff2", "katex/fonts/KaTeX_Main-Regular.woff2", "katex/fonts/KaTeX_Math-BoldItalic.woff2", "katex/fonts/KaTeX_Math-Italic.woff2", "katex/fonts/KaTeX_SansSerif-Bold.woff2", "katex/fonts/KaTeX_SansSerif-Italic.woff2", "katex/fonts/KaTeX_SansSerif-Regular.woff2", "katex/fonts/KaTeX_Script-Regular.woff2", "katex/fonts/KaTeX_Size1-Regular.woff2", "katex/fonts/KaTeX_Size2-Regular.woff2", "katex/fonts/KaTeX_Size3-Regular.woff2", "katex/fonts/KaTeX_Size4-Regular.woff2", "katex/fonts/KaTeX_Typewriter-Regular.woff2", "img/m5-HA14-1.jpg", "img/m5-HA14-2.jpg", "img/m5-HA14-3.jpg", "img/m5-HA14-4.jpg", "img/m5-HA14-5.jpg", "img/m5-HA14-6.jpg", "img/m5-HA14-7.jpg", "img/m5-HA14-8.jpg", "img/m5-HA14-9.jpg", "img/m5-HA14-b1.jpg", "img/m5-HA14-b2.jpg", "img/m5-HA14-b3.jpg", "img/m5-HA14-b4.jpg", "img/m5-HA14-c1.jpg", "img/m5-HA14-c2.jpg", "img/m5-HA14-c3.jpg", "img/m5-HA14-f1.jpg", "img/m5-HA14-f2.jpg", "img/m5-HA14-f3.jpg", "img/m5-HA14-f4.jpg", "img/m5-HB14-1.jpg", "img/m5-HB14-10.jpg", "img/m5-HB14-11.jpg", "img/m5-HB14-3.jpg", "img/m5-HB14-4.jpg", "img/m5-HB14-5.jpg", "img/m5-HB14-6.jpg", "img/m5-HB14-7.jpg", "img/m5-HB14-8.jpg", "img/m5-HB14-9.jpg", "img/m5-HB14-c1.jpg", "img/m5-HB14-c2.jpg", "img/m5-HB14-c3.jpg", "img/m5-HB14-c4.jpg", "img/m5-HB14-f1.jpg", "img/m5-HB14-f2.jpg", "img/m5-HB14-f3.jpg", "img/m5-HB14-f4.jpg", "img/m5-KJ14-1.jpg", "img/m5-KJ14-10.jpg", "img/m5-KJ14-10a.jpg", "img/m5-KJ14-12.jpg", "img/m5-KJ14-2.jpg", "img/m5-KJ14-3.jpg", "img/m5-KJ14-5.jpg", "img/m5-KJ14-6.jpg", "img/m5-KJ14-7.jpg", "img/m5-KJ14-9.jpg", "img/m5-KJ14-c1.jpg", "img/m5-KJ14-c2.jpg", "img/m5-KJ14-c3.jpg", "img/m5-KJ14-f1.jpg", "img/m5-KJ14-f2.jpg", "img/m5-KJ14-f3.jpg", "img/m5-KJ14-f5.jpg", "img/m5-KJ14-f6.jpg", "img/m15-HA-4.jpg", "img/m15-HA-b1.jpg", "img/m15-HA-c2.jpg", "img/m15-HB-10.jpg", "img/m15-HB-c3.jpg", "img/m15-KJ-10.jpg", "img/m15-KJ-11.jpg", "img/m15-KJ-9.jpg", "img/m15-KJ-c1.jpg", "img/m15-HA-2.jpg", "img/m15-HA-8.jpg", "img/m15-HA-9.jpg", "img/m15-HA-b2.jpg", "img/m15-HB-5.jpg", "img/m15-HB-6.jpg", "img/m15-HB-c4.jpg", "img/m15-KJ-4.jpg", "img/m15-KJ-c3.jpg", "img/m15-KJ-f3.jpg", "img/m15-KJ-f5.jpg"];
self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(VER).then(c => Promise.allSettled(FILES.map(f => c.add(new Request(f, {cache: 'reload'}))))));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('math-') && k !== VER).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  const isPage = req.mode === 'navigate' || /\/data\/|index\.html$|\/math\/$/.test(req.url);
  if (isPage) {
    // 先抓網路（拿到最新題目），3 秒沒回應或沒網路就用離線版
    e.respondWith(new Promise(res => {
      let done = false;
      const fallback = () => caches.match(req, {ignoreSearch: true}).then(r => r || caches.match('index.html')).then(r => { if (!done && r) { done = true; res(r); } });
      const t = setTimeout(fallback, 3000);
      fetch(req).then(r => {
        clearTimeout(t);
        if (r.ok) { const cp = r.clone(); caches.open(VER).then(c => c.put(req, cp)); }
        if (!done) { done = true; res(r); }
      }).catch(() => { clearTimeout(t); fallback().then(() => { if (!done) { done = true; res(Response.error()); } }); });
    }));
  } else {
    e.respondWith(caches.match(req, {ignoreSearch: true}).then(r => r || fetch(req).then(n => {
      if (n.ok) { const cp = n.clone(); caches.open(VER).then(c => c.put(req, cp)); }
      return n;
    })));
  }
});
