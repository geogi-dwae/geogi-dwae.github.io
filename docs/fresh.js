/* GenRank 자료가 새것인지 화면에서 알린다. 첫 화면, 장소, 지역, 질문 쪽이 모두 이 파일을 쓴다.
   화면을 열 때는 API를 부르지 않고 미리 받아 둔 자료를 쓰므로, 자료가 낡았는지 여기서 날짜로 확인한다.
   새 자료를 받다가 실패한 것은 genrank_api.py가 적어 두고, 만들기.py가 같은 자리에 그 까닭을 넣는다. */
(() => {
  const DAY = 24 * 60 * 60 * 1000;
  const LATE = 8;   // 측정은 7일마다 나온다. 하루 여유를 둔다

  // 1. 새 자료를 8일 넘게 못 받았으면 알린다
  for (const box of document.querySelectorAll('.old[data-week]')) {
    const week = box.dataset.week;                              // 예: 2026-12-20
    const age = (Date.now() - new Date(week + 'T00:00:00+09:00')) / DAY;
    if (!box.hidden || age < LATE) continue;                    // 이미 실패를 알리고 있거나, 아직 새 자료다
    const [, month, day] = week.split('-').map(Number);
    box.textContent = `새 추천 자료를 아직 받지 못했습니다. ${month}월 ${day}일 자료를 보여 드립니다.`;
    box.hidden = false;
  }

  // 2. 지난번에 온 뒤로 추천이 바뀌었으면 첫 화면에서 알린다. 이 기기에만 적어 둔다
  const link = document.querySelector('#newlink');
  if (!link) return;
  try {
    const now = link.dataset.week, last = localStorage.getItem('g-week');
    const before = new Date(new Date(now) - 7 * DAY).toISOString().slice(0, 10);
    // 바로 앞 측정까지 본 사람에게만 쓴다. 더 오래 쉬었으면 그사이 나온 곳이 이 수에 들어 있지 않다
    if (last === before) sessionStorage.setItem('g-back', now);
    if (sessionStorage.getItem('g-back') === now) link.textContent = '지난번 오신 뒤 ' + link.textContent;
    localStorage.setItem('g-week', now);
  } catch (e) { /* 저장을 막아 둔 브라우저에서는 처음 온 것처럼 보여 준다 */ }
})();

/* 지역, 질문 쪽: 유모차와 휠체어 가운데 고른 쪽만 보여 준다. 처음에는 다른 화면처럼 유모차로 둔다 */
(() => {
  const list = document.querySelector('.list [data-u]'), top = document.querySelector('.top');
  if (!list || !top) return;
  const box = document.createElement('div'), store = (k, v) => { try { return v ? localStorage.setItem(k, v) : localStorage.getItem(k) } catch (e) { return null } };
  box.className = 'who'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', '누구와 가나요');
  const pick = who => { document.body.dataset.only = who; for (const b of box.children) b.setAttribute('aria-pressed', b.dataset.w === who) };
  for (const [w, t] of [['s', '유모차'], ['w', '휠체어']]) {
    const b = document.createElement('button'); b.type = 'button'; b.dataset.w = w; b.textContent = t; b.setAttribute('aria-pressed', 'false');
    b.onclick = () => { store('g-who', w); pick(w) }; box.append(b);
  }
  top.append(box); pick(store('g-who') === 'w' ? 'w' : 's');
})();
