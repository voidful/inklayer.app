'use strict';

// Each build stamps its own BUILD (tool/build_web_app.sh,
// tool/build_web_viewer.sh), so a release replaces the cached code instead
// of serving the last one. Caches are named for this worker's scope (/app/,
// /viewer/), so the app and the viewer on one site keep theirs apart.
const BUILD = '20261224004143';
const SCOPE = new URL(self.registration.scope).pathname;
const CACHE_PREFIX = `inklayer-pwa-${SCOPE}`;
const CACHE_VERSION = `${CACHE_PREFIX}${BUILD}`;
const APP_SHELL = [
  './',
  './index.html',
  './flutter_bootstrap.js?v=6f3e0abca0197195',
  './main.dart.js?v=bce515689b716033',
  './ga-config.js',
  './analytics.js',
  './manifest.json',
  './offline.html',
  './favicon.png',
  './icons/Icon-192.png',
  './icons/Icon-512.png',
  './icons/Icon-maskable-192.png',
  './icons/Icon-maskable-512.png',
];

const OPTIONAL_PAGES = [
  './privacy.html',
  './privacy/',
  './privacy/index.html',
  './privacy.zh-TW.html',
  './support.html',
  './support/',
  './support/index.html',
  './support.zh-TW.html',
];

const CACHEABLE_EXTENSIONS = [
  '.js',
  '.mjs',
  '.css',
  '.wasm',
  '.json',
  '.bin',
  '.otf',
  '.ttf',
  '.woff2',
  '.png',
  '.jpg',
  '.jpeg',
  '.webp',
  '.svg',
  '.frag',
  '.txt',
];

const NAVIGATE_TIMEOUT_MS = 1500;

self.addEventListener('install', (event) => {
  event.waitUntil(installShell());
});

async function installShell() {
  const cache = await caches.open(CACHE_VERSION);
  // A new CacheStorage name does not invalidate the browser's HTTP cache.
  const fresh = (path) => {
    const url = new URL(path, self.registration.scope);
    // The release scripts hash these two files. Reuse the exact response
    // already downloaded for boot, even on a connection with a high RTT.
    // Development builds and all mutable shell URLs must still be refreshed.
    if (/^\.\/(?:main\.dart|flutter_bootstrap)\.js\?v=[0-9a-f]{16}$/.test(path)) {
      return new Request(url, { cache: 'force-cache' });
    }
    return new Request(url, { cache: 'reload' });
  };
  await cache.addAll(APP_SHELL.map(fresh));
  // Published /app/ and /viewer/ use the site's separate legal pages.
  await Promise.all(OPTIONAL_PAGES.map((path) => cache.add(fresh(path)).catch(() => {})));
  await self.skipWaiting();
}

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter(
              (key) =>
                (key.startsWith(CACHE_PREFIX) && key !== CACHE_VERSION) ||
                // Caches from before they were named for their scope.
                /^inklayer-pwa-v\d+$/.test(key),
            )
            .map((key) => caches.delete(key)),
        ),
      )
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') {
    return;
  }

  if (request.mode === 'navigate') {
    event.respondWith(networkFirstPage(request, event));
    return;
  }

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) {
    return;
  }

  event.respondWith(cacheFirstAsset(request));
});

async function networkFirstPage(request, event) {
  const cache = await caches.open(CACHE_VERSION);
  const cached =
    (await cache.match(request)) || (await cache.match('./index.html'));

  const networkFetch = fetch(request, { cache: 'no-cache' }).then(async (response) => {
    if (response.ok) {
      await cache.put(request, response.clone());
    }
    return response;
  });

  if (cached) {
    // Keep the background refresh alive even if the cached shell wins the race.
    event.waitUntil(networkFetch.catch(() => {}));
    return Promise.race([
      networkFetch.catch(() => cached),
      new Promise((resolve) => setTimeout(() => resolve(cached), NAVIGATE_TIMEOUT_MS)),
    ]);
  }

  try {
    return await networkFetch;
  } catch (_) {
    return (await cache.match('./offline.html')) || Response.error();
  }
}

async function cacheFirstAsset(request) {
  const cache = await caches.open(CACHE_VERSION);
  const cached = await cache.match(request);
  if (cached) {
    return cached;
  }

  if (!shouldCache(request)) return fetch(request);
  const response = await fetch(request, { cache: 'no-cache' });
  if (response.ok) {
    await cache.put(request, response.clone());
  }
  return response;
}

function shouldCache(request) {
  const url = new URL(request.url);
  if (['font', 'image', 'script', 'style'].includes(request.destination)) {
    return true;
  }
  if (url.pathname.endsWith('/assets/NOTICES')) {
    return true;
  }
  return CACHEABLE_EXTENSIONS.some((ext) => url.pathname.endsWith(ext));
}
