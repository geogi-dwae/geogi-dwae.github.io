"""인터넷 없이 열기: 앱 정보(manifest.webmanifest)와 sw.js를 docs/에 만든다. 만들기.py가 맨 마지막에 부른다."""
import hashlib, json, shutil
from pathlib import Path

H = Path(__file__).resolve().parent
# 처음 온 날 미리 받아 두는 것. 장소와 지도는 열어 본 것만 받는다
CORE = ['./', 'common.css', 'style.css', 'app.js', 'fresh.js', 'keep.js', 'places.js', 'scene.js', 'map.js', 'three.min.js',
        'p500.woff', 'p800.woff', 'manifest.webmanifest', 'icon/192.png',
        'ai/', 'walk/', 'walk/walk.css', 'walk/list.js', 'walk/logic.js', 'walk/walk.js', 'walk/nav3d.js', 'walk/flat.js', 'walk/map.js',
        'bump/', 'bump/bump.css', 'bump/bump.js', 'bump/sense.js']


def write(S):
    icons = [dict(src=f'icon/{n}.png', sizes=f'{n}x{n}', type='image/png', purpose=p) for n, p in ((192, 'any'), (512, 'any'), (512, 'maskable'))]
    icons[2]['src'] = 'icon/512m.png'
    short = lambda n, u: dict(name=n, url=u, icons=[dict(src='icon/192.png', sizes='192x192', type='image/png')])
    (S / 'manifest.webmanifest').write_text(json.dumps(dict(
        id='./', name='나들이 길동무', short_name='길동무', description='유모차와 휠체어로 가는 나들이 길을 미리 알려 드립니다.', lang='ko',
        start_url='./', scope='./', display='standalone', background_color='#ffffff', theme_color='#0a5c42', icons=icons,
        shortcuts=[short('길 안내', 'walk/'), short('덜컹한 자리', 'bump/'), short('내 장소', './?mine')]), ensure_ascii=False, indent=1), encoding='utf8')
    files = [S / (u.removeprefix('./') + 'index.html' if u.endswith('/') else u) for u in CORE]
    ver = hashlib.sha256(b''.join(f.read_bytes() for f in files)).hexdigest()[:10]  # 내용이 바뀌면 새로 받게 한다
    s = (H / 'sw.js').read_text(encoding='utf8').replace('__VER__', ver).replace('__CORE__', json.dumps(CORE))
    (S / 'sw.js').write_text(s, encoding='utf8')
