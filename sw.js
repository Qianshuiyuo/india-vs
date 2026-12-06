/* 网络优先策略：永远先取线上最新版，断网时才回退缓存。
   旧版「自毁脚本」只用于清理 india-vs.surge.sh 的坏缓存，不要再用。 */
const CACHE = 'india-vs-v11';

self.addEventListener('install', () => self.skipWaiting());

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== location.origin) return;
  event.respondWith((async () => {
    try {
      const fresh = await fetch(request, { cache: 'no-store' });
      /* HTML 页面不进缓存：宁可失败也不要让用户看到上一版的旧页面 */
      if (fresh && fresh.ok && request.mode !== 'navigate' && !(request.headers.get('accept') || '').includes('text/html')) {
        const cache = await caches.open(CACHE);
        cache.put(request, fresh.clone()).catch(() => {});
      }
      return fresh;
    } catch (error) {
      const cached = await caches.match(request);
      if (cached) return cached;
      throw error;
    }
  })());
});
