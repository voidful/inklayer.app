// The read-only viewer became InkLayer on the web (/app/). Browsers that
// installed the viewer's service worker update to this one, which clears
// the viewer's caches and removes itself.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((key) => key.startsWith('inklayer-pwa-/viewer/')).map((key) => caches.delete(key))))
      .then(() => self.registration.unregister()),
  );
});
