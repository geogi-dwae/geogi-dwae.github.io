"""첫 화면: 찾기, 묶음, 대표 세 곳, 손가락 밀기, 들은 답 모으기, 링크. 실행: python 첫화면시험.py 너비 [chromium|webkit]"""
import sys,os,urllib.parse
from playwright.sync_api import sync_playwright
W=int(sys.argv[1]);eng=sys.argv[2] if len(sys.argv)>2 else 'chromium'
U=os.environ.get("TEST_URL") or "http://localhost:8852/";bad=[];ok=0
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
with sync_playwright() as p:
    b=getattr(p,eng).launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if eng=='chromium' else []);c=b.new_context(viewport={'width':W,'height':800});g=c.new_page();g.set_default_timeout(20000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)))
    X="()=>+document.querySelector('#ride').getAttribute('transform').match(/translate\\(([\\d.]+)/)[1]"
    g.goto(U);v=lambda:g.locator('#list li:visible').count();F="document.querySelector('.find').getBoundingClientRect().top+scrollY"
    t(v()==10,f'처음 {v()}곳');h0=g.evaluate(F);t('민속촌' in g.locator('.sign').inner_text() and '계단' in g.locator('.res').inner_text(),'첫 화면 결론은 처음부터 보임')
    g.wait_for_timeout(1700);x=g.evaluate(X);t(40<x<70,f'움찔하고 기다림 {x}');t(g.evaluate("+document.querySelector('#seen rect').getAttribute('width')")<100,'앞길은 가려져 있음')
    r=g.locator('#road').bounding_box();k=min(520,r['width'])/360;y=r['y']+r['height']*.6
    g.mouse.click(r['x']+100*k,y);g.wait_for_timeout(100);g.mouse.move(r['x']+100*k,y);g.mouse.down();g.mouse.move(r['x']+101*k,y+60,steps=4);g.mouse.up();t(abs(g.evaluate(X)-x)<2,'톡 치거나 세로로 넘길 때는 가만히')
    g.wait_for_timeout(10500);t(g.evaluate(X)>300,f'가만히 두면 결과까지 {g.evaluate(X)}');t(not g.locator('.pre').count(),'결과 보임');t(abs(g.evaluate(F)-h0)<1,'결과가 나와도 화면이 안 밀림')
    g.click('.tabs button:nth-child(3)');t('자작나무숲' in g.locator('.sign').inner_text() and '완만' in g.locator('#said').inner_text() and not g.locator('.mode:visible').count(),'대표 바꾸기');g.click('.tabs button:nth-child(2)');t('수원 화성' in g.locator('.sign').inner_text() and g.locator('.mode:visible').count()==1,'대표 되돌리기');t('undefined' not in g.locator('body').inner_text(),'undefined')
    g.click('#push');g.wait_for_selector('#push.done');g.wait_for_timeout(200);t(abs(g.evaluate(X)-134)<2,f'수원 화성 멈춤 {g.evaluate(X)}');t('입구까지는 길 기록이 있고, 안쪽은 전화로 확인해야 합니다' in g.locator('.res h2').inner_text(),'수원 화성 결과')
    g.click('#push');g.wait_for_selector('#push.done');g.wait_for_timeout(200);r=g.locator('#road').bounding_box();y=r['y']+r['height']*.6
    g.mouse.move(r['x']+130*k,y);g.mouse.down();g.mouse.move(r['x']+70*k,y,steps=6);g.wait_for_timeout(200);t(abs(g.evaluate(X)-74)<5,f'손가락 뒤로 {g.evaluate(X)}')
    g.mouse.move(r['x']+100*k,y,steps=4);g.wait_for_timeout(200);t(abs(g.evaluate(X)-104)<5,f'손가락 앞으로 {g.evaluate(X)}');g.mouse.up();g.wait_for_timeout(300);t(abs(g.evaluate(X)-104)<5,'손 떼면 그 자리')
    g.focus('#road');g.keyboard.press('ArrowRight');g.wait_for_timeout(400);t(g.evaluate(X)>125,'화살표 키');t(g.locator('#more').get_attribute('href').endswith(urllib.parse.quote('수원-화성')+'/#s'),'자세히 링크')
    g.click('.who [data-w=w]');t('휠체어' in g.locator('h1').inner_text() and '계단' in g.locator('.fact').inner_text(),'휠체어 첫 문장');g.click('.who [data-w=s]')
    # 찾기
    for q,n,name in (('비자림',1,'비자림'),('제주 비자림',1,'비자림'),('경기 에버랜드',1,'에버랜드'),('경상북도',9,''),('제주비자림',1,'비자림'),('충청도단양',3,''),('수도권',24,''),('용인에버랜드',1,''),('서울시',9,''),('서울특별시 과학관',1,'국립어린이과학관'),('제주도',8,''),('롯데월드',0,'')):
        g.fill('#q',q);t(v()==n,f'찾기 {q} {v()}');
        if name:t(name in g.locator('#list li:visible').first.inner_text(),f'찾기 {q} 이름')
        if not n:t('찾는 이름이 없습니다' in g.locator('#cnt').inner_text(),'빈 결과 안내')
    g.click('#every');t(v()==58 and g.input_value('#q')=='','전체 보기')
    for a,n in zip('abcd',(4,10,34,10)):
        g.click(f'.rows [data-g={a}]');t(v()==n and f'{n}곳' in g.locator('#cnt').inner_text(),f'묶음 {a} {v()}');t(g.locator('#every:visible').count()==1,'되돌리기 단추')
    g.fill('#q','롯데');t(v()==0,'묶음 안 찾기');g.fill('#q','제주');t('다른 묶음' in g.locator('#cnt').inner_text() or v()>0,'묶음과 이름을 함께');g.click('#every');g.goto('about:blank');g.goto(U);t(v()==58,'펼친 목록 기억');g.evaluate('sessionStorage.clear()');g.goto('about:blank');g.goto(U);g.click('#rest');t(v()==58 and g.locator('#rest:visible').count()==0,'모두 보기')
    # 링크 58개
    L=g.evaluate("[...document.querySelectorAll('#list a')].map(a=>a.href)");t(len(set(L))==58,'링크 수');t(all(g.request.get(l,max_retries=3).ok for l in L),'깨진 링크')
    # 들은 답 모으기
    g.goto(U+'p/'+urllib.parse.quote('키자니아-서울')+'/#s');g.click('[data-i="entry"]:visible');g.goto(U);f=g.locator('#list li').first.inner_text();t('키자니아' in f and '전화로 들은 답: 입구까지 갈 수 있대요' in f,'들은 답이 맨 위 '+f)
    g.click('.who [data-w=w]');t('키자니아' not in g.locator('#list li').first.inner_text(),'휠체어 목록에 유모차 답');g.click('.who [data-w=s]');t('키자니아' in g.locator('#list li').first.inner_text(),'유모차로 돌아오면 다시 맨 위')
    # 휠체어로 바꾸면 묶음 수와 자세한 쪽도 휠체어
    g.click('.who [data-w=w]');g.click('.rows [data-g=a]');t(v()==2,f'휠체어 다니기 좋음 {v()}');g.locator('#list li:visible a').first.click();g.wait_for_timeout(200);t(g.locator('.who [data-w=w]').get_attribute('aria-pressed')=='true','휠체어로 들어감')
    g.go_back();g.wait_for_timeout(300);t(v()==2,f'돌아오면 고른 묶음 그대로 {v()}');g.click('#every');g.click('.who [data-w=s]');t('전화 답이 있는 1곳' in g.locator('#jump').inner_text(),'이어서 보기')
    # 맨 위 찾기
    g.goto(U);g.fill('#q0','첨성');t(g.locator('#hits a').count()==1,'맨 위 찾기 한 곳');g.fill('#q0','경기');t(g.locator('#hits a').count()==5 and '15곳' in g.locator('#hits button').inner_text(),'맨 위 찾기 지역');g.fill('#q0','없는곳');t('목록에 없는 곳' in g.locator('#hits').inner_text() and g.locator('#hits button').count()==2,'맨 위 찾기 없음');g.locator('#hits button').last.click();g.wait_for_timeout(300);t(v()==58,'없을 때 모두 보기');g.fill('#q0','첨성대 유모차 돼?');t(g.locator('#hits a').count()==1,'말을 덧붙여도 찾음');g.press('#q0','Escape');t(not g.locator('#hits').is_visible(),'닫기');g.fill('#q0','경기');g.click('#hits button');g.wait_for_timeout(700);t(v()==15,f'모두 보기 {v()}');g.fill('#q','');g.fill('#q0','첨성');g.press('#q0','Enter');g.wait_for_selector('.sign h1');t('첨성대' in g.locator('.sign h1').inner_text(),'엔터로 이동');t(not g.locator('#toask').is_visible() and '확인해야' in g.locator('.res h2').inner_text() and g.evaluate("getComputedStyle(document.querySelector('.res h2 span:not([hidden])')).visibility")=='visible','장소 쪽 결론은 처음부터 보임');g.click('#push');g.wait_for_selector('#push.done');g.click('#toask');g.wait_for_timeout(900);t(g.evaluate("document.querySelector('.ask').getBoundingClientRect().top")<500,'전화로 묻기');g.click('.seekl');g.wait_for_selector('#q0');g.wait_for_timeout(300);t(g.evaluate("document.activeElement.id")=='q0','장소 쪽 찾기');g.goto(U+'?list');g.wait_for_timeout(500);t(abs(g.evaluate("document.querySelector('.find').getBoundingClientRect().top"))<60,'목록으로 바로');g.fill('#q','경주');t(not g.locator('.rows').is_visible(),'찾는 동안 막대 접기');g.fill('#q','')
    # 저장이 막힌 브라우저
    z=b.new_context(viewport={'width':W,'height':800},reduced_motion='reduce');z.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('막힘')}});Object.defineProperty(window,'sessionStorage',{get(){throw new Error('막힘')}})");y=z.new_page();y.on('pageerror',lambda e:bad.append('저장 막힘 오류 '+str(e)))
    y.goto(U+'p/'+urllib.parse.quote('에버랜드')+'/#s.half.20261220');t('보낸 사람이 들은 답' in y.locator('.res h2').inner_text(),'저장이 막혀도 받은 답');y.click('.heard [data-i=all]:visible');y.click('.who [data-w=w]');y.click('.who [data-w=s]');t('내가 들은 답: 계단 없이' in y.locator('.res h2').inner_text(),'저장이 막혀도 내 답');t('저장되지 않습니다' in y.locator('#kept').inner_text(),'저장 막힘 안내')
    # 동작 줄이기: 저절로 넘어가지 않고, 누르면 결과, 다시 누르면 처음
    y.goto('about:blank');y.goto(U);y.wait_for_timeout(8000);L=lambda:y.locator('#push').inner_text();t(L()=='밀어 보기' and y.locator('.pre').count()==1,'동작 줄이기 저절로 안 넘김');y.click('#push');t(L()=='처음으로' and not y.locator('.pre').count(),'동작 줄이기 결과');y.click('#push');t(L()=='밀어 보기','동작 줄이기 처음으로')
    y.goto('about:blank');y.goto(U+'#w');t('p/' in y.locator('#more').get_attribute('href') and y.locator('#more').get_attribute('href').endswith('#w'),'첫 화면 링크에 휠체어')
    # 진짜 손가락(터치): 마우스와 다르게 움직여서 따로 본다
    if eng=='chromium':
        m=b.new_context(viewport={'width':W,'height':800},has_touch=True,is_mobile=True,device_scale_factor=2).new_page();d=m.context.new_cdp_session(m)
        for u2 in (U,U+'p/'+urllib.parse.quote('서울식물원')+'/',U+'p/'+urllib.parse.quote('한국민속촌')+'/'):
            m.goto(u2);m.wait_for_selector('.stage.on,.stage:not(.d3)');m.wait_for_timeout(1500);h=m.evaluate(X);r=m.locator('#road').bounding_box();k=min(520,r['width'])/360;x0,y0=r['x']+40*k,r['y']+r['height']*.6;P=lambda x,y:[{'x':x,'y':y,'id':1}]
            d.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':P(x0,y0)})
            for z in range(1,16):d.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':P(x0+z*8*k,y0+(z%2))});m.wait_for_timeout(16)
            m.wait_for_timeout(150);x=m.evaluate(X);t(105<x-h<135 or abs(x-134)<2 and h<100,f'터치로 120만큼 끌기 {h} {x}');d.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});m.wait_for_timeout(200);t(abs(m.evaluate(X)-x)<3,'터치를 떼면 그 자리')
        m.mouse.wheel(0,400);m.wait_for_timeout(5000);t(m.locator('#push').inner_text()=='다시 밀기','밀다 만 뒤 아래로 넘기면 끝까지')
        m.goto(U);r=m.locator('#road').bounding_box();x0,y0=r['x']+40*k,r['y']+r['height']*.6;d.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':P(x0,y0)})
        for z in range(1,11):d.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':P(x0+z*30*k,y0)});m.wait_for_timeout(25)
        d.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});m.wait_for_timeout(3500);t(m.locator('#push').inner_text()=='다시 밀기','빠르게 끝까지 밀고 떼면 결과')
        m.goto(U);d.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':P(x0,y0)})
        for z in range(1,7):d.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':P(x0+z*10*k,y0)});m.wait_for_timeout(25)
        d.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});m.wait_for_timeout(300);t('더 밀어' in m.locator('#hint').inner_text(),'도중에 놓으면 안내');m.wait_for_timeout(6000);t(m.locator('#push').inner_text()=='다시 밀기','도중에 놓아도 이어서 끝까지')
        m.goto(U+'p/'+urllib.parse.quote('한국민속촌')+'/#s.detour.20261220');m.wait_for_timeout(5500);t('계단' in m.locator('#rec').inner_text() and '비가 온 뒤' in m.locator('#unknown').inner_text(),'답을 들어도 기록의 경고가 남음')
        m.goto(U);x=m.evaluate(X);d.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':P(200,600)})
        for z in range(1,16):d.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':P(200+z,600-z*20)});m.wait_for_timeout(16)
        d.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});m.wait_for_timeout(200);t(m.evaluate('scrollY')>100,f"세로로 넘기면 화면이 내려감 {m.evaluate('scrollY')}")
    # 글자 두 배
    d=c.new_page()
    for u2 in(U,U+'p/'+urllib.parse.quote('에버랜드')+'/'):
        d.goto(u2);d.evaluate("[...document.querySelectorAll('body *')].map(e=>[e,parseFloat(getComputedStyle(e).fontSize)]).forEach(([e,s])=>e.style&&!e.closest('svg')&&(e.style.fontSize=s*2+'px'))");t(d.evaluate("document.documentElement.scrollWidth-innerWidth")<=0,'글자 두 배 넘침 '+str(d.evaluate("document.documentElement.scrollWidth-innerWidth")))
    g.goto('about:blank');g.goto(U)
    # 가로 넘침과 작은 단추
    t(g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0,'넘침');o=g.evaluate("[...document.querySelectorAll('button,.list a,.logo,#q,.more a')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent.slice(0,20))");t(not o,f'작은 단추 {o}')
    # 자바스크립트가 꺼져도 읽힌다
    n=b.new_context(java_script_enabled=False).new_page();n.goto(U);x=n.locator('body').inner_text();t('비자림' in x and '파주 타조마을' in x and '휠체어' in x,'자바스크립트 없음')
    b.close()
print(eng,W,'통과',ok,'실패',len(bad));print('\n'.join(bad))
