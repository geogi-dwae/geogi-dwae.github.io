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
            g=b.new_page(viewport={'width':320,'height':568});g.clock.set_fixed_time(datetime.datetime.combine(W+datetime.timedelta(n),datetime.time(12),datetime.timezone(datetime.timedelta(hours=9))));g.goto(U+'ai/',wait_until='domcontentloaded');g.wait_for_timeout(600);x=g.inner_text('#week');v=g.locator('#week .old').is_visible()
            for c,m in((v==old,'안내'),(not old or f'{D} 자료를 보여 드립니다' in x,'날짜'),(f'{D}에 새로 나온' in x,'제목'),('이번 주' not in g.inner_text('body'),'이번 주라는 말'),(g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,'넘침')):
                if c:ok+=1
                else:bad.append(f'{eng} {n}일 뒤 {m}')
            if eng=='chromium' and n==30 and os.environ.get('SHOT'):g.locator('#week').scroll_into_view_if_needed();g.evaluate("document.querySelector('#week').scrollIntoView()");g.screenshot(path=os.environ['SHOT'])
            for at in('','p/비자림/','r/제주/','q/가족이-가기-좋은-명소/'):  # 첫 화면, 장소, 지역, 질문 쪽에서도 같은 때에 알린다
                g.goto(U+urllib.parse.quote(at),wait_until='domcontentloaded');g.wait_for_timeout(300);v=g.locator('.old').first.is_visible()
                if v==old and(not old or f'{D} 자료를 보여 드립니다' in g.locator('.old').first.inner_text()) and g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0:ok+=1
                else:bad.append(f'{eng} {n}일 뒤 {at}')
            g.close()
        # 지난번보다 새 측정이면 첫 화면이 알려 주고, 같은 측정이면 그대로 둔다
        g=b.new_page(viewport={'width':320,'height':568});g.goto(U,wait_until='domcontentloaded');g.wait_for_timeout(500)
        for last,want in((None,False),(str(W),False),(str(W-datetime.timedelta(7)),True)):
            g.evaluate("k=>k?localStorage.setItem('g-week',k):localStorage.removeItem('g-week')",last);g.reload(wait_until='domcontentloaded');g.wait_for_timeout(500);x=g.inner_text('#newlink')
            if x.startswith('지난번 오신 뒤')==want and '새로 나온' in x and g.evaluate("localStorage.getItem('g-week')")==str(W) and g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0:ok+=1
            else:bad.append(f'{eng} 지난번 {last} {x}')
        g.close()
        b.close()
print('날짜 통과',ok,'실패',len(bad));print('\n'.join(bad))
