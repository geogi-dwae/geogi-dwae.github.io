/* 덜컹 지도 화면. 고르는 일은 sense.js가 하고, 여기서는 휴대폰의 흔들림과 위치를 받아 보여 준다. 아무것도 보내지 않는다. */
(() => {
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)];
const { Sense, Ahead, away, pack, unpack } = window.덜컹;
const store = { get: k => { try { return localStorage.getItem(k) } catch (e) { return null } }, set: (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); return true } catch (e) { return false } } };
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, near = m => m < 100 ? Math.max(5, Math.round(m / 5) * 5) : Math.round(m / 10) * 10;
let who = store.get('g-who') === 'w' ? 'w' : 's', mode = 'home';
const load = () => { try { const L = JSON.parse(store.get('g-bump')); return Array.isArray(L) ? L.filter(s => s && Number.isFinite(s.la) && Number.isFinite(s.lo)) : [] } catch (e) { return [] } };
let mine = load();
const keep = () => store.set('g-bump', mine.length ? JSON.stringify(mine.slice(-400)) : null);
const day = t => { const d = new Date(t); return `${d.getMonth() + 1}월 ${d.getDate()}일` };
const say = t => { $('#sr').textContent = t; if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return; const u = new SpeechSynthesisUtterance(t), v = speechSynthesis.getVoices().filter(v => /^ko/.test(v.lang)); u.lang = 'ko-KR'; u.voice = v.find(v => v.localService) || v[0] || null; speechSynthesis.speak(u) };
const buzz = p => { try { navigator.vibrate && navigator.vibrate(p) } catch (e) { } };
const show = m => { mode = m; $('#home').hidden = m !== 'home'; $('#live').hidden = m !== 'live' && m !== 'demo'; $('#done').hidden = m !== 'done'; document.body.className = m; $('#cap').hidden = true; $('#lmsg').hidden = true; scrollTo(0, 0) };
const note = (t, q = '#msg') => { $(q).textContent = t || ''; $(q).hidden = !t };

