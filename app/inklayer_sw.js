'use strict';

// Each build stamps its own BUILD (tool/build_web_app.sh,
// tool/build_web_viewer.sh), so a release replaces the cached code instead
// of serving the last one. Caches are named for this worker's scope (/app/,
// /viewer/), so the app and the viewer on one site keep theirs apart.
const BUILD = '20261130072300';
const SCOPE = new URL(self.registration.scope).pathname;
const CACHE_PREFIX = `inklayer-pwa-${SCOPE}`;
const CACHE_VERSION = `${CACHE_PREFIX}${BUILD}`;
const APP_SHELL = [
  './',
  './index.html',
  './flutter_bootstrap.js',
  './main.dart.js',
  './ga-config.js',
  './analytics.js',
  './manifest.json',
  './offline.html',
  './privacy.html',
  './privacy/',
  './privacy/index.html',
  './privacy.zh-TW.html',
  './support.html',
  './support/',
  './support/index.html',
  './support.zh-TW.html',
  './favicon.png',
  './icons/Icon-192.png',
  './icons/Icon-512.png',
  './icons/Icon-maskable-192.png',
  './icons/Icon-maskable-512.png',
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
  // Pages a build leaves out (the app and the viewer link to the site's own
  // legal pages) are skipped rather than failing the install.
  event.waitUntil(
    caches
      .open(CACHE_VERSION)
      .then((cache) =>
        Promise.all(APP_SHELL.map((url) => cache.add(url).catch(() => {}))),
      ),
  );
  self.skipWaiting();
});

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

  const networkFetch = fetch(request).then(async (response) => {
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

  const response = await fetch(request);
  if (response.ok && shouldCache(request)) {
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
