"""입체 길 시험: 58쪽 × 유모차·휠체어와 전화 답 전부. 실행: python 입체시험.py 조각/전체 [chromium|webkit]"""
import sys,json,os,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
import 시험준비
i,n=map(int,sys.argv[1].split('/'));eng=sys.argv[2] if len(sys.argv)>2 else 'chromium';H=Path(__file__).parent
P=json.load(open(H/'자료/places.json',encoding='utf8'))[i::n];U=os.environ.get("TEST_URL") or "http://localhost:8852/";bad=[];ok=0
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
HIT="""()=>{const r=road3d.rects(),o=[];r.forEach((a,i)=>{if(a.x<0||a.x+a.w>innerWidth)o.push('잘림 '+a.t);const c=document.querySelector('.stage canvas').getBoundingClientRect();if(a.y<0||a.y+a.h>c.height)o.push('위아래 잘림 '+a.t);r.slice(i+1).forEach(b=>{if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h)o.push('겹침 '+a.t+'/'+b.t)})});return[o,r.map(a=>a.t),[...document.querySelectorAll('#road text')].map(e=>e.textContent),road3d.x,road3d.ride.position.y,road3d.tiles.length,road3d.r.info.render.calls,road3d.r.info.render.triangles]}"""
mc=mt=0
with sync_playwright() as p:
    b=getattr(p,eng).launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if eng=='chromium' else []);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=1);g=c.new_page();g.set_default_timeout(20000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)))
    def look(m,phone):
        global mc,mt
        g.wait_for_function("/처음부터/.test(document.querySelector('#push').textContent)");g.wait_for_timeout(1300);t(g.locator('.stage.d3.on canvas').count()==1,m+' 입체 화면')
        S=g.locator('.steps').inner_text()  # 그림이 낮으면 이름표를 하나만 남긴다: 나머지는 단계 칸에 있어야 한다
        o,L,F,x,y,k,dc,tr=g.evaluate(HIT);mc=max(mc,dc);mt=max(mt,tr);t(not o,f'{m} {o}');t(y==y and k>0,m+' 빈 값')
        t(any(a.startswith('전화:') for a in L)==phone,f'{m} 전화 이름표 {L}')
        if phone:t([a for a in L if a.startswith('전화')]==[a for a in F if a.startswith('전화')],f'{m} 평면과 다름 {L} {F}')
        else:t(all(any(w in ' '.join(L) for w in ('없다고' if '없다고' in a else '정보 없음' if '미조사' in a or '정보 없음' in a else a,)) for a in F if a not in('출발','입구','안쪽 길') and not(a.startswith('지도에') and any('여기부터 일부만' in l for l in L)) and '떠올린' not in a and not(len(L)==1 and a in S)),f'{m} 기록 이름표 빠짐 {L} {F}')
    def one(q):
        u=U+'p/'+urllib.parse.quote(q['n'].replace(' ','-'))+'/'
        for w in 'sw':
            g.goto('about:blank');g.goto(u+'#'+w);g.evaluate('localStorage.clear()');g.wait_for_selector('.on');g.evaluate("document.querySelectorAll('.prep details').forEach(e=>e.open=true)");g.locator('.steps button').last.click();look(q['n']+w,False)
        D=json.loads(g.locator('#data').text_content())['w'];c0=D['g'].get('c');B=lambda f:g.locator(f'.heard [data-i="{f}"]:visible')
        for f in D['a']:
            for up in((['entry'] if (c0==0 or D.get('gate')) and f in('all','half','stairs','detour','nodetour','fine','bad') else [])+(['stairs'] if c0 is not None and f in('detour','nodetour') else [])):
                if B(up).get_attribute('aria-pressed')!='true':B(up).click()
            B(f).click();g.click('#now button');look(q['n']+' '+f,True)
    died=0
    for q in P:  # PC 메모리가 모자라 화면이 죽으면 새 창에서 그곳을 처음부터 다시 시험하고, 죽은 횟수를 찍는다
        for again in range(3):
            keep=(ok,len(bad))
            try:one(q);break
            except Exception as x:
                if 'crashed' not in str(x) or again==2:bad.append(q['n']+' '+str(x)[:120]);break
                died+=1;ok=keep[0];del bad[keep[1]:];g=c.new_page();g.set_default_timeout(20000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)))
    b.close()
print(eng,sys.argv[1],'통과',ok,'실패',len(bad),'그리기',mc,'삼각형',mt,'화면이 죽어 다시 한 곳',died);print('\n'.join(bad[:25]))
