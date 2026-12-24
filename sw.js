// Keeps the last copy of each page on the device: network first, stored copy when there is no network or it is slow.
// Only caches whose names start with "trip-" belong to this file.
const CACHE = 'trip-v1', WAIT = 3500;
self.addEventListener('install', e => e.waitUntil(
  caches.open(CACHE).then(c => c.add(new Request('./', { cache: 'no-cache' }))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('trip-') && n !== CACHE).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  const key = u.pathname.endsWith('/index.html') ? new URL('./', u).href : u.origin + u.pathname;
  const net = fetch(r.url, { cache: 'no-cache' }).then(async res => {
    if (res.ok && !res.redirected) await (await caches.open(CACHE)).put(key, res.clone());
    return res;
  });
  const old = async () => {
    const c = await caches.open(CACHE);
    return await c.match(key) || (r.mode === 'navigate' ? await c.match('./') : undefined);
  };
  e.waitUntil(net.catch(() => {}));
  e.respondWith((async () => {
    const slow = new Promise(ok => setTimeout(ok, WAIT)).then(old);
    try {
      const first = await Promise.race([net, slow]);
      if (first && first.status < 500) return first;
      const res = await net;
      return res.status < 500 ? res : (await old()) || res;
    } catch (err) {
      const kept = await old();
      if (kept) return kept;
      throw err;
    }
  })());
});
