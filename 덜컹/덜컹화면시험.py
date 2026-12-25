"""덜컹한 자리 남기기 화면: 가짜 흔들림과 가짜 위치로 기록, 저장, 다시 지날 때 알림, 보내기, 받기, 안 될 때를 눌러 본다.
python 덜컹화면시험.py chromium|webkit  (먼저 8852 서버)"""
import json,os,sys,urllib.parse
from playwright.sync_api import sync_playwright
U=os.environ.get('TEST_URL') or 'http://localhost:8852/';ok=0;bad=[]
def need(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
FAKE="""window.SAID=[];const V={getVoices:()=>[],cancel(){},speak(u){SAID.push(u.text)}};Object.defineProperty(window,'speechSynthesis',{value:V,configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};
window.CB=null;window.ER=null;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(f,e){CB=f;ER=e;return 1},clearWatch(){CB=null},getCurrentPosition(){}},configurable:true});
if(!window.DeviceMotionEvent)window.DeviceMotionEvent=function(){};window.SHARED=[];Object.defineProperty(navigator,'share',{value:async d=>{SHARED.push(d)},configurable:true});
// 초속 1m로 걷는다. 지난 시간은 performance.now()를 앞당겨 만든다
let T=0;const P0=performance.now.bind(performance);performance.now=()=>P0()+T;
window.RIDE=(from,to,bumps,la=37.28,lo=127.01,acc=5)=>{const d=Math.sign(to-from)||1;let ring=-1e9,B=[...bumps];for(let m=from;d>0?m<to:m>to;m+=d*.016){T+=16;if(B.length&&(d>0?m>=B[0]:m<=B[0])){ring=T;B.shift()}const q=(T-ring)/1000,v=Math.sin(T*.11)*.3+Math.sin(T*.041)*.2+(q<.6?11*Math.exp(-q*13)*Math.cos(56*q):0),e=new Event('devicemotion');Object.defineProperty(e,'accelerationIncludingGravity',{value:{x:0,y:9.81+v,z:0}});dispatchEvent(e);if(Math.round(m/.016)%62===0&&CB)CB({timestamp:Date.now(),coords:{latitude:la,longitude:lo+m/88590,accuracy:acc}})}};"""
def open_(b,w=390,h=844,at='bump/',init=FAKE,store=None,**k):
    c=b.new_context(viewport=dict(width=w,height=h),**k);c.add_init_script(init)
    if store is not None:c.add_init_script(f"if(!sessionStorage.x){{sessionStorage.x=1;localStorage.setItem('g-bump',{json.dumps(json.dumps(store))})}}")
    g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));g.goto(U+at);g.wait_for_timeout(350);return g
