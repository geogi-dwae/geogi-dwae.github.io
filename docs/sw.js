/* 인터넷이 끊겨도 열리게 한다. 인터넷이 되면 언제나 새것을 받고, 안 될 때만 받아 둔 것을 쓴다.
   받아 두는 것: 첫 화면·길 안내·덜컹한 자리의 틀, 그리고 열어 본 장소. 이 휴대폰 안에만 둔다. */
const VER = 'a7ee755930', MINE = 'gil' + new URL(self.registration.scope).pathname, FRAME = MINE + 'frame-' + VER, SEEN = MINE + 'seen';
const CORE = ["./", "common.css", "style.css", "app.js", "fresh.js", "keep.js", "places.js", "scene.js", "map.js", "three.min.js", "p500.woff", "p800.woff", "manifest.webmanifest", "icon/192.png", "ai/", "walk/", "walk/walk.css", "walk/list.js", "walk/logic.js", "walk/walk.js", "walk/nav3d.js", "walk/flat.js", "walk/map.js", "bump/", "bump/bump.css", "bump/bump.js", "bump/sense.js"].map(u => new URL(u, self.registration.scope).href);
const WAIT = 5000;   // 신호가 약해 이만큼 답이 없으면, 받아 둔 것이 있을 때 그것을 먼저 보여 준다

self.addEventListener('install', e => {
  e.waitUntil(caches.open(FRAME).then(c => c.addAll(CORE.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  // 옛 틀만 지운다. 여기서 오래 걸리는 일을 하면 그동안 모든 화면이 멈춘다
  e.waitUntil(caches.keys().then(L => Promise.all(L.filter(k => k.startsWith(MINE + 'frame-') && k !== FRAME).map(k => caches.delete(k)))));
});

const OLD = new Set();   // 받아 둔 것으로 연 화면. 화면이 물으면 알려 준다
const good = r => r && r.ok && r.status === 200 && !r.redirected;
const bare = u => { const x = new URL(u); x.hash = ''; x.search = ''; return x.href };

async function store(url, res) {
  const u = bare(url);
  await (await caches.open(CORE.includes(u) ? FRAME : SEEN)).put(u, res);
}
// 지금 판의 틀을 먼저 찾고, 없으면 열어 본 곳에서 찾는다. 저장소가 고장 나도 화면은 인터넷으로 열린다
const kept = async url => { try { const u = bare(url); return await (await caches.open(FRAME)).match(u) || await (await caches.open(SEEN)).match(u) } catch (e) { return undefined } };

self.addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url);
  // 다른 주소, 영상, 부분 요청은 건드리지 않는다
  if (q.method !== 'GET' || !q.url.startsWith(self.registration.scope) || q.headers.has('range') || /\.(webm|mp4)$/.test(u.pathname)) return;
  e.respondWith((async () => {
    const net = fetch(q).then(r => { if (good(r)) e.waitUntil(store(q.url, r.clone())); return r });
    net.catch(() => {});
    const old = await kept(q.url), page = q.mode === 'navigate';
    // 새 화면에 옛 동작이 섞이지 않게, 받아 둔 화면이 연 것만 오래 기다리지 않고 받아 둔 것을 쓴다
    const hurry = old && (page || OLD.has(e.clientId));
    const back = () => { if (page && e.resultingClientId) OLD.add(e.resultingClientId); return old };
    try {
      const r = await (hurry ? Promise.race([net, new Promise((_, no) => setTimeout(no, WAIT))]) : net);
      return old && r.status >= 500 ? back() : r;
    } catch (err) {
      if (old) return back();
      if (page) return new Response(LOST, { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
      // 받아 두지 못한 그림은 깨진 표시 대신 빈 색으로 둔다
      if (q.destination === 'image') return new Response('<svg xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#dbe6e0"/></svg>', { headers: { 'Content-Type': 'image/svg+xml' } });
      throw err;
    }
  })());
});

// 첫 방문에는 이 파일보다 화면이 먼저 열린다. 그때 받은 것과 그 장소의 지도를 화면이 알려 주면 마저 받아 둔다
self.addEventListener('message', e => {
  if (e.data && e.data.ask) { e.source.postMessage({ old: OLD.has(e.source.id) }); return }
  const L = (e.data && e.data.keep || []).filter(u => u.startsWith(self.registration.scope));
  e.waitUntil(Promise.all(L.map(async u => { if (!await kept(u)) { const r = await fetch(u); if (good(r)) await store(u, r) } }).map(p => p.catch(() => {}))).then(renew));
});

// 틀이 바뀌었으면 열어 본 장소도 같은 판으로 다시 받는다. 화면이 다 열린 뒤에 세 개씩만 한다
async function renew() {
  const c = await caches.open(SEEN), mark = self.registration.scope + '__ver', was = await c.match(mark);
  if (was && await was.text() === VER) return;
  await c.put(mark, new Response(VER));
  const L = (await c.keys()).filter(q => q.url !== mark);
  for (let i = 0; i < L.length; i += 3) await Promise.all(L.slice(i, i + 3).map(async q => {
    try { const r = await fetch(q.url, { cache: 'reload' }); if (good(r)) await c.put(q.url, r); else if (r.status === 404) await c.delete(q.url) } catch (e) { /* 못 받으면 옛것을 그대로 둔다 */ }
  }));
}

const LOST = `<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>인터넷이 끊겼습니다 | 나들이 길동무</title>
<style>body{margin:0;padding:48px 24px;font:500 1rem/1.6 sans-serif;color:#14201b;word-break:keep-all;max-width:480px}h1{font-size:1.625rem;line-height:1.35;margin:0 0 12px}a,button{display:block;box-sizing:border-box;width:100%;margin-top:12px;padding:16px;border:0;border-radius:14px;background:#0a5c42;color:#fff;font:800 1rem/1.4 sans-serif;text-align:center;text-decoration:none}a{background:#e6eeea;color:#14201b}</style>
<h1>인터넷이 끊겨<br>이 화면은 열 수 없습니다</h1><p>아직 열어 본 적이 없는 화면입니다. 전에 열어 본 장소는 인터넷 없이도 볼 수 있습니다.</p><button onclick="location.reload()">다시 열기</button><a href="${self.registration.scope}?mine">내 장소 보기</a>`;
