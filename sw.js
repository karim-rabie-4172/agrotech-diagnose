/* v517: الـservice worker اتقفل. بيلغي نفسه ويمسح كل الكاشات، وأي طلب بيروح للشبكة على طول. */
self.addEventListener('install', function(){ self.skipWaiting(); });
self.addEventListener('activate', function(e){
  e.waitUntil(
    caches.keys().then(function(ks){ return Promise.all(ks.map(function(k){ return caches.delete(k); })); })
      .then(function(){ return self.registration.unregister(); })
      .then(function(){ return self.clients.claim(); })
      .catch(function(){})
  );
});
self.addEventListener('fetch', function(){});
