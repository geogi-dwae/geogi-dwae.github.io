/* 모든 화면이 쓰는 파일. 인터넷 없이 열 준비를 하고(sw.js), 끊겼을 때 알린다. */
(() => {
  const root = new URL('./', document.currentScript.src).href;   // 이 서비스의 맨 위 주소

  // 1. 끊긴 것을 화면에서 알린다
  const bar = document.createElement('p');
  bar.className = 'offl'; bar.setAttribute('role', 'status'); bar.hidden = true;
  document.body.prepend(bar);
  let old = false;   // 신호가 약해 받아 둔 화면이 열렸는지. sw.js가 알려 준다
  const tell = () => { const cut = !navigator.onLine || old; bar.hidden = !cut; bar.textContent = !cut ? '' : navigator.onLine ? '신호가 약해, 받아 둔 화면을 보여 드립니다.' : '인터넷이 끊겨, 받아 둔 화면을 보여 드립니다.' };
  addEventListener('online', tell); addEventListener('offline', tell); tell();

  // 2. 열어 본 장소를 받아 둔다. 데이터를 아끼는 중이면 하지 않는다
  if (!('serviceWorker' in navigator) || !isSecureContext || parent !== window) return;
  navigator.serviceWorker.addEventListener('message', e => { if (e.data && 'old' in e.data) { old = e.data.old; tell() } });
  if (navigator.serviceWorker.controller) navigator.serviceWorker.controller.postMessage({ ask: 1 });
  if (navigator.connection && navigator.connection.saveData) return;
  addEventListener('load', async () => {
    try {
      await navigator.serviceWorker.register(root + 'sw.js', { scope: root });
      const worker = (await navigator.serviceWorker.ready).active;
      const got = performance.getEntriesByType('resource').map(r => r.name).filter(u => !/\.(webm|mp4)$/.test(u));
      worker.postMessage({ keep: [location.href, ...got, ...place()] });
      // 이 화면을 보는 동안 새 판이 켜지면, 열어 본 곳도 새 판으로 다시 받게 한다
      navigator.serviceWorker.addEventListener('controllerchange', () => { const now = navigator.serviceWorker.controller; if (now) now.postMessage({ keep: [] }) });
    } catch (e) { /* 저장을 막아 둔 브라우저에서는 지금처럼 인터넷으로만 쓴다 */ }
  });

  // 장소를 열었으면 그곳의 지도와 길 안내도 함께 받아 둔다
  function place() {
    const link = document.querySelector('.towalk'), name = link && new URL(link.href).searchParams.get('p');
    const here = location.pathname.match(/\/p\/([^/]+)\/$/), pic = here ? [`${root}t/${here[1]}.jpg`] : [];   // 내 장소와 목록에 나오는 작은 그림
    return pic.concat(name ? [`${root}m/${encodeURIComponent(name)}.json`, `${root}walk/m/${encodeURIComponent(name)}.json`] : []);
  }

  // 3. 휴대폰 첫 화면에 두기
  const button = document.querySelector('#inst');
  if (!button) return;
  const how = document.querySelector('#insthow');
  if (matchMedia('(display-mode:standalone)').matches) { button.closest('.inst').hidden = true; return }
  addEventListener('beforeinstallprompt', e => {
    e.preventDefault(); button.hidden = false; how.hidden = true;
    button.onclick = async () => { await e.prompt(); button.hidden = true; how.hidden = false };
  });
})();
