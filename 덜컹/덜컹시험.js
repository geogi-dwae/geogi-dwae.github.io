/* 덜컹 지도의 판단을 지어낸 움직임으로 시험한다: node 덜컹시험.js
   실제 유모차로 잰 자료가 아니다. 바닥의 떨림, 걸음, 위치 오차를 여러 정도로 바꿔 넣는다. */
const { Sense, Ahead, away, pack, unpack } = require('./sense.js');
let ok = 0, bad = [];
const need = (c, m) => c ? ok++ : bad.push(m);
const rand = seed => () => ((seed = seed * 16807 % 2147483647) - 1) / 2147483646;
const LA = 37.28, LO = 127.01, KX = 111320 * Math.cos(LA * Math.PI / 180);
/* o: 바닥 떨림 hum, 걸음 step, 덜컹 bumps[[m, 세기]], 거친 길 rough[[a, b]], 위치 오차 acc, 휴대폰 방향 up, 서기 stops[[m, 초]] */
function ride(o) {
  const r = rand(o.seed || 7), N = () => (r() + r() + r() + r() - 2) * 1.7, V = o.v || 1, up = o.up || [0, 0, 1], hz = o.hz || 60, S = Sense(), len = o.len || 200, truth = [];
  let t = 1000, m = 0, i = 0, wait = 0, gx = 0, gy = 0, nextFix = 0, ring = 0, A = 0, back = null; const stops = [...(o.stops || [])], B = (o.bumps || []).map(b => [...b]);
  while (m < len) {
    if (stops.length && m >= stops[0][0]) wait = stops.shift()[1];
    if (wait > 0) wait -= 1 / hz; else m += V / hz;
    let a = N() * (wait > 0 ? .08 : o.hum ?? .5) + (wait > 0 ? 0 : (o.step || 0) * Math.sin(2 * Math.PI * 1.8 * t / 1000));
    if (wait <= 0 && (o.rough || []).some(([p, q]) => m >= p && m <= q)) a += N() * (o.rasp || 2.2);
    if (B.length && m >= B[0][0]) { const b = B.shift(); truth.push([b[0], t]); A = b[1]; ring = t; back = { t: t + 450 / V, p: b[1] * .8 } }
    if (back && t >= back.t) { A = back.p; ring = t; back = null }
    if (A) { const d = (t - ring) / 1000; a += A * Math.exp(-d * 14) * Math.cos(2 * Math.PI * 9 * d); if (d > .6) A = 0 }
    const side = [N() * .3, N() * .3], n = Math.hypot(...up), u = up.map(q => q / n), h = Math.abs(u[2]) < .9 ? [0, 0, 1] : [1, 0, 0], e = [u[1] * h[2] - u[2] * h[1], u[2] * h[0] - u[0] * h[2], u[0] * h[1] - u[1] * h[0]];
    let g = u.map((q, k) => q * (9.81 + a) + e[k] * side[0]);
    if (o.touch && Math.abs(m - o.touch) < 1.2) { const w = Math.sin((m - o.touch + 1.2) / 2.4 * Math.PI) * 1.3; g = [g[0] + 9 * w, g[1] + 6 * w, g[2] - 8 * w] }
    S.push(t, ...g);
    if (t >= nextFix) { nextFix = t + 1000; const q = o.acc || 5; gx = gx * .85 + N() * q * .16; gy = gy * .85 + N() * q * .16; if (!(o.cut && m > o.cut[0] && m < o.cut[1])) S.fix(t, LA + gy / 110950, LO + (m + gx) / KX, q) }
    t += 1000 / hz;
  }
  return { r: S.end(t), truth };
}
const at = m => ({ la: LA, lo: LO + m / KX });
const hit = (R, m, tol) => R.spots.filter(s => away(s, at(m)) <= tol).length;