/* ---- 바퀴가 그리는 길 ---- */
const cv = $('#cv'), cx = cv.getContext('2d'), line = []; let W = 0, H = 0, roll = 0, was = 0, lift = 0, speed = 0, flags = [];
const size = () => { const r = $('#scene').getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); k = Math.max(1, Math.min(1.7, r.height / 230)); W = r.width / k; H = r.height / k; cv.width = r.width * d; cv.height = r.height * d; cx.setTransform(d * k, 0, 0, d * k, 0, 0); draw(0) };
function cart(x, y, a) {      // 유모차와 휠체어. 앞바퀴 자리에 땅의 높이가 온다
  cx.save(); cx.translate(x, y); cx.rotate(a); const wheel = (u, r) => { cx.fillStyle = '#34423c'; cx.beginPath(); cx.arc(u, -r, r, 0, 7); cx.fill(); cx.fillStyle = '#e6efe9'; cx.beginPath(); cx.arc(u, -r, r * .5, 0, 7); cx.fill(); cx.strokeStyle = '#34423c'; cx.lineWidth = 2; cx.beginPath(); for (const k of [0, 1, 2]) { const q = roll / r + k * Math.PI / 3; cx.moveTo(u + Math.cos(q) * r * .55, -r + Math.sin(q) * r * .55); cx.lineTo(u - Math.cos(q) * r * .55, -r - Math.sin(q) * r * .55) } cx.stroke() };
  cx.lineCap = cx.lineJoin = 'round';
  if (who === 's') {
    cx.strokeStyle = '#34423c'; cx.lineWidth = 5; cx.beginPath(); cx.moveTo(-42, -13); cx.lineTo(4, -42); cx.moveTo(0, -11); cx.lineTo(-34, -46); cx.lineTo(-62, -78); cx.lineTo(-74, -78); cx.stroke();
    cx.fillStyle = '#ef8a3c'; cx.beginPath(); cx.moveTo(-46, -64); cx.lineTo(16, -64); cx.quadraticCurveTo(14, -34, -14, -34); cx.quadraticCurveTo(-42, -34, -46, -64); cx.fill();
    cx.fillStyle = '#d9672a'; cx.beginPath(); cx.moveTo(-14, -66); cx.arc(-14, -66, 32, Math.PI, Math.PI * 1.5); cx.closePath(); cx.fill();
    cx.fillStyle = '#fff'; cx.strokeStyle = '#14201b'; cx.lineWidth = 2.5; cx.beginPath(); cx.roundRect(-74, -96, 12, 22, 3); cx.fill(); cx.stroke(); wheel(-42, 13); wheel(0, 11);
  } else {
    cx.strokeStyle = '#34423c'; cx.lineWidth = 5; cx.beginPath(); cx.moveTo(-58, -66); cx.lineTo(-46, -66); cx.lineTo(-40, -36); cx.lineTo(-2, -36); cx.lineTo(8, -10); cx.lineTo(18, -10); cx.stroke();
    cx.fillStyle = '#ef8a3c'; cx.beginPath(); cx.roundRect(-46, -46, 42, 10, 4); cx.fill(); cx.fillStyle = '#2c6e8f'; cx.beginPath(); cx.roundRect(-44, -80, 22, 38, 8); cx.fill(); cx.strokeStyle = '#33506a'; cx.lineWidth = 9; cx.beginPath(); cx.moveTo(-32, -48); cx.lineTo(-4, -48); cx.lineTo(6, -18); cx.stroke();
    cx.fillStyle = '#e9b48c'; cx.beginPath(); cx.arc(-32, -92, 10, 0, 7); cx.fill(); cx.fillStyle = '#2b2320'; cx.beginPath(); cx.arc(-33, -95, 10, Math.PI * .95, Math.PI * 1.95); cx.fill();
    cx.fillStyle = '#fff'; cx.strokeStyle = '#14201b'; cx.lineWidth = 2.5; cx.beginPath(); cx.roundRect(-14, -66, 12, 20, 3); cx.fill(); cx.stroke(); wheel(-34, 21); wheel(4, 8);
  } cx.restore();
}
function draw(dt) {
  if (!W) return; const y0 = H - 46, X = W * .62; cx.clearRect(0, 0, W, H);
  const far = roll * .06, near = roll * .3, hill = x => y0 - 40 - 16 * Math.sin((x + roll * .15) / 95) - 9 * Math.sin((x + roll * .15) / 41), loop = (i, gap, off) => { const n = Math.ceil((W + 160) / gap); return ((i * gap - off) % (n * gap) + n * gap) % (n * gap) - 80 };
  cx.fillStyle = '#ffffffb0'; for (let i = 0; i < Math.ceil((W + 160) / 190); i++) { const x = loop(i, 190, far), y = 30 + i % 2 * 22; for (const [a, b, r] of [[0, 0, 11], [14, -6, 14], [30, 0, 10]]) { cx.beginPath(); cx.arc(x + a, y + b, r, 0, 7); cx.fill() } }
  cx.fillStyle = '#b9dcae'; cx.beginPath(); cx.moveTo(0, H); for (let x = 0; x < W + 12; x += 12)cx.lineTo(x, y0 - 40 - 16 * Math.sin((x + roll * .15) / 95) - 9 * Math.sin((x + roll * .15) / 41)); cx.lineTo(W, H); cx.fill();
  for (let i = 0; i < Math.ceil((W + 160) / 74); i++) { const x = loop(i, 74, near) + i * 29 % 23, h = 15 + i * 7 % 9; cx.fillStyle = '#8b6b4a'; cx.fillRect(x - 2, y0 - 16, 4, 16); cx.fillStyle = i % 3 ? '#78b586' : '#94c787'; cx.beginPath(); cx.arc(x, y0 - 16 - h * .7, h * .8, 0, 7); cx.fill() }
  const at = x => { const i = line.length - 1 - (X - x) / 2; return x >= X ? 0 : line[Math.max(0, Math.round(i))]?.h || 0 };
  cx.fillStyle = '#e7dcc0'; cx.beginPath(); cx.moveTo(0, H); for (let x = 0; x <= W; x += 2)cx.lineTo(x, y0 - at(x)); cx.lineTo(W, H); cx.fill();
  cx.strokeStyle = '#8b7a52'; cx.lineWidth = 3; cx.lineJoin = 'round'; cx.beginPath(); for (let x = 0; x <= X; x += 2)x ? cx.lineTo(x, y0 - at(x)) : cx.moveTo(x, y0 - at(x)); cx.stroke(); cx.strokeStyle = '#b9ab87'; cx.setLineDash([2, 8]); cx.beginPath(); cx.moveTo(X, y0); cx.lineTo(W, y0); cx.stroke(); cx.setLineDash([]);
  for (const f of flags) { const x = X - (roll - f.d); if (x < -30 || x > W) continue; cx.save(); cx.translate(x, y0 - 40); cx.rotate(Math.PI / 4); cx.fillStyle = '#ffd338'; cx.strokeStyle = '#14201b'; cx.lineWidth = 2.5; cx.beginPath(); cx.roundRect(-12, -12, 24, 24, 5); cx.fill(); cx.stroke(); cx.restore(); cx.fillStyle = '#14201b'; cx.font = '800 14px P,sans-serif'; cx.textAlign = 'center'; cx.fillText(f.n, x, y0 - 35); cx.strokeStyle = '#14201b'; cx.lineWidth = 2.5; cx.beginPath(); cx.moveTo(x, y0 - 22); cx.lineTo(x, y0 - 2); cx.stroke() }
  const a = at(X - 2), b = at(X - 44); cart(X, y0 - Math.max(a, b * .5), Math.atan2(b - a, 60));
}
let force = 0;
function frame(t) {
  const dt = Math.min(.05, (t - was) / 1000 || 0); was = t;
  if (!document.hidden) { const go = speed * 74 * dt; roll += go; lift = Math.max(force, lift * Math.exp(-dt * 16)); force = 0; for (carry += go; carry >= 2; carry -= 2) { line.push({ h: Math.min(26, lift * 2.1) }); if (line.length > 700) line.shift() } draw(dt) }
  requestAnimationFrame(frame);
}
let carry = 0; new ResizeObserver(size).observe($('#scene')); requestAnimationFrame(frame);
const feel = v => { force = Math.max(force, Math.max(0, Math.abs(v) - .4)) };

