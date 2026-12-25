"""새 측정 자료를 받지 못한 채 날이 지나면 화면이 알리는지. 실행: python 날짜시험.py"""
import datetime,json,os,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
import 시험준비
U=os.environ.get('TEST_URL',"http://localhost:8852/");W=datetime.date.fromisoformat(json.loads((Path(__file__).parent/'data/genrank.json').read_text(encoding='utf8'))['week_start']);ok=0;bad=[]
D=f'{W.month}월 {W.day}일'
with sync_playwright() as p:
    for eng in('chromium','webkit'):
        b=getattr(p,eng).launch()
        for n,old in((0,False),(5,False),(7,False),(8,True),(30,True)):
            g=b.new_page(viewport={'width':320,'height':568});g.clock.set_fixed_time(datetime.datetime.combine(W+datetime.timedelta(n),datetime.time(12),datetime.timezone(datetime.timedelta(hours=9))));g.goto(U,wait_until='domcontentloaded');g.wait_for_timeout(600);x=g.inner_text('#week');v=g.locator('#old').is_visible()
            for c,m in((v==old,'안내'),(not old or f'아래는 {D} 자료입니다' in x,'날짜'),(f'{D}에 새로 나온' in x,'제목'),('이번 주' not in g.inner_text('body'),'이번 주라는 말'),(g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,'넘침')):
                if c:ok+=1
                else:bad.append(f'{eng} {n}일 뒤 {m}')
            if eng=='chromium' and n==30 and os.environ.get('SHOT'):g.locator('#week').scroll_into_view_if_needed();g.evaluate("document.querySelector('#week').scrollIntoView()");g.screenshot(path=os.environ['SHOT'])
            g.close()
        b.close()
print('날짜 통과',ok,'실패',len(bad));print('\n'.join(bad))
