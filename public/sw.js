// Always uses the live shop. The saved copy of the page opens only when the phone has no internet.
const NAME = 'km-1';
self.addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(['/', '/km.js', '/icon-192.png'])).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== NAME).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/api/') || u.pathname.startsWith('/_blob/')) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok && ['/', '/km.js'].includes(u.pathname)) { const c = r.clone(); e.waitUntil(caches.open(NAME).then(x => x.put(u.pathname, c))) } return r }).catch(async () => (await caches.match(u.pathname)) || Response.error()));
});
