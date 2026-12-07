const CACHE_NAME='agrotech-pwa-v221';
const APP_SHELL=["./","./index.html","./library.html","./camera.html","./spray.html","./actives.html","./products.html","./log.html","./compare.html","./stats.html","./data/products.json","./js/products.js?v=218","./diseases.html","./diagnose.html","./program.html","./fert.html","./banned.html","./data/spray-program.json","./data/fertilization.json","./data/banned-pesticides.json","./terms.html","./about.html","./sources.html","./visit.html","./calendar.html","./data/calendar.json","./data/about.json","./audio.html","./data/glossary.json","./js/site-widgets.js","./js/season.js?v=218","./js/defs.js?v=218","./nutrients.html","./crop.html","./data/crops.json","./data/disease-images.json?v=218","./data/rates.json","./data/actives-ar.json","./js/agro-search.js?v=218","./styles.css?v=218","./data/pesticides.json","./data/extra-pests.json?v=218","./manifest.json","./icons/agrotech-icon.svg"];
self.addEventListener('install',event=>{event.waitUntil(caches.open(CACHE_NAME).then(cache=>cache.addAll(APP_SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key!==CACHE_NAME).map(key=>caches.delete(key)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',event=>{const request=event.request;if(request.method!=='GET')return;const url=new URL(request.url);if(url.origin!==self.location.origin)return;
  const dest=request.destination;
  const fresh=(request.mode==='navigate'||dest==='document'||dest==='script'||dest==='style'||dest==='json'||url.pathname.endsWith('.js')||url.pathname.endsWith('.json')||url.pathname.endsWith('.css'));
  if(fresh){
    // الشبكة الأول للصفحات والسكربتات والبيانات: أي تحديث يظهر على طول
    event.respondWith(fetch(request).then(response=>{if(response.ok){const copy=response.clone();caches.open(CACHE_NAME).then(c=>c.put(request,copy))}return response}).catch(()=>caches.match(request).then(hit=>hit||(request.mode==='navigate'?caches.match('./index.html'):null))));
    return;
  }
  // باقي الملفات (صور/PDF): الكاش الأول مع تحديث في الخلفية
  event.respondWith(caches.match(request).then(cached=>{
    const network=fetch(request).then(response=>{
      if(response.ok){const copy=response.clone();caches.open(CACHE_NAME).then(c=>c.put(request,copy))}
      return response;
    }).catch(()=>null);
    if(cached){event.waitUntil(network);return cached}
    return network.then(r=>r||caches.match('./index.html'));
  }));
});
