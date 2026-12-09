/* أجرو تيك — Service Worker: الموقع يفتح في الحقل من غير شبكة.
   الصفحات والسكربتات: الشبكة الأول (عشان أي تحديث يظهر على طول) والكاش لو الشبكة وقعت.
   الصور و PDF: الكاش الأول. */
const CACHE_NAME='agrotech-pwa-v514';
const V='514';
const CORE=[
  './','./index.html','./crop.html','./crops.html','./diseases.html','./diseases-index.html',
  './library.html','./program.html','./spray.html','./tank.html','./weeds.html','./myfarm.html',
  './calendar.html','./when.html','./phi.html','./gallery.html','./usage.html','./farm.html','./mix.html','./questions.html','./daily.html','./rx.html','./videos.html','./banned.html','./actives.html','./products.html','./camera.html',
  './spray-weather.html','./reports.html','./rotation.html','./today.html','./quiz.html','./diagnose.html','./nutrients.html','./compare.html',
  './symptoms.html','./terms.html','./audio.html','./about.html','./sources.html','./stats.html','./log.html','./fert.html',
  './fonts/cairo.css?v='+V,'./fonts/cairo/cairo-cQyyS4J0.woff2','./fonts/cairo/cairo-kSscRiyS.woff2','./fonts/cairo/cairo-cSCyS4J0.woff2',
  './styles.css?v='+V,'./manifest.json','./icons/agrotech-icon.svg','./favicon.ico','./icons/agrotech-32.png','./icons/agrotech-180.png','./icons/brand/logo-emblem-sm.png','./audio/intro.mp3?v='+V,
  './js/defs.js?v='+V,'./js/site-widgets.js?v='+V,'./js/pwa-install.js?v='+V,'./js/agro-search.js?v='+V,'./js/agro-groups.js?v='+V,
  './js/agro-weather.js?v='+V,'./js/book2026.js?v='+V,'./js/crop-tiles.js?v='+V,'./js/splash.js?v='+V,'./js/share.js?v='+V,'./js/visits.js?v='+V,'./js/season.js?v='+V,
  './data/crops.json?v='+V,'./data/crop-counts.json?v='+V,'./data/weeds.json?v='+V,'./data/calendar.json?v='+V,
  './data/spray-program.json?v='+V,'./data/active-groups.json?v='+V,'./data/banned-pesticides.json?v='+V,
  './data/disease-images.json?v='+V,'./data/quiz-pool.json?v='+V,'./data/glossary.json?v='+V,'./data/phi.json?v='+V,'./data/daily-articles.json?v='+V,'./data/rx.json?v='+V,'./data/weeds-species.json?v='+V,'./data/symptom-index.json?v='+V,'./data/crop-weeds.json?v='+V,'./data/videos.json?v='+V,'./data/fertilization.json?v='+V
];
/* الملفات الكبيرة (المكتبة وبيانات الموقع) بتتكاش أول مرة تتفتح، أو لما المستخدم يضغط «نزّل الموقع» */
const HEAVY=['./data/daily-pool.json','./data/library.json','./data/book2026.json','./data/products.json','./data/rates.json','./data/extra-pests.json','./data/actives-ar.json'];

self.addEventListener('install',e=>{
  e.waitUntil(caches.open(CACHE_NAME)
    .then(c=>Promise.all(CORE.map(u=>c.add(u).catch(()=>null))))
    .then(()=>self.skipWaiting()));
});
self.addEventListener('activate',e=>{
  e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE_NAME).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
});
self.addEventListener('message',e=>{
  const d=e.data||{};
  if(d.type==='SKIP_WAITING') self.skipWaiting();
  if(d.type==='WARM'){
    const list=CORE.concat(HEAVY);
    e.waitUntil(caches.open(CACHE_NAME).then(async c=>{
      let done=0, failed=0;
      for(const u of list){
        try{ const r=await fetch(u,{cache:'reload'}); if(r.ok) await c.put(u,r); else failed++; }
        catch(_){ failed++; }
        done++;
        const cs=await self.clients.matchAll();
        cs.forEach(cl=>cl.postMessage({type:'WARM_PROGRESS',done,total:list.length,failed}));
      }
    }));
  }
});
self.addEventListener('fetch',e=>{
  const req=e.request;
  if(req.method!=='GET') return;
  const url=new URL(req.url);
  if(url.origin!==self.location.origin) return;
  const dest=req.destination;
  const fresh=(req.mode==='navigate'||dest==='document'||dest==='script'||dest==='style'||dest==='json'||url.pathname.endsWith('.js')||url.pathname.endsWith('.json')||url.pathname.endsWith('.css'));
  if(fresh){
    e.respondWith(fetch(req).then(r=>{
      if(r.ok){ const cp=r.clone(); caches.open(CACHE_NAME).then(c=>c.put(req,cp)); }
      return r;
    }).catch(()=>caches.match(req).then(hit=>hit||(req.mode==='navigate'?caches.match('./index.html'):null))));
    return;
  }
  e.respondWith(caches.match(req).then(cached=>{
    const net=fetch(req).then(r=>{ if(r.ok){ const cp=r.clone(); caches.open(CACHE_NAME).then(c=>c.put(req,cp)); } return r; }).catch(()=>null);
    if(cached){ e.waitUntil(net); return cached; }
    return net.then(r=>r||caches.match('./index.html'));
  }));
});
