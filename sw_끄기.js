/* 인터넷 없이 열기를 걷어 내야 할 때 쓴다. 이 내용을 sw.js로 올리면, 받아 둔 것을 모두 지우고 스스로 물러난다. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  const mine = 'gil' + new URL(self.registration.scope).pathname;
  for (const k of await caches.keys()) if (k.startsWith(mine)) await caches.delete(k);
  await self.registration.unregister();
})()));
