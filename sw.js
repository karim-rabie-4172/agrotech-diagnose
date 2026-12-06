const CACHE_NAME='agrotech-pwa-v40';
const APP_SHELL=["./","./index.html","./library.html","./camera.html","./spray.html","./actives.html","./crop.html","./data/crops.json","./data/disease-images.json?v=2","./data/rates.json","./data/actives-ar.json","./js/agro-search.js?v=40","./styles.css?v=40","./data/pesticides.json","./manifest.json","./icons/agrotech-icon.svg"];
self.addEventListener('install',event=>{event.waitUntil(caches.open(CACHE_NAME).then(cache=>cache.addAll(APP_SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key!==CACHE_NAME).map(key=>caches.delete(key)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',event=>{const request=event.request;if(request.method!=='GET')return;const url=new URL(request.url);if(url.origin!==self.location.origin)return;
  // الصفحات: الشبكة الأول (عشان أي تحديث يظهر على طول)، والكاش لو مفيش نت
  if(request.mode==='navigate'||request.destination==='document'){
    event.respondWith(fetch(request).then(response=>{if(response.ok){const copy=response.clone();caches.open(CACHE_NAME).then(c=>c.put(request,copy))}return response}).catch(()=>caches.match(request).then(hit=>hit||caches.match('./index.html'))));
    return;
  }
  // الملفات: الكاش الأول مع تحديث في الخلفية
  event.respondWith(caches.match(request).then(cached=>{
    const network=fetch(request).then(response=>{
      if(response.ok){const copy=response.clone();caches.open(CACHE_NAME).then(c=>c.put(request,copy))}
      return response;
    }).catch(()=>null);
    if(cached){event.waitUntil(network);return cached}
    return network.then(r=>r||caches.match('./index.html'));
  }));
});
