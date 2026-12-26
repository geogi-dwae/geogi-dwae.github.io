"""31곳을 초속 0.9m로 왕복하며 소리로 나온 말을 모은다. 말은 글자당 0.15초가 걸린다고 친다(끊긴 말은 안 센다).
꺾이는 곳, 경고, 오르막을 모두 제때 소리로 알렸는지 본다. python 소리시험.py 조각/전체 [v] [빠르기]"""
import os,re,sys,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
H=Path(__file__).resolve().parent.parent/'docs/walk';T_=(Path(__file__).resolve().parent/'좌표대조.js').read_text(encoding='utf8');U=os.environ.get('WALK_URL') or 'http://localhost:8852/walk/';i,n=map(int,sys.argv[1].split('/'));V='v' in sys.argv[2:];SP=float(next((x for x in sys.argv[2:] if x[0].isdigit()),.9));bad=[];tot=0
FAKE="""window.SAID=[];window.SpeechSynthesisUtterance=function(t){this.text=t};let cur=null;const F={getVoices:()=>[],cancel(){if(cur){clearTimeout(cur.h);cur.r[2]=1;cur=null}},speak(u){const r=[window.POS||0,u.text,0];SAID.push(r);cur={r,h:setTimeout(()=>{cur=null;u.onend&&u.onend()},500+u.text.length*150)}}};Object.defineProperty(window,'speechSynthesis',{value:F,configurable:true});localStorage.setItem('g-snd','1');window.CB=null;navigator.geolocation.watchPosition=f=>{CB=f;return 1};navigator.geolocation.clearWatch=()=>{};"""
NM={'t':'계단','car':'찻길','u':'포장 안 된','st':'계단','up':'가파른','kb':'턱'}
with sync_playwright() as p:
    b=p.chromium.launch()
    for s in sorted(x.stem for x in (H/'m').glob('*.json'))[i::n]:
        for w in 'sw':
            c=b.new_context(service_workers='block',viewport=dict(width=390,height=844),reduced_motion='reduce');c.clock.install();c.add_init_script(FAKE);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto(U+'?p='+urllib.parse.quote(s)+'&flat#'+w);c.clock.run_for(500);g.wait_for_selector('#rname');g.add_script_tag(content=T_);N=s+w
            r=g.evaluate("async()=>{window.D_=await(await fetch('m/'+encodeURIComponent(new URLSearchParams(location.search).get('p'))+'.json')).json();window.W_=동행.route(D_);window.C_=좌표대조(D_,W_);return{L:W_.L,hill:W_.hill,turns:W_.turns.map(t=>[t.a,t.d]),ev:W_.ev}}");L=r['L']
            def walk(path):
                for x in path:g.evaluate("s=>{window.POS=s;const[la,lo]=동행.toLL(D_,...W_.at(s));CB({coords:{latitude:la,longitude:lo,accuracy:6}})}",x);c.clock.run_for(1000)
                return g.evaluate("SAID.splice(0)")
            K=int(L/SP)+1;g.click('#start');A=walk([min(L,k*SP) for k in range(K+1)]);arr=g.locator('#arrive').is_visible();walk([L]*12);B=walk([max(0,L-k*SP) for k in range(K+1)])
            if V:print('##',N,arr,*(f'\n  {P:.0f} {"[끊김] " if x else ""}{t}' for P,t,x in A+[[0,'---- 올 때',0]]+B))
            wrong=lambda Z,d:[f'{P:.0f}m {x} {t}' for P,t,_ in Z if (x:=g.evaluate('([s,d,t])=>C_(s,d,t,6)',[P,d,t]))];W=wrong(A,1)+wrong(B,-1)
            A=[x for x in A if not x[2]];B=[x for x in B if not x[2]];st=[e for e in r['ev'] if e['k']=='t'];lim=st[0]['a']-6 if st and w=='w' else 1e9
            tot+=1
            if W:bad.append(N+' 좌우 틀림 '+W[0])
            def need(ok,m):
                global tot
                tot+=1
                if not ok:bad.append(N+' '+m)
            for a,d in r['turns']:
                q=['오른쪽','왼쪽']
                if a<lim:need(any('꺾입니다' in t and q[d>0] in t and a-27<=P<=a+5 for P,t,_ in A),f'갈 때 꺾임 {a}')
                if a<L-48:need(any('꺾입니다' in t and q[d<0] in t and a-5<=P<=a+27 for P,t,_ in B),f'올 때 꺾임 {a}')
            for e in r['ev']:
                if e['a']<lim+8:need(any(NM[e['k']] in t and (e['k']!='st' or re.search('쪽에도? 계단|길 옆',t)) and e['a']-34<=P<=e['a']+(2 if e['k'] in('t','kb') else 8+4*SP) for P,t,_ in A),f"갈 때 {e['k']} {e['a']:.0f}")
                if e['b']<L-48:need(any(NM[e['k']] in t and (e['k']!='st' or re.search('쪽에도? 계단|길 옆',t)) and e['b']-(2 if e['k'] in('t','kb') else 8+4*SP)<=P<=e['b']+34 for P,t,_ in B),f"올 때 {e['k']} {e['b']:.0f}")
            if r['hill']:up=['내리막','오르막'];need(any(up[r['hill']>0] in t for _,t,_ in A[:6]),'오르막 말');need(any(up[r['hill']<0] in t for _,t,_ in B),'올 때 내리막 말')
            if st and w=='w':need(any('멈추세요' in t and '바로 앞' not in t and P<=lim-2 for P,t,_ in A),'미리 멈추라는 말');need(any('멈추세요' in t and lim-8<=P<=lim+5 for P,t,_ in A),'계단 앞에서 멈추라는 말')
            else:need(arr,'도착 판')
            need(not er,str(er));c.close()
print(sys.argv[1],'확인',tot,'빠짐',len(bad),*bad[:20],sep='\n ' if bad else ' ')
sys.exit(bool(bad))
