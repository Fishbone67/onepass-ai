/* OnePass Chat service worker: network-first HTML + network-first same-origin assets,
   cache as offline fallback only. Cache name bumps with every release. */
const CACHE = 'onepass-v20261212-brand1';
const ASSETS = [
  './', './index.html', './dashboard.html', './agents.html', './auth.js', './auth-config.js', './assets/model-info.js', './assets/model-desc-i18n.js',
  './fonts/inter-400-latin.woff2', './fonts/inter-400-latin-ext.woff2',
  './fonts/inter-600-latin.woff2', './fonts/inter-600-latin-ext.woff2',
  './fonts/inter-700-latin.woff2', './fonts/inter-700-latin-ext.woff2'
];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys =>
    Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))
  ).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  /* never touch third-party API traffic (OpenRouter, Supabase, etc.) */
  if (url.origin !== location.origin) return;
  const isHTML = req.mode === 'navigate' || (req.headers.get('accept') || '').includes('text/html');
  /* network-first for everything same-origin: fresh HTML/CSS/JS whenever online,
     cached copy only as offline fallback */
  e.respondWith(fetch(req).then(res => {
    const copy = res.clone();
    caches.open(CACHE).then(c => c.put(req, copy));
    return res;
  }).catch(() => caches.match(req).then(hit => hit || (isHTML ? caches.match('./index.html') : Response.error()))));
});