/* ---- 기록 ---- */
let S = null, warn = null, lock = null, watch = null, born = 0, seen = 0, moved = 0, spots = [], result = null, count = 0, timer = 0, demoAt = 0;
const clock = () => performance.now();
const cap = (t, hit) => { $('#cap').textContent = t; $('#cap').className = hit ? 'hit' : ''; $('#cap').hidden = !t; clearTimeout(cap.t); if (hit) cap.t = setTimeout(() => $('#cap').hidden = true, 2600) };
let hitsAt = [];
const lmap = () => { const F = S.fixes; $('#lmap').hidden = F.length < 3; if (F.length > 2) $('#lmap').innerHTML = chart(hitsAt, F, F[F.length - 1]) };
function onhit() { count++; const f = S.fixes[S.fixes.length - 1]; if (f) hitsAt.push({ la: f.la, lo: f.lo }); $('#n1').textContent = count; flags.push({ d: roll, n: count }); cap('덜컹한 자리를 남겼습니다', 1); if (mode === 'live') buzz(60) }
function begin(m) {
  show(m); S = Sense({ hit: onhit, rough: () => cap('거친 길이 이어졌습니다', 1) }); flags = []; hitsAt = []; $('#lmap').hidden = true; count = 0; moved = 0; line.length = 0; $('#n1').textContent = '0'; $('#n2').textContent = '0m'; $('#n3').textContent = '찾는 중';
  $('#stop').textContent = m === 'demo' ? '그만 보기' : '그만 기록하기'; $('#tip').textContent = m === 'demo' ? '연습입니다. 수원 화성 주차장에서 장안문까지 90m를 가며, 지도에 그려진 턱 두 곳에서 흔들리게 했습니다.' : '휴대폰을 달고 평소처럼 걸어 주세요. 처음 4초는 세지 않습니다.';
}
function place(t, la, lo, acc) {
  const p = { la, lo }; $('#n3').textContent = `${Math.max(1, Math.round(acc))}m`;
  if (!S.fix(t, la, lo, acc)) return; lmap(); const F = S.fixes, a = F[F.length - 1], b = place.b; if (!b || F.length === 1) place.b = a; else if (away(a, b) >= Math.max(3, acc * .5)) { moved += away(a, b); place.b = a; $('#n2').textContent = moved < 1000 ? `${Math.round(moved / 5) * 5}m` : `${(moved / 1000).toFixed(1)}km` }
  const x = warn && acc <= 25 && warn(p, Date.now()); if (x) { const k = x.spot.k || '덜컹한 곳', t = `${near(x.d)}미터쯤 가까이에 ${x.spot.from ? '받은' : '지난번에 남긴'} 자리가 있습니다. ${k}입니다.`; cap(t.replace('미터', 'm'), 1); say(t); if (mode === 'live') buzz([200, 80, 200]) }
}
const motion = e => { const a = e.accelerationIncludingGravity; if (!a || a.x == null || !S || mode !== 'live') return; seen++; const v = S.push(clock(), a.x, a.y, a.z); if (v != null) feel(v) };
async function awake() { try { if (navigator.wakeLock && document.visibilityState === 'visible' && !lock) { lock = await navigator.wakeLock.request('screen'); lock.onrelease = () => lock = null; if (mode !== 'live') lock.release() } } catch (e) { } }
$('#start').onclick = async () => {
  note(''); if (!window.DeviceMotionEvent || !isSecureContext || !navigator.geolocation) return note('이 화면에서는 흔들림을 읽을 수 없습니다. 휴대폰의 크롬이나 사파리에서 열어 주세요. 예는 볼 수 있습니다.');
  if (DeviceMotionEvent.requestPermission) try { if (await DeviceMotionEvent.requestPermission() !== 'granted') return note('흔들림을 읽도록 허용해야 기록할 수 있습니다. 창을 닫고 다시 열어 허용을 눌러 주세요.') } catch (e) { return note('흔들림을 읽지 못했습니다. 이 창을 닫고 다시 열어 주세요.') }
  ground = null; begin('live'); seen = 0; place.b = null; warn = Ahead(mine); born = Date.now(); speed = 0; addEventListener('devicemotion', motion); awake(); say('기록을 시작합니다. 휴대폰을 단단히 달아 주세요.');
  watch = navigator.geolocation.watchPosition(p => { if (mode !== 'live') return; note('', '#lmsg'); place(clock() - Math.min(5000, Math.max(0, Date.now() - p.timestamp)), p.coords.latitude, p.coords.longitude, p.coords.accuracy); fixAt = Date.now() }, e => { if (mode !== 'live') return; if (e.code === 1) { halt(); show('home'); note('위치가 꺼져 있어 자리를 남길 수 없습니다. 주소창 옆 설정에서 위치를 허용하고 다시 눌러 주세요.') } else note('위치를 찾지 못하고 있습니다. 건물에서 떨어진 트인 곳으로 가 주세요.', '#lmsg') }, { enableHighAccuracy: true, maximumAge: 0, timeout: 20000 });
  let fixAt = Date.now(); clearInterval(timer); timer = setInterval(() => {
    if (mode !== 'live') return; const F = S.fixes.slice(-6); speed = F.length > 1 && away(F[0], F[F.length - 1]) > 2.5 ? 1 : .12;
    if (!seen && Date.now() - born > 3000) { halt(); show('home'); return note('이 기기에서는 흔들림이 들어오지 않습니다. 휴대폰의 크롬이나 사파리에서 열어 주세요. 예는 볼 수 있습니다.') }
    if (Date.now() - fixAt > 15000) { $('#n3').textContent = '찾는 중'; note('위치를 놓쳤습니다. 다시 찾을 때까지 덜컹한 자리는 지도에 남지 않습니다.', '#lmsg') }
  }, 1000);
};
function halt() { removeEventListener('devicemotion', motion); if (watch != null) navigator.geolocation.clearWatch(watch); watch = null; clearInterval(timer); cancelAnimationFrame(demoAt); demoAt = 0; if (lock) lock.release(); speed = calm ? 0 : .5; if (window.speechSynthesis) speechSynthesis.cancel() }
$('#stop').onclick = () => { const d = mode === 'demo'; halt(); finish(d) };
document.addEventListener('visibilitychange', () => { if (mode === 'live') { if (document.visibilityState === 'visible') { awake(); note('화면이 꺼진 동안에는 기록하지 못했습니다.', '#lmsg') } } });
addEventListener('pagehide', () => { if (mode === 'live') { const r = S.end(); add(r.spots); keep() } });