SPOTS=lambda g:json.loads(g.evaluate("localStorage.getItem('g-bump')||'[]'"))
over=lambda g:g.evaluate("document.documentElement.scrollWidth-innerWidth")
with sync_playwright() as p:
    b=getattr(p,sys.argv[1] if len(sys.argv)>1 else 'chromium').launch()
    # 기록하고 저장
    g=open_(b);g.click('#start');g.wait_for_timeout(100);need(g.is_visible('#live'),'기록 화면');g.evaluate('RIDE(0,120,[40,80])')
    need(g.inner_text('#n1')=='2','덜컹 두 번: '+g.inner_text('#n1'));need(100<=int(g.inner_text('#n2')[:-1])<=125,'온 거리 '+g.inner_text('#n2'))
    g.click('#stop');need('2곳' in g.inner_text('#dh'),g.inner_text('#dh'));S=SPOTS(g);need(len(S)==2,'저장 수');m=sorted((s['lo']-127.01)*88590 for s in S);need(len(m)==2 and abs(m[0]-40)<6 and abs(m[1]-80)<6,f'자리 {m}')
    g.click('.kind [data-k="턱"] >> nth=0');need(SPOTS(g)[0]['k']=='턱','무엇이었는지 저장')
    # 보내기: 출발하고 마친 곳 50m 안은 빠진다
    g.click('#dsend');g.wait_for_timeout(100);need(not g.evaluate('SHARED.length') and '보낼 자리가 없습니다' in g.inner_text('#sr'),'가까운 자리를 보냄');g.uncheck('#cut');g.click('#dsend');g.wait_for_timeout(100);url=g.evaluate('(SHARED[0]||{}).url||""');need('#b=' in url and '?' not in url,'링크 '+url)
    g.click('#back');need('2곳' in g.inner_text('#mineh'),'처음 화면의 남긴 자리');need(over(g)<=0,'넘침')
    # 다시 지날 때
    g.evaluate('SAID.length=0');g.click('#start');g.wait_for_timeout(100);g.evaluate('RIDE(0,120,[40.5])');said=g.evaluate('SAID');near=[t for t in said if '가까이에' in t];need(len(near)==2 and any('턱입니다' in t for t in near),f'다시 지날 때 {said}');g.click('#stop');S=SPOTS(g);need(len(S)==2 and max(s['n'] for s in S)==2,'같은 자리를 새로 저장함')
    # 지우기
    g.click('#dlist .del');need(len(SPOTS(g))==1,'지우기');g.click('#back');g.on('dialog',lambda d:d.accept());g.click('#wipe');need(SPOTS(g)==[] and not g.is_visible('#mine'),'모두 지우기');need(not g.er,str(g.er));g.context.close()
    # 받기
    g=open_(b,at='bump/#'+url.split('#')[1]);need('2곳' in g.inner_text('#goth'),'받은 자리');need(SPOTS(g)==[],'누르기 전에 저장함');g.click('#take');S=SPOTS(g);need(len(S)==2 and all(s['from'] for s in S),'받은 자리 저장');need('#' not in g.url,'주소에 자리가 남음');need(not g.er,str(g.er));g.context.close()
    g=open_(b,at='bump/#b=%%%x');need('읽지 못했습니다' in g.inner_text('#msg'),'망가진 링크');g.context.close()
    g=open_(b,store='x');need(not g.er and not g.is_visible('#mine'),'망가진 저장');g.context.close()
    # 평평한 길, 위치 없음, 거절, 흔들림이 안 들어오는 기기
    g=open_(b);g.click('#start');g.wait_for_timeout(100);g.evaluate('RIDE(0,60,[])');g.click('#stop');need('없었습니다' in g.inner_text('#dh') and '평평한' in g.inner_text('#dl'),'평평한 길');g.context.close()
    g=open_(b);g.click('#start');g.wait_for_timeout(100);g.evaluate('window.C0=CB;CB=null');g.evaluate('RIDE(0,60,[30])');g.click('#stop');need('위치를 찾지 못해' in g.inner_text('#dl') and '1번은' in g.inner_text('#dl'),'위치 없음 '+g.inner_text('#dl'));g.context.close()
    g=open_(b);g.click('#start');g.wait_for_timeout(100);g.evaluate('ER({code:1})');need(g.is_visible('#home') and '위치가 꺼져' in g.inner_text('#msg'),'위치 거절');g.context.close()
    g=open_(b,init=FAKE+"DeviceMotionEvent.requestPermission=async()=>'denied';");g.click('#start');g.wait_for_timeout(150);need('허용해야' in g.inner_text('#msg') and g.is_visible('#home'),'흔들림 거절');g.context.close()
    g=open_(b,init=FAKE+"DeviceMotionEvent.requestPermission=async()=>'granted';");g.click('#start');g.wait_for_timeout(150);need(g.is_visible('#live'),'흔들림 허용');g.wait_for_timeout(4200);need(g.is_visible('#home') and '들어오지 않습니다' in g.inner_text('#msg'),'흔들림이 안 들어올 때');g.context.close()
    g=open_(b);g.click('#start');g.wait_for_timeout(100);g.evaluate('RIDE(0,60,[30])');g.evaluate("dispatchEvent(new Event('pagehide'))");need(len(SPOTS(g))==1,'창을 닫으면 잃어버림');g.context.close()
    # 예
    g=open_(b);g.click('#demo');g.wait_for_selector('#done:not([hidden])',timeout=26000);need('2곳' in g.inner_text('#dh') and '예라서' in g.inner_text('#dl'),'예 '+g.inner_text('#dh'));need(SPOTS(g)==[],'예를 저장함');need(not g.is_visible('#dsend'),'예를 보냄');need(not g.er,str(g.er));g.context.close()
    g=open_(b);g.route('**/walk/m/**',lambda r:r.abort());g.click('#demo');g.wait_for_timeout(400);need('불러오지 못했습니다' in g.inner_text('#msg'),'예를 못 받을 때');g.context.close()
    # 화면 크기, 큰 글자
    L=[dict(la=37.28,lo=127.01+i/8859,k=k,day=1.79e12,n=i+1,p=1+i%2) for i,k in enumerate(['턱','돌길','틈',''])]
    for w,h in((320,640),(390,844),(768,1024),(844,390),(1280,800),(195,420)):
        g=open_(b,w,h,store=L);need(over(g)<=0,f'{w} 넘침 {over(g)}')
        for q in ['w','s']:g.click(f'[data-w={q}]');need(over(g)<=0,f'{w}{q} 넘침')
        g.click('details summary');need(over(g)<=0,f'{w} 펼침 넘침');sm=g.evaluate("[...document.querySelectorAll('button,summary,.logo')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent)");need(not sm,f'{w} 작은 단추 {sm}')
        g.click('#start');g.wait_for_timeout(100);g.evaluate('RIDE(0,70,[20,40])');need(over(g)<=0,f'{w} 기록 넘침');g.click('#stop');need(over(g)<=0 and g.is_visible('#dlist'),f'{w} 결과 넘침');need(not g.er,str(g.er));g.context.close()
    # 길 안내에서도 알린다: 수원 화성 길 위의 자리
    g=open_(b,at='walk/?p='+urllib.parse.quote('수원-화성')+'&flat#s');K=g.context.clock;K.install();g.reload();g.wait_for_timeout(300);K.run_for(600);g.wait_for_selector('#rname');q=g.evaluate("async()=>{const D=await(await fetch('m/'+encodeURIComponent('수원-화성')+'.json')).json(),W=동행.route(D);return 동행.toLL(D,...W.at(70))}")
    g.evaluate("q=>localStorage.setItem('g-bump',JSON.stringify([{la:q[0],lo:q[1],k:'',day:Date.now(),n:1},{la:q[0]+1,lo:q[1],k:'턱',day:1,n:1}]))",q);g.reload();g.wait_for_timeout(300);K.run_for(600);g.wait_for_selector('#mine');need('덜컹한 곳' in g.inner_text('#mine') and g.locator('#mine li').count()==1,'길 안내의 저장한 곳');need('지난번에 저장' in g.inner_text('#rsub'),'출발 전 '+g.inner_text('#rsub'))
    g.evaluate("async()=>{window.D_=await(await fetch('m/'+encodeURIComponent('수원-화성')+'.json')).json();window.W_=동행.route(D_)}");g.click('#start');K.run_for(100);seen=''
    for m in range(0,74):g.evaluate("m=>{const q=동행.toLL(D_,...W_.at(m));CB({coords:{latitude:q[0],longitude:q[1],accuracy:5}})}",m);K.run_for(1000);seen+=g.inner_text('#sign')
    need('지난번에 저장한 덜컹한 곳' in seen,'길 안내의 알림 '+seen[-300:]);need(any('덜컹한 곳' in t for t in g.evaluate('SAID')),'길 안내의 말');need(not g.er,str(g.er));g.context.close()
    # 자바스크립트가 꺼져도 무엇인지 읽힌다
    c=b.new_context(java_script_enabled=False);g=c.new_page();g.goto(U+'bump/');need('덜컹한 자리가 남습니다' in g.inner_text('main') and 'GenRank.com' in g.inner_text('main'),'첫 HTML');c.close();b.close()
print('덜컹 화면 통과',ok,'실패',len(bad),*bad,sep='\n ' if bad else ' ');sys.exit(bool(bad))
