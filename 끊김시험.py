"""인터넷이 끊겼을 때 시험. 휴대폰 크기 화면으로 한 번 열어 본 뒤 인터넷을 끊고 다시 연다.
   쓰는 법: python 끊김시험.py   (이 PC의 8852 서버가 켜져 있어야 한다)"""
import os, sys, urllib.parse
from playwright.sync_api import sync_playwright

U = os.environ.get('TEST_URL', 'http://localhost:8852/')
q = urllib.parse.quote
bad = []


def ok(name, good, more=''):
    print('통과' if good else '실패', name, more)
    if not good:
        bad.append(name)


with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    c = b.new_context(viewport=dict(width=390, height=844), locale='ko-KR', geolocation=dict(latitude=37.2894, longitude=127.0138), permissions=['geolocation'])
    g = c.new_page()
    err = []
    g.on('pageerror', lambda e: err.append(str(e)[:120]))
    place = U + 'p/' + q('수원-화성') + '/'
    # 첫 방문이 장소 쪽인 사람: 화면이 먼저 열리고 나중에 준비된다
    g.goto(place)
    g.evaluate('navigator.serviceWorker.ready.then(()=>1)')
    # 무엇이 받아졌는지 실제 저장소에서 센다
    have = '''async()=>{const o=[];for(const k of await caches.keys())for(const r of await (await caches.open(k)).keys())o.push(decodeURIComponent(r.url));return o}'''
    for _ in range(40):
        H = g.evaluate(have)
        if any(u.endswith('/m/수원-화성.json') and '/walk/' not in u for u in H) and any(u.endswith('walk/m/수원-화성.json') for u in H) and any(u.endswith('/p/수원-화성/') for u in H):
            break
        g.wait_for_timeout(250)
    ok('장소와 길 안내 지도를 받아 둠', any(u.endswith('/m/수원-화성.json') and '/walk/' not in u for u in H) and any(u.endswith('walk/m/수원-화성.json') for u in H), f'{len(H)}개')
    ok('영상은 받아 두지 않음', not any(u.endswith(('.webm', '.mp4')) for u in H))
    ok('다른 주소는 받아 두지 않음', all(u.startswith(urllib.parse.unquote(U)) for u in H))

    c.set_offline(True)
    g.goto(place)
    g.wait_for_timeout(2500)
    ok('끊긴 뒤 열어 본 장소', '수원 화성' in g.inner_text('main') and g.locator('.way .ln').first.is_visible())
    ok('끊긴 것을 알림', g.locator('.offl').is_visible(), g.locator('.offl').inner_text())
    ok('장소의 입체 그림', g.evaluate('!!document.querySelector("main canvas")'))

    g.reload()
    g.wait_for_timeout(1500)
    ok('끊긴 채 새로 고쳐도 알림', g.locator('.offl').is_visible(), g.locator('.offl').inner_text() if g.locator('.offl').is_visible() else '')

    for name, u, see in (('첫 화면', '', '#list li'), ('첫 화면(주소에 말이 붙음)', '?list', '#list li'), ('내 장소', '?mine', '#mybox'), ('길 안내', 'walk/', '#list a'), ('덜컹한 자리', 'bump/', 'main, body')):
        g.goto(U + u)
        g.wait_for_timeout(900)
        ok('끊긴 뒤 ' + name, g.locator(see).first.is_visible())

    g.goto(U + 'walk/?p=' + q('수원-화성'))
    g.wait_for_timeout(2500)
    t = g.inner_text('body')
    ok('끊긴 뒤 길 안내에서 그 장소', '수원 화성' in t and '90m' in t)

    # 그림: 열어 본 장소의 작은 그림은 나오고, 못 받은 그림도 깨진 표시로 남지 않는다
    broken = '()=>[...document.images].filter(e=>e.offsetParent&&e.complete&&!e.naturalWidth).length'
    for name, u in (('첫 화면', '?list'), ('내 장소', '?mine'), ('길 안내', 'walk/')):
        g.goto(U + u)
        g.wait_for_timeout(700)
        ok('끊긴 뒤 깨진 그림 없음 ' + name, g.evaluate(broken) == 0, str(g.evaluate(broken)))
    ok('열어 본 장소의 작은 그림을 받아 둠', any('/t/수원-화성.jpg' in u for u in H))
    g.goto(U + 'ai/')
    ok('끊긴 뒤 AI 이야기', 'AI가 추천한 곳' in g.inner_text('main'))

    # 열어 본 적 없는 곳: 거짓으로 열지 않고 사실대로 말한다
    g.goto(U + 'p/' + q('비자림') + '/')
    ok('열어 본 적 없는 곳', '인터넷이 끊겨' in g.inner_text('body') and g.locator('a').first.is_visible())

    c.set_offline(False)
    g.goto(place)
    g.wait_for_timeout(500)
    ok('다시 이어지면 알림이 사라짐', not g.locator('.offl').is_visible())
    ok('오류 없음', not err, str(err))

    m = g.evaluate('fetch(document.querySelector("link[rel=manifest]").href).then(r=>r.json())')
    base = U
    size = [g.evaluate('u=>new Promise(r=>{const i=new Image();i.onload=()=>r(i.width);i.onerror=()=>r(0);i.src=u})', base + i['src']) for i in m['icons']]
    ok('앱 정보와 아이콘', m['name'] == '나들이 길동무' and size == [192, 512, 512], str(size))
    cdp = c.new_cdp_session(g)
    ok('브라우저가 앱으로 설치할 수 있다고 봄', not cdp.send('Page.getInstallabilityErrors')['installabilityErrors'], str(cdp.send('Page.getInstallabilityErrors')['installabilityErrors']))
    b.close()

print('모두 통과' if not bad else f'실패 {len(bad)}: {bad}')
sys.exit(bool(bad))