/* 예: 진짜 지도의 길 위에서 지어낸 흔들림을 같은 판단(sense.js)에 넣는다 */
$('#demo').onclick = async () => {
  let D; try { const r = await fetch('../walk/m/' + encodeURIComponent('수원-화성') + '.json'); if (!r.ok) throw 0; D = await r.json() } catch (e) { return note('예를 불러오지 못했습니다. 인터넷 연결을 확인하고 다시 눌러 주세요.') }
  note(''); ground = scan(D); begin('demo'); warn = null; place.b = null; speed = 1.3; const R = 동행.route(D), B = R.ev.filter(e => e.k === 'kb').map(e => (e.a + e.b) / 2), t0 = clock() - 3600, LEAD = 4200, WALK = 15000, V = R.L / WALK; let t = 0, ring = -1e9, i = 0, next = 0;
  const step = () => { if (mode !== 'demo') return; const now = Math.min(clock() - t0, LEAD + WALK + 1800);
    for (; t < now; t += 16) { const m = Math.max(0, Math.min(R.L, (t - LEAD) * V)); if (i < B.length && m >= B[i]) { ring = t; i++ } const d = (t - ring) / 1000, v = Math.sin(t * .11) * .25 + Math.sin(t * .037) * .2 + (d < .6 ? 11 * Math.exp(-d * 13) * Math.cos(56 * d) : 0); S.push(t, 0, 0, 9.81 + v); feel(v); if (t >= next) { next = t + 1000; const [la, lo] = 동행.toLL(D, ...R.at(m)); place(t, la, lo, 5) } }
    if (now >= LEAD + WALK + 1800) { halt(); finish(true) } else demoAt = requestAnimationFrame(step) }; demoAt = requestAnimationFrame(step);
};

