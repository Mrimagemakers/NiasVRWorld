// Nia's Number Garden World — offline cache.
// Pages always try the network first (so updates show up right away) and fall back to the
// saved copy when offline; pictures, 3D models and the 3D engine are kept once downloaded.
const CACHE = 'nias-garden-v1';
const CORE = ['./', './index.html', './manifest.webmanifest', './assets/app/icon-192.png', './assets/app/icon-512.png', './assets/title-bg-desktop.jpg', './assets/title-bg-mobile.jpg'];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).catch(() => {})); self.skipWaiting(); });
self.addEventListener('activate', (e) => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('nias-garden-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', (e) => {
  const req = e.request; if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const sameOrigin = url.origin === location.origin;
  const isEngine = url.hostname === 'cdn.jsdelivr.net' && url.pathname.includes('/three@');
  if (req.mode === 'navigate' || (sameOrigin && /\.(html|webmanifest)$|\/$/.test(url.pathname))) {
    e.respondWith(fetch(req).then(r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(ca => ca.put(req, c)); } return r; })
      .catch(() => caches.match(req).then(r => r || caches.match('./index.html'))));
    return;
  }
  if ((sameOrigin && /\.(png|jpg|jpeg|webp|glb|gltf|js|mp3|ogg|wav|json)$/.test(url.pathname) && !url.pathname.endsWith('/sw.js')) || isEngine) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => { if (r.ok || r.type === 'opaque') { const c = r.clone(); caches.open(CACHE).then(ca => ca.put(req, c)); } return r; })));
  }
});
