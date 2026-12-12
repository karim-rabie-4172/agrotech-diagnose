/* اجرو تيك جروب — service worker
   النسخة مرتبطة برقم الموقع (v). لما الرقم يتغير، الكاش القديم بيتمسح بالكامل. */
const VER = '573';
const STATIC_CACHE = 'agro-static-' + VER;
const HTML_CACHE = 'agro-html-' + VER;
const KEEP = [STATIC_CACHE, HTML_CACHE];

self.addEventListener('install', function (e) {
  self.skipWaiting();
  /* شاشة «مفيش نت» بتتحفظ مع أول تثبيت عشان تشتغل أوفلاين */
  e.waitUntil(
    caches.open(HTML_CACHE).then(function (c) {
      return Promise.all([
        c.add('/agrotech-diagnose/offline.html').catch(function () {}),
        c.add('/agrotech-diagnose/search.html').catch(function () {})
      ]);
    })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        if (k.indexOf('agro-') === 0 && KEEP.indexOf(k) === -1) return caches.delete(k);
        return null;
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

function isHTML(req, url) {
  if (req.mode === 'navigate') return true;
  if (req.destination === 'document') return true;
  if (/\.html?$/i.test(url.pathname)) return true;
  if (/\/$/.test(url.pathname)) return true;
  return false;
}

function isStatic(url) {
  return /\.(jpe?g|png|webp|svg|gif|ico|bmp|avif|woff2?|ttf|otf|eot)$/i.test(url.pathname);
}

function neverCache(url) {
  return /(^|\/)robots\.txt$/i.test(url.pathname) || /sitemap[^/]*\.xml$/i.test(url.pathname);
}

/* HTML: الشبكة أولاً، ولو مفيش نت نرجّع آخر نسخة من الكاش */
function networkFirst(req) {
  /* cache:'reload' بيتخطى كاش المتصفح نفسه (GitHub Pages بيدّي HTML عمر ١٠ دقايق)،
     فأي تحديث في الصفحة بيبان من أول ما الـservice worker الجديد يشتغل */
  return fetch(req, { cache: 'reload' }).then(function (res) {
    if (res && res.ok && res.type === 'basic') {
      const copy = res.clone();
      caches.open(HTML_CACHE).then(function (c) { c.put(req, copy); });
    }
    return res;
  }).catch(function () {
    return caches.match(req, { ignoreSearch: true }).then(function (hit) {
      return hit || caches.match('/agrotech-diagnose/index.html', { ignoreSearch: true }).then(function (idx) {
        return idx || caches.match('/agrotech-diagnose/offline.html').then(function (off) {
          return off || new Response('مفيش اتصال بالإنترنت، والصفحة مش محفوظة على الجهاز.', {
            status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' }
          });
        });
      });
    });
  });
}

/* الصور والأيقونات والخطوط: الكاش أولاً */
function cacheFirst(req) {
  return caches.match(req).then(function (hit) {
    if (hit) return hit;
    return fetch(req).then(function (res) {
      if (res && res.ok) {
        const copy = res.clone();
        caches.open(STATIC_CACHE).then(function (c) { c.put(req, copy); });
      }
      return res;
    });
  });
}

/* الملفات (JS/CSS): نرجّع الكاش بسرعة ونحدّثه في الخلفية */
function staleWhileRevalidate(req) {
  return caches.match(req).then(function (hit) {
    const net = fetch(req).then(function (res) {
      if (res && res.ok) {
        const copy = res.clone();
        caches.open(STATIC_CACHE).then(function (c) { c.put(req, copy); });
      }
      return res;
    }).catch(function () { return hit; });
    return hit || net;
  });
}

self.addEventListener('fetch', function (e) {
  const req = e.request;
  if (req.method !== 'GET') return;
  let url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;
  if (neverCache(url)) return;
  if (isHTML(req, url)) { e.respondWith(networkFirst(req)); return; }
  if (isStatic(url)) { e.respondWith(cacheFirst(req)); return; }
  e.respondWith(staleWhileRevalidate(req));
});

self.addEventListener('message', function (e) {
  if (e.data === 'skip-waiting' && self.skipWaiting) self.skipWaiting();
});
