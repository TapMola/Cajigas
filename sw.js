const scope = new URL(self.registration.scope);
const owner = scope.pathname.split("/").at(-2);
const cachePrefix = `tapmola-card:${scope.pathname}:`;
const cacheName = `${cachePrefix}v2`;
const address = (path) => new URL(path, scope).href;
const assets = new Set([
  "./", `${owner}.vcf`, "manifest.webmanifest", "icon-180.png", "icon-192.png",
  "icon-512.png", "qr.png", "../styles.css", "../card-tools.js", "../assets/mulish-latin.woff2",
].map(address));

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(cacheName);
    await cache.addAll([...assets].map((url) => new Request(url, { cache: "reload" })));
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys
      .filter((key) => key.startsWith(cachePrefix) && key !== cacheName)
      .map((key) => caches.delete(key)));
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== scope.origin) return;
  url.search = "";
  const key = request.mode === "navigate" && url.href === address("index.html")
    ? scope.href : url.href;
  if (!assets.has(key)) return;

  event.respondWith((async () => {
    const cache = await caches.open(cacheName);
    try {
      const response = await fetch(request);
      if (response.ok && !response.redirected) {
        await cache.put(key, response.clone()).catch(() => {});
      }
      return response;
    } catch (error) {
      const saved = await cache.match(key);
      if (saved) return saved;
      throw error;
    }
  })());
});
