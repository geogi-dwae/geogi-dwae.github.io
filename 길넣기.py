"""docs/의 각 쪽에 길 그림을 미리 넣는다(자바스크립트가 꺼져 있어도 보이게). 만들기.py 다음에 실행. 필요: playwright"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
S=Path(os.environ.get('OUT') or Path(__file__).resolve().parent/'docs').resolve();n=0
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':375,'height':812},reduced_motion='reduce')
    for f in [S/'index.html',*sorted((S/'p').glob('*/index.html'))]:
        t=f.read_text(encoding='utf8')
        if '<!--길-->' not in t:continue
        g.goto(f.as_uri());g.click('#push');f.write_text(t.replace('<!--길-->',g.inner_html('#road')),encoding='utf8');n+=1
print(n,'쪽')
