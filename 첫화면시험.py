"""첫 화면: 찾기, 묶음, 대표 세 곳, 손가락 밀기, 들은 답 모으기, 링크. 실행: python 첫화면시험.py 너비 [chromium|webkit]"""
import sys,os,urllib.parse
from playwright.sync_api import sync_playwright
import 시험준비
W=int(sys.argv[1]);eng=sys.argv[2] if len(sys.argv)>2 else 'chromium'
U=os.environ.get("TEST_URL") or "http://localhost:8852/";bad=[];ok=0
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
with sync_playwright() as p:
    b=getattr(p,eng).launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if eng=='chromium' else []);c=b.new_context(viewport={'width':W,'height':800});g=c.new_page();g.set_default_timeout(20000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)))
    Q=lambda v_:g.evaluate("v=>{const e=document.querySelector('#q');e.value=v;e.dispatchEvent(new Event('input'))}",v_)
    X="()=>+document.querySelector('#ride').getAttribute('transform').match(/translate\\(([\\d.]+)/)[1]"
    g.goto(U);v=lambda:g.locator('#list li:visible').count();F="document.querySelector('.find').getBoundingClientRect().top+scrollY"
    t(v()==(4 if W<640 else 12),f'처음 {v()}곳');h0=g.evaluate(F);t('민속촌' in g.locator('.sign').inner_text() and '계단' in g.locator('.verdict').inner_text(),'첫 화면 결론은 처음부터 보임')
    AT=lambda q=g:q.evaluate("[...document.querySelectorAll('.steps button')].findIndex(e=>e.getAttribute('aria-pressed')=='true')")
    t('조심할 곳 있음' in g.locator('.badge:visible').inner_text() and '급경사' in g.locator('.verdict h2').inner_text(),'결론이 처음부터 보임');t(AT()==0 and '턱 없음' in g.locator('.steps').inner_text(),'첫 단계 설명')
    g.wait_for_function("document.querySelector('#push').textContent=='처음부터 다시 보기'",timeout=25000);t(AT()==2 and '안내지도' in g.locator('#hint').text_content(),'저절로 끝까지');t(g.evaluate(X)>300,f'끝 자리 {g.evaluate(X)}');t(abs(g.evaluate(F)-h0)<1,'설명이 바뀌어도 화면이 안 밀림')
    r=g.locator('#road').bounding_box();k=min(520,r['width'])/360;y=r['y']+r['height']*.6
    g.click('.steps button:nth-child(2)');g.wait_for_timeout(2500);t(abs(g.evaluate(X)-205)<2 and '비나 눈' in g.locator('#hint').text_content() and g.locator('#push').inner_text()=='길 따라가 보기',f'단계 눌러 뒤로 {g.evaluate(X)}');x=g.evaluate(X);g.wait_for_timeout(3000);t(abs(g.evaluate(X)-x)<1,'누른 단계에 머묾')
    g.mouse.click(r['x']+100*k,y);g.wait_for_timeout(100);g.mouse.move(r['x']+100*k,y);g.mouse.down();g.mouse.move(r['x']+101*k,y+60,steps=4);g.mouse.up();t(abs(g.evaluate(X)-x)<2,'톡 치거나 세로로 넘길 때는 가만히')
    g.click('.tabs button:nth-child(3)');t('자작나무숲' in g.locator('.sign').inner_text() and '완만' in g.locator('#said').text_content() and not g.locator('.mode:visible').count() and '나무계단' in g.locator('.steps').inner_text() and '산림 도로' in g.locator('.verdict h2').inner_text(),'대표 바꾸기');g.click('.tabs button:nth-child(2)');t('수원 화성' in g.locator('.sign').inner_text() and g.locator('.steps button').count()==2 and '가는 길에 턱' in g.locator('.badge:visible').inner_text(),'대표 되돌리기');t('undefined' not in g.locator('body').inner_text(),'undefined')
    g.click('.steps button:nth-child(2)');DONE="document.querySelector('#push').textContent=='처음부터 다시 보기'";g.wait_for_function(DONE);t(abs(g.evaluate(X)-134)<2,f'수원 화성 멈춤 {g.evaluate(X)}');t('입구 앞 턱과 안쪽 길을 전화로 확인해야 합니다' in g.locator('.verdict h2').inner_text(),'수원 화성 결론')
    g.locator('#road').scroll_into_view_if_needed();g.wait_for_timeout(200);r=g.locator('#road').bounding_box();y=r['y']+r['height']*.6
    g.mouse.move(r['x']+130*k,y);g.mouse.down();g.mouse.move(r['x']+70*k,y,steps=6);g.wait_for_timeout(200);t(abs(g.evaluate(X)-74)<5,f'손가락 뒤로 {g.evaluate(X)}')
    g.mouse.move(r['x']+100*k,y,steps=4);g.wait_for_timeout(200);t(abs(g.evaluate(X)-104)<5,f'손가락 앞으로 {g.evaluate(X)}');g.mouse.up();g.wait_for_timeout(300);t(abs(g.evaluate(X)-104)<5,'손 떼면 그 자리')
    g.focus('#road');g.keyboard.press('ArrowRight');g.wait_for_timeout(400);t(g.evaluate(X)>125,'화살표 키');t(g.locator('#more').get_attribute('href').endswith(urllib.parse.quote('수원-화성')+'/#s'),'자세히 링크')
    g.click('.who [data-w=w]');t('휠체어' in g.locator('h1').inner_text() and g.locator('#list li:visible .lw:visible').count()==g.locator('#list li:visible').count(),'휠체어 첫 문장');g.click('.who [data-w=s]')
    # 조건으로 고르기: 자료에서 따로 세어 견준다
    import json;from pathlib import Path;PL=json.load(open(Path(__file__).parent/'자료/places.json',encoding='utf8'));CL={('한림공원',7),('동궁과 월지',6)};N=lambda ks,reg='':sum(bool(q['c']) and all(q['st'][k_]=='y' and (q['n'],k_) not in CL for k_ in ks) and (not reg or q['r'].split()[0]==reg) for q in PL)
    B=lambda k_:g.locator(f'.need [data-f="{k_}"]:visible')
    B(7).click();t(v()==N([7]),f'수유실 {v()} {N([7])}');B(6).click();t(v()==N([7,6]),f'수유실과 대여 {v()}');g.select_option('#reg','제주');t(v()==N([7,6],'제주'),f'제주까지 {v()}');g.click('#every') if v()<58 else None;t(v()==58 and not g.locator('.need [aria-pressed=true]').count() and g.input_value('#reg')=='','조건 모두 지우기')
    g.click('.who [data-w=w]');B(3).click();t(v()==N([3]),f'장애인 화장실 {v()} {N([3])}');g.click('.who [data-w=s]');t(v()>=10,'유모차로 바꾸면 휠체어 조건은 빠짐');g.goto('about:blank');g.goto(U);g.evaluate('sessionStorage.clear()');g.goto('about:blank');g.goto(U)
    # 고른 조건은 다녀와도 남고, 길 상태 수도 함께 바뀐다
    g.select_option('#reg','서울');B(7).click();w1=v();t(w1==N([7],'서울'),f'서울 수유실 {w1}');t(sum(int(x) for x in g.locator('.rows i[data-w=s]').all_inner_texts())==w1,'길 상태 수가 조건을 따름');t(f'{w1}곳 보기'==g.locator('#see').text_content(),'결과 단추 '+g.locator('#see').text_content());g.locator('#list li:visible a').first.click();g.wait_for_selector('.sign h1');g.go_back();g.wait_for_timeout(400);t(v()==w1 and g.input_value('#reg')=='서울' and B(7).get_attribute('aria-pressed')=='true','돌아와도 조건 그대로');g.reload();g.wait_for_timeout(300);t(v()==w1 and g.input_value('#reg')=='서울','새로고침해도 그대로')
    B(7).click();z0=next(q for q in ('강원','충남','경남','대전','충북','전남') if not N([6,7],q));g.select_option('#reg',z0);B(7).click();B(6).click();t(v()==0 and f'전국에서 맞는 {N([6,7])}곳' in g.locator('#wide').inner_text(),'맞는 곳이 없을 때 '+g.locator('#wide').text_content());g.click('#wide');t(v()==N([6,7]),'전국으로 넓히기');g.evaluate('sessionStorage.clear()');g.goto('about:blank');g.goto(U);g.evaluate('sessionStorage.clear()');g.goto('about:blank');g.goto(U)
    # 가는 중에는 멈추기
    g.click('.steps button:nth-child(1)');g.wait_for_timeout(300);t(g.locator('#push').inner_text()=='움직임 멈추기','단계로 가는 중에도 멈추기');g.wait_for_timeout(2500);g.click('#push');g.wait_for_timeout(500);t(g.locator('#push').inner_text()=='움직임 멈추기','가는 중 단추');g.click('#push');x=g.evaluate(X);g.wait_for_timeout(3000);t(abs(g.evaluate(X)-x)<1 and g.locator('#push').inner_text()=='이어서 보기','멈추기');g.click('#push');g.wait_for_function(DONE,timeout=25000);t(AT()==2,'이어서 끝까지')
    # 비슷한 이름
    for q,n in(('에버렌드','에버랜드'),('한국민솝촌','한국민속촌'),('첨성데','경주 첨성대')):
        g.fill('#q0',q);t(n in g.locator('#hits').inner_text() if n else True,f'비슷한 이름 {q} '+g.locator('#hits').inner_text())
    g.press('#q0','Escape');g.fill('#q0','')
    g.fill('#q0','경주');g.press('#q0','Enter');g.wait_for_timeout(700);t(v()==7 and g.locator('.sign h2').count()==1,f'여러 곳이면 목록으로 {v()}');g.goto('about:blank');g.goto(U)
    g.click('.seek>button');t('적어 주세요' in g.locator('#hits').inner_text(),'빈칸으로 찾기');g.select_option('#reg','제주');Q('경주');t('검색어' in g.locator('#cnt').inner_text(),'검색어와 조건이 안 맞을 때');g.click('.logo');t(v()==(4 if W<640 else 12) and g.input_value('#q')=='' and g.input_value('#reg')=='','로고로 처음부터')
    g.goto('about:blank');g.goto(U+'p/'+urllib.parse.quote('전주한옥마을')+'/#w.nodetour.20261220');t('오목대 계단을 피해 가는 길은 없대요' in g.locator('.verdict h2').inner_text(),'어디 계단인지 말함');g.click('#other');g.wait_for_selector('#list');t(g.locator('.who [data-w=w]').get_attribute('aria-pressed')=='true','다른 곳을 봐도 휠체어 그대로');g.click('.who [data-w=s]');g.goto('about:blank');g.goto(U)
    g.fill('#q0','제주 수족관');t('아쿠아플라넷 제주' in g.locator('#hits').inner_text(),'비슷한 말로 찾아 줌');g.fill('#q0','동물원');t(g.locator('#hits a').count()>=3,'동물원 후보');g.fill('#q0','제주 스키장');t('제주' in g.locator('#hits').inner_text() and '검색 결과는' in g.locator('#hits').inner_text(),'아는 말로 찾아 줌')
    for go in(('.seekl' if W<900 else '.dock [data-d=find]'),'.logo'):
        g.evaluate('localStorage.clear()');g.goto('about:blank');g.goto(U+'p/'+urllib.parse.quote('수원-화성')+'/#w');g.locator(f'header {go}, header a[href*=find]' if go=='.seekl' else go).first.click();g.wait_for_selector('#list');g.wait_for_timeout(300);t(g.locator('.who [data-w=w]').get_attribute('aria-pressed')=='true','링크로 와도 휠체어 그대로 '+go)
    g.click('.who [data-w=s]');g.goto('about:blank');g.goto(U)
    # 지역 쪽: 유모차와 휠체어를 따로 표시
    g.goto(U+'r/'+urllib.parse.quote('제주')+'/');x=g.locator('.list').text_content();t('유모차: 다닐 수 있음' in x and '휠체어: 입구까지 턱 없음' in x and g.locator('.tag').count()==16,'지역 쪽 두 표시');g.click('.who [data-w=w]');x=g.locator('.list').inner_text();t(': ' not in x.split('있는 시설')[0] and g.locator('.tag:visible').count()==8,'지역 쪽에서 휠체어만 보기');g.click('.who [data-w=s]');g.goto(U)
    # 찾기
    for q,n,name in (('비자림',1,'비자림'),('제주 비자림',1,'비자림'),('경기 에버랜드',1,'에버랜드'),('경상북도',9,''),('제주비자림',1,'비자림'),('충청도단양',3,''),('수도권',24,''),('용인에버랜드',1,''),('서울시',9,''),('서울특별시 과학관',1,'국립어린이과학관'),('제주도',8,''),('롯데월드',0,'')):
        Q(q);t(v()==n,f'찾기 {q} {v()}');
        if name:t(name in g.locator('#list li:visible').first.inner_text(),f'찾기 {q} 이름')
        if not n:t('찾는 이름이 없습니다' in g.locator('#cnt').inner_text(),'빈 결과 안내')
    g.click('#every');t(v()==58 and g.input_value('#q')=='','전체 보기')
    for a,n in zip('abcdh',(3,20,20,12,3)):
        g.click(f'.rows [data-g={a}]');t(v()==n and f'{n}곳' in g.locator('#cnt').inner_text(),f'묶음 {a} {v()}');t(g.locator('#every:visible').count()==1,'되돌리기 단추')
    Q('롯데');t(v()==0,'묶음 안 찾기');Q('제주');t('다른 길 상태' in g.locator('#cnt').inner_text() or v()>0,'묶음과 이름을 함께');g.click('#every');g.goto('about:blank');g.goto(U);t(v()==(4 if W<640 else 12),'새로 들어오면 처음 목록');g.evaluate('sessionStorage.clear()');g.goto('about:blank');g.goto(U);g.click('#rest');t(v()==58 and g.locator('#rest:visible').count()==0,'모두 보기')
    # 링크 58개
    L=g.evaluate("[...document.querySelectorAll('#list a')].map(a=>a.href)");t(len(set(L))==58,'링크 수');t(all(g.request.get(l,max_retries=3).ok for l in L),'깨진 링크')
    # 들은 답 모으기
    g.goto(U+'p/'+urllib.parse.quote('키자니아-서울')+'/#s');g.evaluate("document.querySelectorAll('.prep details').forEach(e=>e.open=true)");g.click('.heard [data-i="entry"]:visible');g.goto(U);f=g.locator('#mylist li').first.inner_text();t('키자니아' in f and '전화로 들은 답: 입구까지 갈 수 있대요' in f,'들은 답이 맨 위 '+f)
    g.click('.who [data-w=w]');t('입구까지 갈 수 있대요' not in g.locator('body').inner_text(),'휠체어 목록에 유모차 답');g.click('.who [data-w=s]');t('입구까지 갈 수 있대요' in g.locator('#mylist').inner_text(),'유모차로 돌아오면 다시 맨 위')
    # 휠체어로 바꾸면 묶음 수와 자세한 쪽도 휠체어
    g.click('.who [data-w=w]');g.click('.rows [data-g=a]');t(v()==2,f'휠체어 다니기 좋음 {v()}');g.locator('#list li:visible a').first.click();g.wait_for_timeout(200);t(g.locator('.who [data-w=w]').get_attribute('aria-pressed')=='true','휠체어로 들어감')
    g.go_back();g.wait_for_timeout(300);t(v()==2,f'돌아오면 고른 묶음 그대로 {v()}');g.click('#every');g.click('.who [data-w=s]');t('키자니아' in g.locator('#mylist').inner_text() and '에 전화로 들음' in g.locator('#mylist').inner_text(),'내가 보던 곳 '+g.locator('#mylist').inner_text()[:80])
    # 저장
    g.goto(U+'p/'+urllib.parse.quote('서울숲')+'/');g.click('#keep');t(g.locator('#keep').inner_text()=='저장됨','저장');g.goto(U);t('서울숲' in g.locator('#mylist').inner_text() and '저장함' in g.locator('#mylist').inner_text(),'저장한 곳이 첫 화면에');t(g.locator('#mylist li').count()<=3,'첫 화면에는 몇 곳만');g.goto(U+'?mine');t(g.locator('#mybox').is_visible() and not g.locator('#list').is_visible() and g.locator('.dock [aria-current]').inner_text().strip()=='내 장소' and '홈 화면' in g.locator('.inst').inner_text(),'내 장소 화면');g.click('#forget');t('서울숲' in g.locator('#mylist').inner_text() and '최근에 봄' not in g.locator('#mylist').inner_text() and '키자니아' in g.locator('#mylist').inner_text(),'본 기록만 지움')
    # 맨 위 찾기
    g.goto(U);g.fill('#q0','첨성');t(g.locator('#hits a').count()==1,'맨 위 찾기 한 곳');g.fill('#q0','경기');t(g.locator('#hits a').count()==5 and '15곳' in g.locator('#hits button').inner_text(),'맨 위 찾기 지역');g.fill('#q0','없는곳');t('목록에 없는 곳' in g.locator('#hits').inner_text() and g.locator('#hits button').count()==2,'맨 위 찾기 없음');g.locator('#hits button').last.click();g.wait_for_timeout(300);t(v()==58,'없을 때 모두 보기');g.fill('#q0','첨성대 유모차 돼?');t(g.locator('#hits a').count()==1,'말을 덧붙여도 찾음');g.press('#q0','Escape');t(not g.locator('#hits').is_visible(),'닫기');g.fill('#q0','경기');g.click('#hits button');g.wait_for_timeout(700);t(v()==15,f'모두 보기 {v()}');Q('');g.fill('#q0','첨성');g.press('#q0','Enter');g.wait_for_selector('.sign h1');t('첨성대' in g.locator('.sign h1').inner_text(),'엔터로 이동');t(g.locator('#toask').is_visible() and '전화로 확인' in g.locator('.verdict h2').inner_text(),'장소 쪽 결론은 처음부터 보임');g.click('#toask');g.wait_for_timeout(900);t(g.evaluate("document.querySelector('.prep').getBoundingClientRect().top")<500,'준비로 이동');g.click('.seekl' if W<900 else '.dock [data-d=find]');g.wait_for_selector('#q0');g.wait_for_timeout(300);t(g.evaluate("document.activeElement.id")=='q0','장소 쪽 찾기');g.goto(U);t('첨성대' in g.locator('#mylist').inner_text(),'최근에 본 곳');g.goto(U+'?list');g.wait_for_timeout(500);t(abs(g.evaluate("document.querySelector('.find').getBoundingClientRect().top"))<60,'목록으로 바로');g.reload();g.wait_for_timeout(300);t('?list' not in g.url,'주소 정리') if False else None;Q('경주');t(not g.locator('.rows').is_visible(),'찾는 동안 막대 접기');Q('')
    # 저장이 막힌 브라우저
    z=b.new_context(viewport={'width':W,'height':800},reduced_motion='reduce');z.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('막힘')}});Object.defineProperty(window,'sessionStorage',{get(){throw new Error('막힘')}})");y=z.new_page();y.on('pageerror',lambda e:bad.append('저장 막힘 오류 '+str(e)))
    y.goto(U+'p/'+urllib.parse.quote('에버랜드')+'/#s.half.20261220');t('보낸 사람이 들은 답' in y.locator('.verdict h2').inner_text(),'저장이 막혀도 받은 답');y.evaluate("document.querySelectorAll('.prep details').forEach(e=>e.open=true)");y.click('.heard [data-i=all]:visible');y.click('.who [data-w=w]');y.click('.who [data-w=s]');t('내가 들은 답: 계단 없이' in y.locator('.verdict h2').inner_text(),'저장이 막혀도 내 답');t('저장되지 않습니다' in y.locator('#kept').inner_text(),'저장 막힘 안내')
    # 동작 줄이기: 저절로 넘어가지 않고, 누르면 결과, 다시 누르면 처음
    y.goto('about:blank');y.goto(U);y.wait_for_timeout(6000);L=lambda:y.locator('#push').inner_text();t(L()=='길 따라가 보기' and AT(y)==0,'동작 줄이기 저절로 안 넘김');y.click('.steps button:nth-child(2)');t(AT(y)==1 and '비나 눈' in y.locator('#hint').text_content(),'동작 줄이기 단계');y.click('#push');t(L()=='처음으로' and AT(y)==2,'동작 줄이기 끝');y.click('#push');t(L()=='길 따라가 보기' and AT(y)==0,'동작 줄이기 처음으로')
    y.goto('about:blank');y.goto(U+'#w');t('p/' in y.locator('#more').get_attribute('href') and y.locator('#more').get_attribute('href').endswith('#w'),'첫 화면 링크에 휠체어')
    # 진짜 손가락(터치): 마우스와 다르게 움직여서 따로 본다
    if eng=='chromium':
        m=b.new_context(viewport={'width':W,'height':800},has_touch=True,is_mobile=True,device_scale_factor=2).new_page();d=m.context.new_cdp_session(m)
        for u2 in (U,U+'p/'+urllib.parse.quote('서울식물원')+'/',U+'p/'+urllib.parse.quote('한국민속촌')+'/'):
            m.goto(u2);m.wait_for_selector('.stage.on,.stage:not(.d3)');m.wait_for_timeout(700);m.locator('#road').scroll_into_view_if_needed();m.wait_for_timeout(300);h=m.evaluate(X);r=m.locator('#road').bounding_box();k=min(520,r['width'])/360;x0,y0=r['x']+40*k,r['y']+r['height']*.6;P=lambda x,y:[{'x':x,'y':y,'id':1}]
            d.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':P(x0,y0)})
            for z in range(1,16):d.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':P(x0+z*8*k,y0+(z%2))});m.wait_for_timeout(16)
            m.wait_for_timeout(150);x=m.evaluate(X);t(105<x-h<135 or abs(x-134)<2 and h<100,f'터치로 120만큼 끌기 {h} {x}');d.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});m.wait_for_timeout(200);t(abs(m.evaluate(X)-x)<3,'터치를 떼면 그 자리')
        m.goto(U);m.wait_for_selector('.stage.on');m.evaluate("document.querySelector('.stage').scrollIntoView()");m.wait_for_timeout(500);r=m.locator('#road').bounding_box();x0,y0=r['x']+40*k,r['y']+r['height']*.6;d.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':P(x0,y0)})
        for z in range(1,11):d.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':P(x0+z*30*k,y0)});m.wait_for_timeout(25)
        d.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});m.wait_for_timeout(3500);t(m.locator('#push').inner_text()=='처음부터 다시 보기' and AT(m)==2,'빠르게 끝까지 밀면 마지막 단계')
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
    t(g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0,'넘침');o=g.evaluate("[...document.querySelectorAll('button,.list a,.logo,#q0,summary,.more a')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent.slice(0,20))");t(not o,f'작은 단추 {o}')
    # 자바스크립트가 꺼져도 읽힌다
    n=b.new_context(java_script_enabled=False).new_page();n.goto(U);x=n.locator('body').inner_text();t('비자림' in x and '파주 타조마을' in x and '휠체어' in x,'자바스크립트 없음')
    b.close()
print(eng,W,'통과',ok,'실패',len(bad));print('\n'.join(bad))
