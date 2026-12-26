"""길 한 줄 그림: 주차장이나 정류장에서 입구를 지나 안쪽까지를 띠 하나로 그린다. 목록, 장소 쪽, 공유 그림, 길 안내 목록이 함께 쓴다.
입구까지는 지도에서 잰 구간(걷기만들기.py), 안쪽은 공식 안내에서 온다. 모르는 곳은 칠하지 않고 점선으로 비워 둔다. 전화로 들은 답은 넣지 않는다."""
import re

NAMES = {'t': '계단', 'kb': '턱', 'up': '가파름', 'car': '찻길', 'u': '흙길', 'st': '길 옆 계단'}


def kind(k):
    """지도의 바닥 글자를 띠의 색으로. 대문자는 찻길이다."""
    return 't' if k == 't' else 'car' if k in 'PUQ' else 'u' if k == 'u' else 'q' if k == 'q' else 'p'


def runs(w):
    """이웃한 같은 바닥을 하나로 잇고, 너무 짧아 실금처럼 보일 토막은 앞뒤에 붙인다. 계단은 짧아도 남긴다."""
    small = max(3, w['l'] * .02)
    def join(parts, short):
        out = []
        for k, a, b in parts:
            if out and (out[-1][0] == k or (short and b - a < small and k != 't' and out[-1][0] != 't')):
                out[-1][2] = b
            else:
                out.append([k, a, b])
        return out
    out = join(join([(kind(k), a, b) for k, a, b in w['seg']], False), True)
    if len(out) > 1 and out[0][0] != 't' and out[1][0] != 't' and out[0][2] - out[0][1] < small:
        first = out.pop(0)
        out[0][1] = first[1]
    return out


def signs(w):
    """길 위의 표지: 계단, 턱, 가파른 곳, 길 옆 계단. (종류, 몇 m)"""
    out = [(e['k'], (e['a'] + e['b']) / 2) for e in w['ev'] if e['k'] in ('t', 'kb', 'up', 'st')]
    stairs = [s for k, s in out if k == 't']
    out = [(k, s) for k, s in out if k != 'st' or all(abs(s - t) > 20 for t in stairs)]
    return sorted(out, key=lambda x: x[1])


def mark(k, at):
    k = {'st': 'sd'}.get(k, k)  # st는 목록의 상태 글이 쓰는 이름이다
    return f'<s class="{k}" style="left:{at:.1f}%"></s>'


def band(w):
    """입구까지의 띠. 바닥을 칠하고, 가파른 구간을 길이만큼 덧칠하고, 표지를 세운다."""
    n = w['l']
    bar = lambda k, a, b: f'<i class="{k}" style="left:{a / n * 100:.1f}%;width:{(b - a) / n * 100:.1f}%"></i>'
    o = ''.join(bar(k, a, b) for k, a, b in runs(w))
    o += ''.join(bar('h' if degree(e) < 8 else 'h hh', e['a'], e['b']) for e in w['ev'] if e['k'] == 'up')
    last = -99
    for k, s in signs(w):  # 가까운 표지는 겹치지 않게 나란히 세운다
        at = max(min(96, max(4, s / n * 100)), last + 11)
        if at <= 97:
            o += mark(k, at)
            last = at
    return o


def degree(e):
    """가파른 구간의 기울기(도). 자료에는 ‘5°’나 ‘9%’로 적혀 있다."""
    v = str(e.get('v') or '0')
    x = float(re.match(r'[\d.]+', v)[0]) if re.match(r'[\d.]+', v) else 0
    return x if v.endswith('°') else x * .57


def outer(w):
    """길 안내 목록에서 쓰는 짧은 띠: 입구까지만."""
    return f'<span class="ln">{start(w["k"])}<span class="o{" gap" if w["o"] else ""}">{band(w)}</span><i class="ed gate"></i></span>'


def start(k):
    return f'<i class="ed {"park" if "주차" in k else "bus" if "정류장" in k else "rail" if "지하철" in k else "from"}"></i>'


def hill(w):
    """위성 높이로만 아는 오르막은 어디인지 모르므로, 띠에 표시하지 않고 말로만 적는다."""
    return ', 오르막일 수 있음' if w['hill'] > 0 else ', 내리막일 수 있음' if w['hill'] < 0 else ''


def begins(a):
    return '출발부터' if a < 8 else f'{round(a / 10) * 10}m부터'


def name(e):
    return '많이 가파름' if e['k'] == 'up' and degree(e) >= 8 else NAMES[e['k']]


def things(w):
    """말로 알릴 것: 계단, 턱, 가파른 곳, 길 옆 계단. 계단 바로 곁의 길 옆 계단은 뺀다."""
    stairs = [(e['a'] + e['b']) / 2 for e in w['ev'] if e['k'] == 't']
    return sorted([e for e in w['ev'] if e['k'] in ('t', 'kb', 'up') or (e['k'] == 'st' and all(abs((e['a'] + e['b']) / 2 - t) > 20 for t in stairs))], key=lambda e: e['a'])


def say(w):
    """띠를 볼 수 없는 분에게 읽어 주는 말."""
    out = [f'{begins(e["a"])} {name(e)}' + (f' {max(5, round((e["b"] - e["a"]) / 5) * 5)}m' if e['k'] in ('t', 'up') else '') for e in things(w)]
    car = sum(b - a for k, a, b in runs(w) if k == 'car')
    return '. '.join(out + ([f'찻길을 {round(car / 10) * 10}m쯤 지남'] if car >= 10 else []))


def labels(w):
    """큰 띠 아래의 말. 길 안내와 같이 시작하는 자리로 말한다. 가까운 것끼리 묶어 겹치지 않게 한다."""
    n, L = w['l'], []
    for e in things(w):
        at = min(96, max(4, (e['a'] + e['b']) / 2 / n * 100))
        if L and at - L[-1][0] < 34:
            L[-1][1].setdefault(name(e), []).append(e)
        else:
            L.append([at, {name(e): [e]}])
    for k, a, b in runs(w):
        if k in ('car', 'u') and b - a >= 10:
            at = (a + b) / 2 / n * 100
            if all(abs(at - x[0]) >= 34 for x in L):
                L.append([at, {NAMES[k]: []}])
    o = ''
    for at, d in sorted(L, key=lambda x: x[0]):
        m = [e for v in d.values() for e in v]
        at = sum(min(96, max(4, (e['a'] + e['b']) / 2 / n * 100)) for e in m) / len(m) if m else at
        t = ', '.join(k + (f' {len(v)}곳' if len(v) > 1 else '') for k, v in d.items())
        long = f'<em> {max(5, round((m[0]["b"] - m[0]["a"]) / 5) * 5)}m</em>' if len(m) == 1 and m[0]['k'] in ('t', 'up') else ''
        o += f'<span{" class=l" if at < 14 else ""} style="left:{0 if at < 14 else at:.1f}%">{t}' + (f'<small>{begins(m[0]["a"])}{long}</small>' if m else '') + '</span>'
    return o
