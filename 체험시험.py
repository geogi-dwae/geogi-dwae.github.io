"""첫 화면의 ‘소리로 들어 보기’, 전날 알림, 찾은 것과 바뀐 곳의 수를 시험한다. 실행: python 체험시험.py"""
import json,os,sys,urllib.parse
from playwright.sync_api import sync_playwright
import genrank_api
B=os.environ.get('TEST_URL') or "http://localhost:8852/"
ok=bad=0
def t(c,m):
    global ok,bad
    if c:ok+=1
    else:bad+=1;print('틀림',m,flush=True)
STUB="window.SpeechSynthesisUtterance=window.SpeechSynthesisUtterance||function(t){this.text=t};const q=[];window.SAID=q;const ss={speak(u){q.push(u.text);setTimeout(()=>{u.onstart&&u.onstart({});setTimeout(()=>u.onend&&u.onend({}),900)},20)},cancel(){},getVoices(){return[]},addEventListener(){},resume(){}};Object.defineProperty(window,'speechSynthesis',{value:ss,configurable:true})"
D=genrank_api.load()
with sync_playwright() as p:
    PICK=sys.argv[1:]  # 예: chromium320
    for eng,w,h in(('chromium',320,568),('webkit',375,812),('chromium',1280,800)):
        if PICK and f'{eng}{w}' not in PICK:continue
        b=getattr(p,eng).launch();c=b.new_page(viewport={'width':w,'height':h});er=[];c.on('pageerror',lambda e:er.append(str(e)));c.add_init_script(STUB);c.goto(B,wait_until='domcontentloaded',timeout=60000);c.wait_for_timeout(1200);n=f'{eng} {w}'
        t(c.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,n+' 넘침')
        t(f"{D['talk']['answers']}편 중 {D['talk']['words']['계단']}편" in c.inner_text('#news'),n+' 답 수');t(c.locator('#news .claim li').count()==1 and c.locator('#news .grs a[href*="genrank.com/ko-kr/q/"]').count()==1,n+' 첫 화면에는 한 곳만')
        c.click('#news a.rest');c.wait_for_url('**/ai/');c.wait_for_timeout(500);t(c.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,n+' AI 이야기 쪽 넘침')  # 긴 이야기는 따로 있다
        for who,no in(('w','s'),('s','w')):c.click(f'.who [data-w={who}]');t(c.locator(f'main [data-u={who}]:visible').count()>0 and c.locator(f'main [data-u={no}]:visible').count()==0,f'{n} AI 이야기 쪽 {who}만 보임')
        t(f"{D['talk']['answers']}편 중 {D['talk']['words']['계단']}편" in c.inner_text('#news'),n+' 답 수');t(c.locator('.claim li').count()==3 and c.locator('#news a[href*="genrank.com/ko-kr/q/"]').count()>=7,n+' 맞춰 본 곳과 링크')
        t(c.evaluate("Promise.all([...document.querySelectorAll('main a[href]')].filter(a=>a.origin===location.origin).map(a=>fetch(a.href).then(r=>r.ok))).then(a=>a.length>15&&a.every(Boolean))"),n+' AI 이야기 쪽의 이어진 주소')
        new=c.locator('#week .chg').first.locator('li').count()+c.locator('#week details .chg li').count();t(f'새로 나온 {new}곳' in c.inner_text('#week'),n+' 새로 나온 곳 수')
        c.goto(B,wait_until='domcontentloaded',timeout=60000);c.wait_for_timeout(1200)
        t(c.locator('.tgo a').get_attribute('href')=='walk/' and c.locator('.tgo a').bounding_box()['height']>=44,n+' 길 안내 받기 단추')
        for who in('s','w'):
            c.click(f'.who [data-w={who}]');c.evaluate('SAID.length=0');t(c.evaluate("(document.querySelector('#try').click(),getComputedStyle(document.querySelector('.tryx')).display)")!='none',n+' 여는 동안 닫기');c.wait_for_selector('.trybox.on',timeout=30000);t(c.locator('.tryx').is_hidden(),n+' 열린 뒤 닫기 숨김')
            c.wait_for_function("(w)=>SAID.some(t=>w==='s'?t.includes('유모차를 들어야'):t.includes('계단 앞에서 멈추세요'))",arg=who,timeout=40000);S=c.evaluate('SAID')
            t(any('앞에 계단이 있습니다' in x for x in S),f'{n} {who} 계단 말 {S}');t(not any(('유모차' if who=='w' else '휠체어') in x for x in S),f'{n} {who} 다른 이용자의 말');f=c.frames[-1];t(f.locator('#report').is_hidden(),n+' 저장 단추 숨김')
            if who=='s':f.click('#stop')
            else:c.wait_for_selector('.tryend:not([hidden])');t(c.evaluate("document.querySelector('.tryend a').href").endswith('/walk/'),n+' 이어 가기');c.click('.tryx')
            c.wait_for_timeout(200);t(c.locator('.trybox').count()==0 and not c.evaluate("document.documentElement.classList.contains('lock')") and c.evaluate("document.activeElement.id")=='try',n+' 닫고 돌아오기')
        c.goto(B+'p/'+urllib.parse.quote('비자림')+'/',wait_until='domcontentloaded',timeout=60000);c.wait_for_timeout(600);c.click('#ics');t('먼저 골라' in c.inner_text('#daymsg'),n+' 날짜 없음')
        c.fill('#day',c.evaluate("document.querySelector('#day').min"));c.click('#ics');t('이미 지났습니다' in c.inner_text('#daymsg'),n+' 오늘 가는 날');c.fill('#day','2031-03-01')
        with c.expect_download() as d:c.click('#ics')
        s=open(d.value.path(),encoding='utf8',newline='').read();u=s.replace('\r\n ','');t('DTSTART:20310228T100000' in s and 'TRIGGER:PT0M' in s and '064-710-7911' in u and all(len(l.encode())<=75 for l in s.split('\r\n')),n+' 달력 파일')
        t(('이야기는 없었습니다' in c.inner_text('#ai h3') or '흙길이라는 말은' in c.inner_text('#ai h3')) and c.evaluate("document.querySelector('#ai').compareDocumentPosition(document.querySelector('#prep'))")==4,n+' AI 답이 결론 바로 아래');t('8주 가운데' in c.inner_text('#said') and c.locator('#said a[href*="/ko-kr/e/"]').count()==1,n+' 나온 주와 링크');t(not er,f'{n} 오류 {er}');b.close()
print('체험 통과',ok,'실패',bad);sys.exit(bool(bad))
