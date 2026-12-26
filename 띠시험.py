"""길 한 줄 그림 시험. 띠에 칠한 비율과 표지를 지도 자료(docs/walk/m)에서 따로 다시 재서 맞춰 보고, 글이 잘리거나 겹치는지 본다.
   쓰는 법: python 띠시험.py"""
import json, math, os, re, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import 시험준비
from playwright.sync_api import sync_playwright

H = Path(__file__).resolve().parent
U = os.environ.get('TEST_URL', 'http://localhost:8852/')
P = json.load(open(H / '자료/places.json', encoding='utf8'))
READ = '''()=>{const w=document.querySelector('.way:not([hidden])');if(!w)return null;const o=w.querySelector('.o'),n=w.querySelector('.n'),W=o.getBoundingClientRect().width,
 pc=c=>[...o.querySelectorAll('i.'+c)].reduce((a,e)=>a+parseFloat(e.style.width),0),box=[...w.querySelectorAll('.wl span')].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.right,e.textContent]});
 return {start:w.querySelector('.ed').className,cap:w.querySelector('figcaption').innerText,car:pc('car'),t:pc('t'),u:pc('u'),q:pc('q'),p:pc('p'),paint:o.querySelectorAll('i').length,hill:pc('h'),marks:[...o.querySelectorAll('s')].map(e=>e.className+'@'+parseFloat(e.style.left)),inner:[...n.querySelectorAll('i,s')].map(e=>e.className),gap:o.classList.contains('gap'),box,vw:innerWidth,steps:[...document.querySelectorAll('.steps button')].map(e=>e.innerText.replace(/\\s+/g,' '))}}'''


def measure(f):
    d = json.load(open(f, encoding='utf8'))
    L = {}
    for k, *c in d['m']:
        s = sum(math.dist(c[i:i + 2], c[i + 2:i + 4]) for i in range(0, len(c) - 3, 2))
        L[k] = L.get(k, 0) + s
    n = sum(L.values())
    g = lambda ks: sum(v for k, v in L.items() if k in ks) / n * 100
    return d, g('PUQ'), g('t'), g('u')


def run(a):
    w, i = a
    bad, seen = [], 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page(viewport=dict(width=w, height=800), locale='ko-KR')
        g.route('**/*.{webm,mp4,png,jpg}', lambda r: r.abort())
        for q in P[i::4]:
            s = q['n'].replace(' ', '-')
            for who in 'sw':
                g.goto('about:blank')
                g.goto(U + 'p/' + urllib.parse.quote(s) + '/#' + who, wait_until='domcontentloaded')
                r = g.evaluate(READ)
                seen += 1
                no = lambda t: bad.append(f'{w} {s} {who}: {t}')
                if not r:
                    no('띠 없음')
                    continue
                f = H / 'docs/walk/m' / f'{s}.json'
                if f.exists():
                    d, car, t, u = measure(f)
                    if abs(r['car'] - car) > 4 or abs(r['t'] - t) > 4 or abs(r['u'] - u) > 4:
                        no(f'비율이 다름 찻길 {r["car"]:.0f}/{car:.0f} 계단 {r["t"]:.0f}/{t:.0f} 흙길 {r["u"]:.0f}/{u:.0f}')
                    if (t > 0) != any(m.startswith('t@') for m in r['marks']):
                        no('계단 표지')
                    if (d['i']['kb'] > 0) != any(m.startswith('kb@') for m in r['marks']):
                        no('턱 표지')
                    if f"{d['i']['len']}m" not in r['cap'] or d['k'] not in r['cap']:
                        no('거리 글 ' + r['cap'])
                    if r['gap'] != ('이상' in r['cap']):
                        no('이상 표시')
                else:
                    if r['marks'] and not re.search('경사|오르막|\\d도', r['steps'][0]):
                        no('지도에 없는데 표지가 있음')
                    first = r['steps'][0]
                    if ('정보 없음' in first or '‘없음’' in first) == bool(r['paint']):
                        no('정보 없음과 색이 어긋남 ' + first)
                    if r['p'] or r['q'] or r['u']:
                        no('재지 않은 길을 잰 길처럼 칠함')
                rest = ' '.join(r['steps'][1:])
                if set(r['inner']) & {'p', 'q', 'u', ''}:
                    no('안내에만 나온 안쪽을 잰 길처럼 칠함')
                if bool(re.search('급경사|급한 경사|오르막|\\d도 구간', rest)) and 'up' not in r['inner']:
                    no('안쪽 가파름 표지 ' + rest)
                if ('계단' in rest) != ('t' in r['inner']):
                    no(f'안쪽 계단 {rest} {r["inner"]}')
                if ('일부만 확인' in rest and len(r['steps']) == 2) != (r['inner'] == ['y']):
                    no('일부만 확인된 안쪽 표시')
                if '정보 없음' in rest and len(r['steps']) == 2 and r['inner']:
                    no('안쪽은 모르는데 칠함')
                B = sorted(r['box'])
                for x in B:
                    if x[0] < 0 or x[1] > r['vw']:
                        no('글이 화면 밖 ' + x[2])
                for x, y in zip(B, B[1:]):
                    if x[1] > y[0]:
                        no(f'글이 겹침 {x[2]} / {y[2]}')
        b.close()
    return seen, bad


if __name__ == '__main__':
    with ThreadPoolExecutor(4) as e:
        R = list(e.map(run, [(w, i) for w in (320, 375, 1280) for i in range(4)]))
    bad = [x for _, b in R for x in b]
    print('\n'.join(bad[:60]))
    print(sum(n for n, _ in R), '번 봄, 실패', len(bad))
    sys.exit(bool(bad))
