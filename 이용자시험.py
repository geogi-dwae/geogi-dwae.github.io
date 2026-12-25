"""이용자 역할 질문지(12/24)에서 나온 것을 지키는 시험. 실행: python 이용자시험.py 0/6
모든 곳에서 조심할 말을 하나씩 누르면 초록과 길찾기가 사라지고, 결론과 보낸 주소에 그 말이 남아야 한다"""
import json,os,sys,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
import 시험준비
i,n=map(int,(sys.argv[1] if len(sys.argv)>1 else '0/1').split('/'));U=os.environ.get('TEST_URL',"http://localhost:8852/")
P=json.load(open(Path(__file__).parent/'자료/places.json',encoding='utf8'))[i::n];ok=0;bad=[]
WORD=dict(bump='입구에 턱',st='계단',steep='가파른 곳',stone='돌길',mud='질척한 곳',narrow='좁은 곳',lift='엘리베이터는 못')
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce',permissions=['clipboard-read','clipboard-write']);g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)))
    badge=lambda y:y.locator('.badge:visible').get_attribute('data-k');h=lambda y:y.locator('.verdict h2').inner_text().replace('\n',' ')
    opened=lambda y:y.evaluate("document.querySelectorAll('.prep details').forEach(e=>e.open=true)")
    for q in P:
        u=U+'p/'+urllib.parse.quote(q['n'].replace(' ','-'))+'/'
        for w in 'sw':
            g.goto('about:blank');g.goto(u+'#'+w);g.evaluate('localStorage.clear()');g.reload();opened(g);N=q['n']+w;h0=h(g)
            good=[x.get_attribute('data-i') for x in g.locator('.heard [data-i]:visible').all()][0]
            for first in(None,good):
                if first:g.locator(f'.heard [data-i="{first}"]:visible').first.click()
                for k in[x.get_attribute('data-c') for x in g.locator('.heard [data-c]:visible').all()]:
                    B=g.locator(f'.heard [data-c="{k}"]:visible');B.scroll_into_view_if_needed();y0=B.bounding_box()['y'];B.click();s=h(g)
                    if k=='st' and g.locator('.heard [data-c=way]:visible').count():
                        W0=g.locator('.heard [data-c=way]:visible');W0.click();t('피해 가는 길이 있대요' in h(g) and '계단이 있고' in h(g) and badge(g)!='a',f'{N} 피해 가는 길 {h(g)}');W0.click();s=h(g)
                    if k=='help':t('도와준대요' in s,f'{N} {first} 도움 {s}')
                    else:
                        t(WORD[k] in s,f'{N} {first} {k} 결론 {s}');t(badge(g)!='a' and g.locator('#go').text_content()!='길찾기',f'{N} {first} {k} 초록');t(g.locator('.steps button[data-k=warn]').count()>0,f'{N} {k} 단계 칸')
                        t(not(k=='lift' and '엘리베이터 있음' in g.locator('.stage .chips').inner_text()),N+' 멈춘 엘리베이터를 있다고 함')
                    t(g.locator('#now:visible').count()==1,f'{N} {k} 바뀐 결론 띠');y1=B.bounding_box()['y'];t(abs(y1-y0)<60,f'{N} {first} {k} 누른 단추가 밀림 {y1-y0:.0f}');B.click()
                if first:g.locator(f'.heard [data-i="{first}"]:visible').first.click()
            t(h(g)==h0,N+' 지우면 처음으로')
            for k,word in(('na','받지 않'),('dk','직원도 모')):
                g.locator(f'.heard [data-t={k}]').click();t(h(g)==h0 and g.locator('#miss:visible').count()==1,f'{N} {k} 다음 할 일');t(g.locator('#next').is_hidden() or word in g.locator('#next .src').inner_text(),f'{N} {k} 위에도 알림')
            o=g.evaluate("[...document.querySelectorAll('.heard button')].filter(e=>e.offsetParent&&(e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().height<43.5)).map(e=>e.textContent)");t(not o,f'{N} 단추 {o}')
    if i==0:
        q='서울식물원';u=U+'p/'+urllib.parse.quote(q)+'/';g.goto('about:blank');g.goto(u+'#s');g.evaluate('localStorage.clear()');g.reload();opened(g)
        g.click('.heard [data-c=st]');g.click('.heard [data-c=steep]:visible');g.fill('#memo','옆길은 정문 왼쪽');g.click('#share');g.wait_for_timeout(200);m=g.evaluate('navigator.clipboard.readText()')
        t('계단과 가파른 곳이 있대요' in m and '적어 둔 말: 옆길은 정문 왼쪽' in m,'보낸 글 '+m);g.locator('#withmemo input').uncheck();g.wait_for_timeout(1900);g.click('#share');g.wait_for_timeout(200);t('옆길' not in g.evaluate('navigator.clipboard.readText()'),'메모 빼고 보내기')
        c2=b.new_context(viewport={'width':360,'height':640});y=c2.new_page();y.goto(m.split('\n')[-1]);t('보낸 사람이 들은 답: 계단과 가파른 곳이 있대요' in h(y) and badge(y)=='b','받은 사람 '+h(y));y.goto(u+'#s.fine.20261224.%3Cimg');y.reload();t('img' not in y.locator('body').inner_text(),'이상한 주소')
        g.goto(U);x=g.locator('#mylist').inner_text();t('가파른 곳' in x and '내 메모: 옆길은' in x,'첫 화면에 답과 메모 '+x)
        for w,f,r in(('w','3','경북'),('s','7','제주')):
            g.goto('about:blank');g.goto(U+'#'+w);g.select_option('#reg',r);g.locator(f'.need [data-f="{f}"]:visible').click();a=g.locator('#cnt').inner_text();g.locator('#list li:visible a').first.click();g.wait_for_selector('#keep');g.go_back();g.wait_for_selector('#cnt');g.wait_for_timeout(300);t(a==g.locator('#cnt').inner_text(),f'뒤로 와도 거르기 그대로 {a} {g.locator("#cnt").inner_text()}');g.click('.logo');g.wait_for_load_state('load');g.wait_for_timeout(400)
        g.goto(u+'?a#s');t(g.evaluate("getComputedStyle(document.querySelector('#keep')).color")!=g.evaluate("getComputedStyle(document.querySelector('#keep')).backgroundColor"),'저장 단추 글자');g.click('#keep');t(g.evaluate("getComputedStyle(document.querySelector('#keep')).color")!=g.evaluate("getComputedStyle(document.querySelector('#keep')).backgroundColor"),'저장됨 글자')
        y=b.new_context(viewport={'width':390,'height':664}).new_page();y.add_init_script('window.TAPGAP=2500');y.goto(u+'#w');opened(y);B=y.locator('.heard [data-c=lift]:visible');B.click();B.click();t('엘리베이터는 못' in h(y),'두 번 눌려도 답이 남음');y.wait_for_timeout(2600);B=y.locator('#keep');B.click();B.click();t(B.inner_text()=='저장됨','두 번 눌려도 저장됨');t('못 쓴대요' in y.locator('.pack [data-lift]:visible').first.inner_text(),'시설 줄도 바뀜');t(y.locator('li[data-lift]:visible').count()==0,'들은 것을 또 묻지 않음')
        for q3,w,k in(('비자림','s','entry'),('국립경주박물관','w','bump'),('국립과천과학관','s','stairs')):
            y=b.new_context(viewport={'width':390,'height':664}).new_page();y.goto(U+'p/'+urllib.parse.quote(q3)+'/#'+w);opened(y);B=y.locator(f'.heard [data-i="{k}"]:visible,.heard [data-c="{k}"]:visible').first;B.scroll_into_view_if_needed();y0=B.bounding_box()['y'];B.click();y.wait_for_timeout(300);y1=B.bounding_box()['y'];t(abs(y0-y1)<90 and 0<y1<664-48,f'{q3} 누른 단추가 제자리 {y0} {y1}')
            y.goto(U);y.wait_for_timeout(200);t(y.locator('#mylist li').first.get_attribute('data-b')!='a',q3+' 첫 화면 카드 색')
        for W in(195,240,320):
            y=b.new_context(viewport={'width':W,'height':844},reduced_motion='reduce').new_page()
            for a in('',"p/"+urllib.parse.quote('서울식물원')+'/',"p/"+urllib.parse.quote('전주한옥마을')+'/'):
                y.goto(U+a);o=y.evaluate("[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('h1,h2,.badge,.steps button,.acts *,.seek input')].filter(e=>e.offsetParent&&!e.closest('.tabs+.sign')&&e.getBoundingClientRect().width>2&&e.getBoundingClientRect().width<44&&e.getBoundingClientRect().height>60).length]");t(o[0]<=0 and not o[1],f'너비 {W} {a[:12]} {o}')
    b.close()
print(sys.argv[1:],'통과',ok,'실패',len(bad));print('\n'.join(bad[:15]))
