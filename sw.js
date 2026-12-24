const VERSION = 'amr-2026.12.24b';
const CORE = ['./', './index.html', './fashion.html', './food.html', './restaurants.html', './realestate.html', './cars.html', './cars-ir.json', './cars-world.json', './banks.html', './insurance.html', './telecom.html', './tourism.html', './payments.html', './connected.html', './defense.html', './entertainment.html', './food-producers.html', './logistics-imports.html', './home-electronics.html', './general-retail.html', './government.html', './police.html', './health.html', './hitech.html', './energy.html', './nonbank-credit.html', './capital-markets.html', './education.html', './state-revenue.html', './manufacturing.html', './construction.html', './wholesale.html', './business-services.html', './media.html', './transport.html', './water.html', './plans-map.html', './oecd.html', './world.html',
  './manifest.webmanifest', './icon-192.png', './icon-512.png', './maskable-512.png',
  './apple-touch-icon.png', './favicon-32.png', './favicon.ico', './logo-horizontal.png', './logo-horizontal-lg.png', './icon-256.png',
  './fonts/heebo-hebrew-300.woff2', './fonts/heebo-hebrew-400.woff2', './fonts/heebo-hebrew-500.woff2', './fonts/heebo-latin-300.woff2', './fonts/heebo-latin-400.woff2', './fonts/heebo-latin-500.woff2', './fonts/inter-tight-latin-300.woff2', './fonts/inter-tight-latin-400.woff2', './fonts/inter-tight-latin-500.woff2'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE.map(u => new Request(u, {cache: 'reload'})))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const isFont = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (url.origin !== location.origin && !isFont) return;

  if (isFont) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
      const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); return res;
    })));
    return;
  }
  // A page open never hangs on a weak connection: after 4 s the stored copy is shown, and the network copy still refreshes the cache.
  const net = fetch(req, {cache: 'no-cache'}).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
    return res;
  }).catch(() => caches.match(req, {ignoreSearch: true})
    .then(hit => hit || (req.mode === 'navigate' ? caches.match('./index.html') : Response.error())));
  if (req.mode !== 'navigate') { e.respondWith(net); return; }
  e.waitUntil(net.catch(() => {}));
  const slow = new Promise(r => setTimeout(r, 4000)).then(() => caches.match(req, {ignoreSearch: true})).then(hit => hit || net);
  e.respondWith(Promise.race([net, slow]));
});