/* 1. 덜컹한 자리를 찾는가: 유모차마다 다른 떨림, 휴대폰 방향, 걷는 빠르기 */
let found = 0, all = 0, extra = 0, off = [];
for (const hum of [.25, .5, .9, 1.3]) for (const up of [[0, 0, 1], [0, 1, 0], [.4, .8, .45]]) for (const v of [.7, 1, 1.4]) for (const step of [0, .8]) for (let seed = 1; seed <= 3; seed++) {
  const p = 7 + hum * 5, bumps = [[40, p], [95, p * 1.3], [150, p]], { r } = ride({ hum, up, v, step, bumps, seed: seed * 91 + 3 });
  for (const [m] of bumps) { all++; const s = r.spots.filter(s => away(s, at(m)) <= 10); if (s.length) { found++; off.push(away(s[0], at(m))) } }
  extra += r.spots.filter(s => !bumps.some(([m]) => away(s, at(m)) <= 10)).length;
}
need(found / all >= .97, `찾음 ${found}/${all}`); need(extra / (all / 3) <= .05, `엉뚱한 자리 ${extra}`);
off.sort((a, b) => a - b); need(off[Math.floor(off.length * .95)] <= 8, `자리 오차 ${off[Math.floor(off.length * .95)]}`);
/* 2. 덜컹이 없으면 아무것도 남기지 않는가 */
let none = 0; for (const hum of [.2, .6, 1.2, 1.8]) for (const step of [0, 1, 1.8]) for (let seed = 1; seed < 6; seed++)none += ride({ hum, step, seed: seed * 17, len: 300 }).r.spots.length; need(none === 0, `평평한 길에서 ${none}곳`);
/* 3. 거친 길은 자리 여러 개가 아니라 길 하나로 */
for (let seed = 1; seed < 9; seed++) { const { r } = ride({ hum: .5, rough: [[80, 110]], seed: seed * 31 }); need(r.rough.length === 1 && r.rough[0].m > 18 && r.rough[0].m < 48, `거친 길 ${r.rough.map(x => Math.round(x.m))}`); need(r.spots.length <= 1, `거친 길에서 자리 ${r.spots.length}`) }
/* 4. 휴대폰을 만진 때는 세지 않는가 */
for (let seed = 1; seed < 9; seed++) { const { r } = ride({ touch: 100, bumps: [[50, 9], [160, 9]], seed: seed * 13 }); need(hit(r, 100, 12) === 0, '만진 때를 셈'); need(hit(r, 50, 10) === 1 && hit(r, 160, 10) === 1, '만진 때 앞뒤의 자리를 놓침') }
/* 5. 서 있을 때 아이가 타고 내리며 흔들린 것 */
for (let seed = 1; seed < 9; seed++) { const S = Sense(), N = rand(seed * 7); for (let t = 0; t < 4e4; t += 16) { S.push(t, 0, 0, 9.81 + (N() - .5) * .3 + (Math.abs(t - 2e4) < 60 ? 12 : 0)); if (t % 1008 === 0) S.fix(t, LA + (N() - .5) * 1e-5, LO + (N() - .5) * 1e-5, 6) } need(S.end().spots.length === 0, '서 있을 때를 셈') }
/* 6. 위치가 끊긴 사이의 덜컹은 지도에 남기지 않고 몇 번인지 말한다 */
{ const { r } = ride({ bumps: [[100, 10]], cut: [80, 130] }); need(r.spots.length === 0 && r.lost === 1, `위치 없음 ${r.spots.length} ${r.lost}`) }
{ const { r } = ride({ bumps: [[100, 10]], acc: 45 }); need(r.spots.length === 0 && r.lost === 1, '오차가 큰 위치를 씀') }
/* 7. 느린 기기 */
{ let n = 0; for (let s = 1; s < 11; s++)n += hit(ride({ hz: 30, bumps: [[100, 10]], seed: s * 5 }).r, 100, 10); need(n >= 9, `30번 기기 ${n}/10`) }
/* 8. 다시 지날 때 한 번만, 가까워질 때만 */
{ const W = Ahead([{ ...at(100) }]), T = []; for (let m = 0; m < 200; m++) { const x = W(at(m), m * 1000); if (x) T.push(m) } need(T.length === 1 && T[0] >= 74 && T[0] <= 90, `알림 ${T}`); const B = []; for (let m = 200; m > 0; m--) { const x = W(at(m), 1e6 + m); if (x) B.push(m) } need(B.length === 1 && B[0] >= 110 && B[0] <= 126, `돌아올 때 ${B}`) }
{ const W = Ahead([{ ...at(10) }]); let n = 0; for (let m = 12; m < 100; m++)if (W(at(m), m)) n++; need(n === 0, '멀어지는데 말함') }
/* 9. 링크 */
{ const L = [{ ...at(3), k: '턱', day: 20813 * 864e5 }, { ...at(80), k: '', day: 20813 * 864e5 }], o = unpack(pack(L)); need(o.length === 2 && o[0].k === '턱' && away(o[0], L[0]) < 1 && o[1].k === '', '링크'); for (const x of ['', 'abc', '%%%', Buffer.from('{"a":1}').toString('base64'), Buffer.from('[[999,1,0,1],["<b>",2,3,4],null]').toString('base64')])need(unpack(x).length === 0, '망가진 링크 ' + x) }
console.log(`덜컹 통과 ${ok} 실패 ${bad.length}`, `| 찾음 ${found}/${all}, 엉뚱한 자리 ${extra}, 자리 오차 가운데 ${off[off.length >> 1].toFixed(1)}m`); bad.slice(0, 20).forEach(x => console.log(' ', x)); process.exit(bad.length ? 1 : 0);