/* ---- 마친 뒤 ---- */
function add(L) { const now = Date.now(), N = []; for (const s of L) { const o = mine.find(m => away(m, s) <= 8); if (o) { o.n = (o.n || 1) + 1; o.day = now; delete o.from; N.push(o) } else { const q = { la: +s.la.toFixed(6), lo: +s.lo.toFixed(6), k: s.k || '', day: now, n: 1, p: s.p > 9 ? 2 : 1 }; if (s.r) q.r = s.r; mine.push(q); N.push(q) } } return N }
let ground = null;
const scan = D => { const L = a => { const o = []; for (let i = 0; i < a.length; i += 2) o.push(((la, lo) => ({ la, lo }))(...동행.toLL(D, a[i] / 2, a[i + 1] / 2))); return o }; return { r: D.r.map(r => [r[1], L(r.slice(2))]), b: D.b.map(b => L(b.slice(1))) } };   // 예에서는 진짜 지도의 길과 건물을 바탕에 깐다
function finish(demo) {
  const r = S.end(), all = [...r.spots, ...r.rough.map(x => ({ la: (x.a.la + x.b.la) / 2, lo: (x.a.lo + x.b.lo) / 2, k: '돌길', p: 5, r: Math.round(x.m), t: x.ta }))].sort((a, b) => a.t - b.t);
  result = { demo, path: r.path, list: demo ? all.map(s => ({ ...s, day: Date.now(), p: s.p > 9 ? 2 : 1 })) : add(all) }; const ok = demo || keep(), n = result.list.length; show('done'); speed = 0; force = 0;
  $('#dh').textContent = n ? `덜컹한 자리 ${n}곳을 남겼습니다` : '덜컹한 자리가 없었습니다';
  $('#dl').textContent = [demo ? '예라서 저장하지는 않았습니다.' : !ok ? '이 휴대폰에 저장하지 못했습니다. 저장 공간이나 비공개 창인지 확인해 주세요.' : n ? '이 휴대폰에 저장했습니다. 다음에 가까이 가면 미리 알려 드립니다.' : r.path.length < 2 ? '위치를 찾지 못해 남기지 못했습니다. 건물 밖에서 다시 해 보세요.' : '평평한 길이었거나, 휴대폰이 느낄 만큼 크지 않았습니다.', r.lost ? `위치를 모르는 사이에 덜컹한 ${r.lost}번은 남기지 못했습니다.` : ''].filter(Boolean).join(' ');
  if (demo && n) say(`덜컹한 자리 ${n}곳을 찾았습니다.`); done();
}
const SH = { 턱: '턱', 돌길: '돌길', 틈: '틈이나 맨홀' };
function rows(ul, L, edit, del) {
  ul.innerHTML = L.map((s, i) => `<li class="${s.r ? 'r' : ''}"><i>${i + 1}</i><span><b>${s.r ? `거친 길 ${near(s.r)}m쯤` : s.k ? SH[s.k] : s.p === 2 ? '세게 덜컹한 곳' : '덜컹한 곳'}</b><span>${result && result.demo ? '예로 남긴 자리' : s.from ? '받은 자리' : day(s.day)}${s.n > 1 ? `, ${s.n}번 덜컹함` : ''}${result && !result.demo || !edit ? ` <a href="https://map.kakao.com/link/map/${encodeURIComponent('덜컹한 곳')},${s.la.toFixed(6)},${s.lo.toFixed(6)}" target="_blank" rel="noopener noreferrer">지도에서 보기</a>` : ''}</span></span><button type="button" class="del" data-i="${i}" aria-label="${i + 1}번 자리 지우기">지우기</button>${edit && !s.r ? `<div class="kind" role="group" aria-label="${i + 1}번은 무엇이었나요">${Object.keys(SH).map(k => `<button type="button" data-i="${i}" data-k="${k}" aria-pressed="${s.k === k}">${SH[k]}</button>`).join('')}</div>` : ''}</li>`).join('');
  ul.querySelectorAll('.del').forEach(b => b.onclick = () => del(L[+b.dataset.i])); ul.querySelectorAll('.kind button').forEach(b => b.onclick = () => { const s = L[+b.dataset.i]; s.k = s.k === b.dataset.k ? '' : b.dataset.k; if (!result.demo) keep(); done(); ul.querySelector(`[data-i="${b.dataset.i}"][data-k="${b.dataset.k}"]`).focus({ preventScroll: true }) });
}
function chart(L, path, me) {
  const P = path && path.length > 1 ? path : [], Z = [...P, ...L]; if (!Z.length) return ''; const o = Z[0], kx = 111320 * Math.cos(o.la * Math.PI / 180), xy = p => [(p.lo - o.lo) * kx, (o.la - p.la) * 110950], Q = Z.map(xy), a = Math.min(...Q.map(q => q[0])), b = Math.max(...Q.map(q => q[0])), c = Math.min(...Q.map(q => q[1])), d = Math.max(...Q.map(q => q[1]));
  const w = Math.max(b - a, (d - c) * 1.2, 40), k = 270 / w, X = q => [187 + (q[0] - (a + b) / 2) * k, 36 + Math.max(0, (90 - (d - c) * k) / 2) + (q[1] - c) * k], h = Math.max(150, (d - c) * k + 92), bar = [5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 1e4, 5e4, 1e5, 5e5].find(m => m * k >= 44) || 1e6;
  const dd = l => l.map((p, i) => (i ? 'L' : 'M') + X(xy(p)).map(v => v.toFixed(1)).join(' ')).join(''), far = L.map(s => X(xy(s))), seat = far.map(q => [...q]);
  /* 가까운 자리끼리는 길 양옆으로 벌리고 가는 선으로 잇는다 */
  for (let i = 1; i < seat.length; i++) if (Math.hypot(far[i][0] - far[i - 1][0], far[i][1] - far[i - 1][1]) < 30) { if (seat[i - 1][0] === far[i - 1][0]) seat[i - 1][0] -= 34; seat[i][0] += seat[i - 1][0] < far[i - 1][0] ? 34 : -34 }
  const lab = (p, t, dy) => { const [x, y] = X(xy(p)), w = t.length * 13 + 14; return `<g transform="translate(${Math.min(370 - w / 2, Math.max(5 + w / 2, x)).toFixed(1)} ${(y + dy).toFixed(1)})"><rect x="${-w / 2}" y="-12" width="${w}" height="24" rx="6" fill="#14201b"/><text text-anchor="middle" y="5" font-size="13" font-weight="800" fill="#fff">${t}</text></g>` };
  return `<svg viewBox="0 0 375 ${Math.round(h)}" role="img" aria-label="덜컹한 자리 ${L.length}곳의 그림. 위쪽이 북쪽">${ground && P.length ? ground.r.map(([w, l]) => `<path d="${dd(l)}" fill="none" stroke="#fffdf6" stroke-width="${Math.max(5, w * k * .5).toFixed(1)}" stroke-linejoin="round" stroke-linecap="round"/>`).join('') + ground.b.map(l => `<path d="${dd(l)}Z" fill="#e2cda9" stroke="#cfb78f"/>`).join('') : ''}<path d="${P.map((p, i) => (i ? 'L' : 'M') + X(xy(p)).map(v => v.toFixed(1)).join(' ')).join('')}" fill="none" stroke="#fffdf6" stroke-width="16" stroke-linejoin="round" stroke-linecap="round"/><path d="${P.map((p, i) => (i ? 'L' : 'M') + X(xy(p)).map(v => v.toFixed(1)).join(' ')).join('')}" fill="none" stroke="#0a5c42" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>${L.map((s, i) => { const [x, y] = seat[i], [u, v] = far[i]; return `${x !== u ? `<path d="M${u.toFixed(1)} ${v.toFixed(1)}L${x.toFixed(1)} ${y.toFixed(1)}" stroke="#14201b" stroke-width="2"/><circle cx="${u.toFixed(1)}" cy="${v.toFixed(1)}" r="4" fill="#14201b"/>` : ''}<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)})"><circle r="13" fill="${s.r ? '#f7a42e' : '#ffd338'}" stroke="#14201b" stroke-width="2.5"/><text text-anchor="middle" y="5" font-size="14" font-weight="800" fill="#14201b">${i + 1}</text></g>` }).join('')}${P.length && !me ? lab(P[0], '출발', P[0].la > P[P.length - 1].la ? -20 : 20) + lab(P[P.length - 1], '도착', P[0].la > P[P.length - 1].la ? 20 : -20) : ''}${me ? (([x, y]) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="15" fill="#2b74f0" opacity=".22"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="8" fill="#2b74f0" stroke="#fff" stroke-width="3"/>`)(X(xy(me))) : ''}<path d="M16 ${h - 22}v6h${(bar * k).toFixed(1)}v-6" fill="none" stroke="#33403a" stroke-width="2"/><text x="${22 + bar * k}" y="${h - 14}" font-size="13" font-weight="800" fill="#33403a">${bar < 1000 ? bar + 'm' : bar / 1000 + 'km'}</text><text x="359" y="${h - 14}" text-anchor="end" font-size="13" font-weight="800" fill="#33403a">위쪽이 북쪽</text></svg>`;
}
const drop = s => { mine = mine.filter(m => m !== s); keep(); if (result) result.list = result.list.filter(m => m !== s) };
function done() { const L = result.list; $('#dmap').innerHTML = chart(L, result.path); $('#dmap').hidden = !$('#dmap').innerHTML; rows($('#dlist'), L, true, s => { drop(s); done() }); $('#dsend').hidden = $('#cutl').hidden = !L.length || result.demo }
function home() { const L = [...mine].reverse(); $('#mine').hidden = !L.length; $('#mineh').textContent = `내가 남긴 자리 ${L.length}곳`; result = null; if (L.length) { rows($('#mlist'), L.slice(0, 20), false, s => { drop(s); home() }) } }
async function send(L) {
  if (!L.length) return $('#sr').textContent = '', alert_('보낼 자리가 없습니다. 출발하고 마친 곳에서 50m 안에만 있었습니다.'); const url = location.href.split('#')[0] + '#b=' + pack(L), text = `유모차나 휠체어로 가면 덜컹하는 자리 ${Math.min(40, L.length)}곳입니다.`;
  if (navigator.share) try { return await navigator.share({ text, url }) } catch (e) { if (e.name === 'AbortError') return }
  try { await navigator.clipboard.writeText(text + ' ' + url); alert_('링크를 복사했습니다. 대화창에 붙여 넣어 보내 주세요.') } catch (e) { prompt('이 링크를 복사해 보내 주세요.', url) }
}
const alert_ = t => { cap(t, 1); $('#sr').textContent = t; $('#scene').scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' }) };
$('#dsend').onclick = () => { const F = result.path, E = $('#cut').checked && F.length ? [F[0], F[F.length - 1]] : []; send(result.list.filter(s => !E.some(e => away(e, s) < 50))) };
$('#send').onclick = () => send([...mine].reverse()); $('#wipe').onclick = () => { if (confirm(`남긴 자리 ${mine.length}곳을 모두 지울까요? 되돌릴 수 없습니다.`)) { mine = []; keep(); home() } };
$('#back').onclick = () => { show('home'); flags = []; speed = calm ? 0 : .5; home() };

/* ---- 처음 ---- */
const sync = () => { $$('.who button').forEach(b => b.setAttribute('aria-pressed', b.dataset.w === who)); $$('main [data-w]').forEach(e => e.hidden = e.dataset.w !== who) };
$$('.who button').forEach(b => b.onclick = () => { who = b.dataset.w; store.set('g-who', who); sync(); draw(0) });
const got = /^#b=/.test(location.hash) ? unpack(location.hash.slice(3)) : [];
if (/^#b=/.test(location.hash)) { if (!got.length) note('받은 링크를 읽지 못했습니다. 보낸 사람에게 다시 받아 주세요.'); else { $('#got').hidden = false; $('#goth').textContent = `덜컹한 자리 ${got.length}곳을 받았습니다`; $('#take').onclick = () => { let n = 0; for (const s of got) if (!mine.some(m => away(m, s) <= 8)) { mine.push({ ...s, n: 1, p: 1 }); n++ } const ok = keep(); $('#got').hidden = true; history.replaceState(null, '', location.pathname); home(); note(!ok ? '이 휴대폰에 저장하지 못했습니다.' : n ? `${n}곳을 저장했습니다. 가까이 가면 미리 알려 드립니다.` : '이미 저장한 자리입니다.') } } }
/* 첫 화면에서도 바퀴가 구른다. 휴대폰을 흔들면 길이 울퉁불퉁해진다(허락이 필요 없는 휴대폰에서만) */
speed = calm ? 0 : .5; if (window.DeviceMotionEvent && !DeviceMotionEvent.requestPermission) { let g = 9.8; addEventListener('devicemotion', e => { const a = e.accelerationIncludingGravity; if (mode !== 'home' || !a || a.x == null) return; const m = Math.hypot(a.x, a.y, a.z); g += (m - g) * .05; feel(m - g) }) }
if (!calm) { const D = [0, 0, .4, 5, 2, .6, 0, 0, .8, 0]; let i = 0; setInterval(() => { if (mode === 'home') { feel(D[i++ % D.length] * (i % 30 < 10 ? 1 : .15)) } }, 260) }
sync(); home();
})();
