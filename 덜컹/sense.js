/* 덜컹 지도의 판단: 휴대폰이 느낀 흔들림에서 덜컹한 때를 고르고, 위치 기록에서 그때의 자리를 찾는다.
   화면과 떨어져 있어 시험(덜컹시험.js)도 이것을 쓴다. 턱의 높이를 재는 것이 아니다. 그때 얼마나 흔들렸는지만 안다. */
(() => {
const M_LAT = 110950;
const away = (a, b) => Math.hypot((a.la - b.la) * M_LAT, (a.lo - b.lo) * 111320 * Math.cos(a.la * Math.PI / 180));

const RULE = {
  settle: 4000,     // 켠 뒤 4초는 휴대폰을 다는 시간으로 보고 세지 않는다
  least: 3.2,       // 이보다 약한 흔들림(m/s²)은 덜컹으로 보지 않는다
  times: 4,         // 평소 흔들림의 4배가 넘어야 덜컹이다. 유모차마다 떨리는 정도가 달라 값을 고정하지 않는다
  wheels: 900,      // 앞바퀴와 뒷바퀴가 차례로 넘은 것은 한 번으로 센다
  tilt: 25,         // 휴대폰이 이만큼(도) 기울면 손으로 만진 것이다
  touch: 2500,      // 만진 때의 앞뒤 2.5초는 버린다
  rough: 2.3,       // 평소의 2.3배로 4초 넘게 떨리면 거친 길이다
  roughFor: 4000,
  moved: 3,         // 앞뒤 5초 동안 3m를 못 갔으면 서 있던 것이다
  blur: 30          // 위치 오차가 30m보다 크면 지도에 남기지 않는다
};

function Sense(hear = {}) {
  let t0 = null, last = 0, slow = null, fast = null, level = 1, shake = 1, open = null, hot = null, handled = -1e9, usual = [], tick = 0, base = .25;
  const hits = [], rough = [], touched = [], fixes = [];

  /* 흔들림: 세 방향의 가속도(중력 포함). 휴대폰을 어느 쪽으로 달아도 되게 중력 방향을 찾아 위아래 흔들림만 본다 */
  function push(t, x, y, z) {
    if (![x, y, z].every(Number.isFinite)) return null;
    if (t0 === null) { t0 = last = t; slow = [x, y, z]; fast = [x, y, z] }
    const dt = Math.min(200, Math.max(1, t - last)); last = t;
    const mix = (v, tau) => { const k = 1 - Math.exp(-dt / tau);[x, y, z].forEach((q, i) => v[i] += (q - v[i]) * k) };
    mix(slow, 2500); mix(fast, 350);
    const g = Math.hypot(...slow) || 1, f = Math.hypot(...fast) || 1;
    const lean = Math.acos(Math.min(1, Math.max(-1, slow.reduce((s, v, i) => s + v * fast[i], 0) / g / f))) * 180 / Math.PI;
    if (lean > RULE.tilt) { if (t - handled > 1000) touched.push([t, t]); touched[touched.length - 1][1] = t; handled = t }
    const v = (x * slow[0] + y * slow[1] + z * slow[2]) / g - g, a = Math.abs(v);
    const near = (now, to, tau) => now + (to - now) * (1 - Math.exp(-dt / tau));
    shake = near(shake, a * a, 1200);
    level = near(level, Math.min(a * a, level * 9 + .05), 5000);          // 덜컹 한 번에 평소 값이 올라가지 않게 막는다
    if (t - tick > 1000) { tick = t; usual.push(Math.sqrt(shake)); if (usual.length > 240) usual.shift(); base = Math.max(.25, [...usual].sort((p, q) => p - q)[Math.floor(usual.length * .3)]) }
    if (t - t0 < RULE.settle) return v;
    const now = Math.sqrt(shake);
    if (now > base * RULE.rough && now > .8) { if (!hot) hot = { a: t, b: t, n: 0 }; hot.b = t }
    else if (hot && t - hot.b > 1500) { if (hot.b - hot.a >= RULE.roughFor) { rough.push(hot); hear.rough && hear.rough(hot) } hot = null }
    if (a > Math.max(RULE.least, RULE.times * Math.sqrt(level))) { if (!open) open = { t, p: a, at: t }; else { open.at = t; if (a > open.p) open.p = a } }
    else if (open && (t - open.at > RULE.wheels || t - open.t > 2500)) close();
    return v;
  }
  function close() {
    const h = { t: open.t, p: open.p }; open = null;
    if (h.t - handled < RULE.touch) return;
    hits.push(h); hear.hit && hear.hit(h);
  }

  /* 위치. 오차가 크거나 혼자 튄 점은 쓰지 않는다 */
  function fix(t, la, lo, acc) {
    if (!(acc <= RULE.blur)) return false;
    const p = { t, la, lo, acc }, q = fixes[fixes.length - 1];
    if (q && t <= q.t) return false;
    if (q && away(p, q) > Math.max(acc, 8) + (t - q.t) / 1000 * 4) { if (!fix.odd || t - fix.odd > 12000) { fix.odd = fix.odd || t; return false } }
    fix.odd = 0; fixes.push(p); return true;
  }
  /* 그때의 자리: 앞뒤 위치 사이를 시간으로 나눈다. 위치가 8초 넘게 끊긴 사이면 모른다고 한다 */
  function where(t) {
    const j = fixes.findIndex(p => p.t >= t), b = fixes[j], a = fixes[j < 0 ? fixes.length - 1 : j - 1];
    if (!a || !b) { const p = a || b; return p && Math.abs(p.t - t) < 3000 ? { ...p } : null }
    if (b.t - a.t > 8000) return null;
    const k = (t - a.t) / (b.t - a.t || 1);
    return { la: a.la + (b.la - a.la) * k, lo: a.lo + (b.lo - a.lo) * k, acc: Math.max(a.acc, b.acc) };
  }
  const span = (a, b) => { let m = 0; const P = [where(a), ...fixes.filter(p => p.t > a && p.t < b), where(b)].filter(Boolean); for (let i = 1; i < P.length; i++)m += away(P[i - 1], P[i]); return m };
  function moving(t) { const P = fixes.filter(p => Math.abs(p.t - t) <= 5500); return P.length > 1 && away(P[0], P[P.length - 1]) >= RULE.moved }

  /* 마칠 때: 만진 때, 서 있던 때, 위치를 모르는 때를 빼고 자리로 바꾼다. 12m 안의 같은 자리는 하나로 묶는다 */
  function end(t = last) {
    if (open) close();
    if (hot && hot.b - hot.a >= RULE.roughFor) rough.push(hot); hot = null;
    const touch = q => touched.some(([a, b]) => q > a - RULE.touch && q < b + RULE.touch), R = [], S = []; let lost = 0;
    for (const r of rough) {
      const a = where(r.a), b = where(r.b), m = span(r.a, r.b);
      if (a && b && m >= 6 && !touch(r.a)) R.push({ a, b, ta: r.a, tb: r.b, m });
    }
    for (const h of hits) {
      if (touch(h.t) || t - h.t < 1500 || !moving(h.t) && where(h.t)) continue;
      const w = where(h.t); if (!w) { lost++; continue }
      if (R.some(r => h.t >= r.ta - 500 && h.t <= r.tb + 500)) continue;     // 거친 길 안의 덜컹은 길 하나로 본다
      const s = S.find(s => away(s, w) < Math.max(4, Math.min(8, w.acc)));
      if (s) { if (h.p > s.p) s.p = h.p; s.n++ } else S.push({ la: w.la, lo: w.lo, acc: Math.round(w.acc), p: h.p, t: h.t, n: 1 });
    }
    return { spots: S, rough: R, path: fixes, lost, meters: fixes.length > 1 ? span(fixes[0].t, fixes[fixes.length - 1].t) : 0 };
  }
  return { push, fix, end, where, moving, get level() { return Math.sqrt(level) }, get hits() { return hits.length }, get fixes() { return fixes } };
}

/* 다시 지날 때: 저장한 자리에 가까워지면 한 번 알린다. 멀어지는 중이면 말하지 않는다 */
function Ahead(spots) {
  const S = spots.map(s => ({ s, far: null, told: 0 }));
  return function (p, now) {
    let o = null;
    for (const q of S) {
      const d = away(p, q.s);
      if (d > 45) { q.far = null; if (d > 80) q.told = 0; continue }
      if (q.far === null || d > q.far) q.far = d;
      if (!q.told && d <= 25 && q.far - d >= 4 && (!o || d < o.d)) o = { d, q };
    }
    if (!o) return null;
    o.q.told = now; return { d: o.d, spot: o.q.s };
  };
}

/* 링크: 자리만 담는다. 걸은 길과 시각은 담지 않는다. # 뒤라서 서버로 가지 않는다 */
const pack = L => btoa(JSON.stringify(L.slice(0, 40).map(s => [+s.la.toFixed(5), +s.lo.toFixed(5), KINDS.indexOf(s.k), Math.floor(s.day / 864e5)]))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const KINDS = ['', '턱', '돌길', '틈'];
function unpack(t) {
  try {
    const L = JSON.parse(atob(t.replace(/-/g, '+').replace(/_/g, '/')));
    return Array.isArray(L) ? L.slice(0, 40).filter(a => Array.isArray(a) && Math.abs(a[0]) <= 90 && Math.abs(a[1]) <= 180 && [a[0], a[1], a[3]].every(Number.isFinite)).map(a => ({ la: a[0], lo: a[1], k: KINDS[a[2]] || '', day: a[3] * 864e5, from: 1 })) : [];
  } catch (e) { return [] }
}
if (typeof module === 'object') module.exports = { Sense, Ahead, away, pack, unpack, RULE }; else window.덜컹 = { Sense, Ahead, away, pack, unpack, RULE };
})();
