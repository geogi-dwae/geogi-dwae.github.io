"""새 판을 올렸을 때와 신호가 약할 때의 시험. docs/를 임시 폴더에 복사해 느린 서버로 띄운다. 진짜 docs/는 바꾸지 않는다.
   쓰는 법: python 새판시험.py"""
import http.server, shutil, sys, tempfile, threading, time, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright

H = Path(__file__).resolve().parent
SLOW, FAIL, bad = {}, set(), []


def ok(name, good, more=''):
    print('통과' if good else '실패', name, more)
    if not good:
        bad.append(name)


with tempfile.TemporaryDirectory() as d:
    R = Path(d) / 's'
    shutil.copytree(H / 'docs', R, ignore=shutil.ignore_patterns('og', 'c'))

    class S(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a):
            super().__init__(*a, directory=str(R))

        def log_message(self, *a):
            pass

        def end_headers(self):  # 브라우저가 스스로 기억한 것 말고, 우리가 받아 둔 것만 시험한다
            self.send_header('Cache-Control', 'no-cache')
            super().end_headers()

        def do_GET(self):
            p = urllib.parse.unquote(self.path.split('?')[0])
            for k, s in list(SLOW.items()):
                if k in p:
                    time.sleep(s)
            if any(k in p for k in FAIL):
                return self.send_error(503)
            try:
                super().do_GET()
            except OSError:
                pass

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), S)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    U = f'http://127.0.0.1:{srv.server_port}/'
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_context(viewport=dict(width=390, height=844)).new_page()
        err = []
        g.on('pageerror', lambda e: err.append(str(e)[:120]))
        for n in ('비자림', '고수동굴', '세미원'):
            g.goto(U + 'p/' + urllib.parse.quote(n) + '/')
            g.evaluate('navigator.serviceWorker.ready.then(()=>1)')
            g.wait_for_timeout(1500)
        names = lambda: g.evaluate('caches.keys()')
        first = [k for k in names() if 'frame-' in k]
        ok('첫 판을 받아 둠', len(first) == 1, str(first))

        # 새 판: 동작 파일과 장소 글이 바뀐다. 장소 응답은 아주 느리게
        s = (R / 'sw.js').read_text(encoding='utf8')
        ver = first[0].split('frame-')[1]
        (R / 'sw.js').write_text(s.replace(ver, 'NEWVER'), encoding='utf8')
        f = R / 'p/비자림/index.html'
        f.write_text(f.read_text(encoding='utf8').replace('</footer>', '새판글</footer>'), encoding='utf8')
        SLOW['/p/'] = 6
        t = time.time()
        g.goto(U)
        g.wait_for_function("caches.keys().then(k=>k.some(x=>x.endsWith('NEWVER')))", timeout=20000)
        g.wait_for_timeout(500)
        t = time.time()
        g.goto(U + 'bump/')
        ok('새 판이 켜지는 동안 다른 화면이 멈추지 않음', time.time() - t < 4, f'{time.time() - t:.1f}초')
        SLOW.clear()
        # 새 판이 다 켜진 다음에 여는 첫 화면에서 다시 받기 시작한다
        g.goto(U + 'walk/')
        g.wait_for_function("navigator.serviceWorker.getRegistration().then(r=>r.active&&r.active.state==='activated'&&!r.waiting)", timeout=20000)
        g.goto(U + 'bump/')
        n = 0
        for n in range(60):
            if g.evaluate("(async()=>{for(const k of await caches.keys()){const c=await caches.open(k);for(const q of await c.keys())if(decodeURIComponent(q.url).endsWith('/p/비자림/')&&(await (await c.match(q)).text()).includes('새판글'))return true}return false})()"):
                break
            g.wait_for_timeout(500)
        ok('열어 본 장소도 새 판으로 다시 받음', n < 59, f'{n * .5:.0f}초')
        for _ in range(20):
            if not [k for k in names() if 'frame-' in k and not k.endswith('NEWVER')]:
                break
            g.wait_for_timeout(500)
        ok('옛 틀은 지움', [k for k in names() if 'frame-' in k] and all(k.endswith('NEWVER') for k in names() if 'frame-' in k))

        # 화면은 새로 왔는데 동작 파일만 느리면, 옛 동작을 섞지 않고 기다린다
        g.goto('about:blank')
        (R / 'app.js').write_text((R / 'app.js').read_text(encoding='utf8') + '\nwindow.NEWAPP=1;', encoding='utf8')
        SLOW['app.js'] = 7
        g.goto(U)
        ok('새 화면에 옛 동작이 섞이지 않음', g.evaluate('window.NEWAPP') == 1)
        SLOW.clear()

        # 화면 자체가 느리면 받아 둔 것을 보여 주고 그렇다고 말한다
        g.goto('about:blank')
        SLOW['/p/비자림'] = 12
        t = time.time()
        g.goto(U + 'p/' + urllib.parse.quote('비자림') + '/')
        t = time.time() - t
        g.wait_for_timeout(800)
        ok('신호가 약하면 5초 뒤 받아 둔 화면', 4 < t < 9, f'{t:.1f}초')
        ok('신호가 약하다고 알림', g.locator('.offl').is_visible() and '신호가 약해' in g.locator('.offl').inner_text())
        SLOW.clear()

        FAIL.add('/p/비자림')
        g.goto(U + 'p/' + urllib.parse.quote('비자림') + '/')
        ok('서버가 고장 나도 받아 둔 화면', '비자림' in g.inner_text('main'))
        FAIL.clear()

        # 걷어 내기
        shutil.copy(H / 'sw_끄기.js', R / 'sw.js')
        g.goto(U)
        g.wait_for_timeout(2500)
        g.evaluate("navigator.serviceWorker.getRegistration().then(r=>r&&r.update())")
        g.wait_for_timeout(1500)
        ok('걷어 내면 받아 둔 것이 남지 않음', not [k for k in names() if k.startswith('gil')], str(names()))
        ok('오류 없음', not err, str(err))
        b.close()
    srv.shutdown()
print('모두 통과' if not bad else f'실패 {len(bad)}: {bad}')
sys.exit(bool(bad))
