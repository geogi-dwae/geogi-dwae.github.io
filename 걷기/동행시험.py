"""31곳을 가짜 휴대폰 위치로 걸어 본다. 서버(8852)가 켜져 있어야 함. python 동행시험.py 조각/전체 [webkit]
위치는 5m쯤 흔들리게 준다. 지도에 적힌 것마다 앞에서 미리 말했는지, 끝에서 끝났다고 말하는지, 앞으로 가는데 뒤로 튀지 않는지 본다."""
import json,sys,os,random,urllib.parse,re
from pathlib import Path
from playwright.sync_api import sync_playwright
H=Path(__file__).resolve().parent.parent/'docs/walk';U=os.environ.get('WALK_URL') or 'http://localhost:8852/walk/';i,n=map(int,sys.argv[1].split('/'));eng=sys.argv[2] if len(sys.argv)>2 else 'chromium'
ok=0;bad=[]
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
LL="""s=>{const W=window.__W,D=window.__D;return[s].flat().map(s=>{const p=W.at(s),q=W.at(s+2),r=W.at(s-2);return{ll:동행.toLL(D,...p),d:[q[0]-r[0],q[1]-r[1]]}})}"""
PREP="""async()=>{window.__D=await(await fetch('m/'+encodeURIComponent(new URLSearchParams(location.search).get('p'))+'.json')).json();window.__W=동행.route(__D);동행.raw=true;return{L:__W.L,ev:__W.ev,off:__D.off,o:__D.o}}"""
# 원본 자료(찻길, 계단, 경사, 턱, 둘레 계단)를 1m마다 가는 길과 돌아오는 길로 대 본다. walk.js가 만든 목록(ev)을 믿지 않는다
EACH=r"""()=>{const D=__D,W=__W,L=W.L,bad=[],dist=(x,y,l)=>{let b=1e9;for(let i=2;i<l.length;i+=2)for(let k=0;k<=10;k++){const X=(l[i-2]+(l[i]-l[i-2])*k/10)/2,Y=(l[i-1]+(l[i+1]-l[i-1])*k/10)/2;b=Math.min(b,Math.hypot(X-x,Y-y))}return b},at=s=>W.K[Math.max(0,W.C.findIndex(c=>c>s)-1)]||W.K[W.K.length-1];let n=0;
 const deg=v=>parseFloat(v)*(v.endsWith('°')?1:.57);for(const dir of[1,-1,0])for(let s=1;s<L-1;s++){const p=W.at(s),m=동행.tell(W,D,W.ev,s,0,8,dir,W.stair(...p)),A=m.big+m.sub,N=A+m.next,h=x=>x>=0&&x<=L&&!(dir>0?x<s:dir<0?x>s:0),no=(c,t)=>{n++;if(!c)bad.push([dir,s,t,m.big,m.sub,m.next].join(' | '))};
  no(!/undefined|NaN|-\d+m/.test(N),'빈 값');const k=at(s);if(/[PUQ]/.test(k)&&(W.C.findIndex(c=>c>s)>0)){const i=W.C.findIndex(c=>c>s);if(W.C[i]-s>.5&&s-W.C[i-1]>.5&&W.ev.some(e=>e.k==='car'&&e.a<=s&&e.b>=s)){no(/찻길/.test(A)||/계단|턱|가파른/.test(m.big),'찻길 위인데 말 없음');no(m.c!=='ok'&&m.c!=='na','찻길 위인데 초록')}}
  if(k==='t')no(/계단/.test(m.end?m.sub:m.big),'계단 위');for(let q=4;q<=26;q+=2)for(const t of dir?[s+dir*q]:[s+q,s-q])if(h(t)&&at(t)==='t')no(/계단/.test(m.end?m.sub:m.big),q+'m 앞 계단');
  for(const[v,a,b]of D.q||[])if(deg(v)>4.8){if(s>a&&s<b)no(/가파른/.test(A)||/계단/.test(m.big),'비탈 위');const e=dir>0?a-s:dir<0?s-b:-1;if(e>5&&e<=26)no(N.includes(v)&&/가파른|계단|턱/.test(m.big),'앞 비탈 '+v)}
  for(const l of W.side)if(dist(...p,l)<=8)no(/계단/.test(N)||/턱/.test(m.big),'길옆 계단');for(const x of D.x||[])if(x[0]==='턱'){const t=W.snap(x[1]/2,x[2]/2).s,e=dir?(t-s)*dir:Math.abs(t-s);if(e>=-2&&e<=26&&e>=0)no(/턱|계단/.test(m.big),'턱 '+e)}}
 return[n,bad]}"""
# 방향 판단만 떼어: 앞으로만 걷는데 위치가 흔들리고 튈 때, 계단 경고를 놓치는 일이 있는지
SHAKE=r"""()=>{let seed=7;const R=()=>(seed=(seed*16807)%2147483647)/2147483647,G=()=>Math.sqrt(-2*Math.log(R()+1e-9))*Math.cos(6.283*R()),out={};
 for(const[sd,rho]of[[3,0],[5,0],[5,.8],[8,.8],[8,.95]]){let flip=0,miss=0,N=300;for(let k=0;k<N;k++){const h=동행.heading();let e=0,f=0,m=0;const T=60+R()*150;for(let d=0;d<=250;d+=1){e=rho*e+Math.sqrt(1-rho*rho)*sd*G();const s=Math.max(0,d+e+(Math.floor(T)-40===d?18:0));h.add(s,8);if(h.dir<0)f=1;if(T-s>4&&T-s<=26&&h.dir<0&&!h.both)m=1}flip+=f;miss+=m}out[sd+'m/'+rho]=[Math.round(flip/N*100),Math.round(miss/N*1000)/10]}return out}"""
T=lambda g,q='#big':g.locator(q).inner_text()
OVER="[...document.querySelectorAll('main *,header *')].filter(e=>e.offsetParent&&!e.closest('#view,#strip')&&getComputedStyle(e).display!='inline'&&e.scrollWidth>e.clientWidth+1).map(e=>e.id||e.tagName)"
with sync_playwright() as p:
    b=getattr(p,eng).launch();F=sorted(x.stem for x in (H/'m').glob('*.json'))
    for k,s in enumerate(F[i::n]):
      for w in 'sw':
        random.seed(s+w);c=b.new_context(service_workers='block',viewport=dict(width=375,height=[664,812][k%2]),permissions=['geolocation'],reduced_motion=['reduce','no-preference'][k%2]);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));out=[];g.on('request',lambda r:out.append(r.url) if not r.url.startswith(U.replace('walk/','')) and not r.url.startswith('data:') else None)
        g.goto(U+'?p='+urllib.parse.quote(s)+'&flat#'+w);g.wait_for_selector('#sheet');I=g.evaluate(PREP);N=s+w;L=I['L'];o=I['o']
        def put(d,acc=8,jit=4,side=0):
            q=g.evaluate(LL,d)[0];la,lo=q['ll'];x,y=random.uniform(-jit,jit),random.uniform(-jit,jit);v=q['d'];m=(v[0]**2+v[1]**2)**.5 or 1;x+=-v[1]/m*side;y+=v[0]/m*side
            c.set_geolocation(dict(latitude=la+y/110950,longitude=lo+x/o[2],accuracy=acc));g.wait_for_function("n=>window.__n!==n||true",arg=0);g.wait_for_timeout(25)
        st=any(e['k']=='t' for e in I['ev']);t(('계단 앞까지만 안내' in T(g,'#rbig'))==(st and w=='w') and ('번 지나야' in T(g,'#rbig'))==(st and w=='s'),N+' 시작 결론 '+T(g,'#rbig'));t(bool(re.search('지도에는 .*계단이 없|피해 돌아가는',T(g,'#rbig')+T(g,'#rsub')))==(not st),N+' 시작 설명')
        R,Q=g.evaluate(EACH);ok+=R-len(Q);bad+=[N+' '+x for x in Q[:6]]
        t(g.locator('#first').is_visible()==(w=='w' and (any(e['k'] in('t','up','kb') for e in I['ev']) or bool(g.evaluate('__W.hill')))),N+' 먼저 전화');put(0);g.click('#start');g.wait_for_function("!/찾고/.test(document.querySelector('#big').textContent)");d=0;log=[];pr=0;back=0
        while True:
            put(d);x=g.evaluate("[document.querySelector('#big').textContent,document.querySelector('#sub').textContent,document.querySelector('#where').textContent,document.querySelector('#next').textContent,parseFloat((document.querySelector('#strip u')||{style:{left:'-1'}}).style.left)]");log.append((d,x));t(not re.search('undefined|NaN|null',' '.join(map(str,x))),f'{N} {d} 빈 값 {x}')
            t('벗어났' not in x[0] and '멀리' not in x[0],f'{N} {d}m 길 위인데 {x[0]}')
            if x[4]>=0:back+=x[4]/100*L<pr-22;pr=x[4]/100*L
            if d>=L:break
            d=min(L,d+5)
        t(back==0,f'{N} 자리가 뒤로 튐 {back}번')
        for e in I['ev']:
            nm={'t':'계단','car':'찻길','u':'포장 안 된','st':'계단','up':'가파른','kb':'턱'}[e['k']];W=[y for q,y in log if e['a']-34<=q<=max(e['b'],e['a'])+4];t(any(nm in y[0]+y[3] for y in W),f"{N} {nm} {round(e['a'])}m를 말하지 않음")
            if e['k']=='t':
                Z=[y for q,y in log if e['a']-24<=q<=e['a']-6];t(all('계단' in y[0] for y in Z),f"{N} 계단 앞에서 다른 말 {[y[0] for y in Z]}");t(not Z or ('휠체어로는' in Z[0][1])==(w=='w'),N+' 계단 설명')
        E=T(g);t(E==('여기까지 안내합니다' if I['off']>=15 else '도착점 근처입니다') or '계단' in E and st,f'{N} 끝에서 {E}')
        a=g.locator('.tel.round' if g.locator('#arrive').is_hidden() else '#acall');t(a.is_visible() and True and a.get_attribute('href').startswith('tel:'),N+' 끝에 전화 없음')
        # 돌아오는 길
        d=L;Y=[]
        while d>0:
            d=max(0,d-2);put(d,8,3);Y.append((d,T(g),T(g,'#where'),T(g,'#next')))
        t(all('돌아가는 길' in z[2] or '뒤쪽' in z[1] or '출발점' in z[1] or '벗어' in z[1] or '보고 있' in z[2] for z in Y[25:]),f"{N} 돌아오는 길로 안 봄 {[z for z in Y[25:] if '돌아가는' not in z[2] and '출발점' not in z[1]][:2]}");t('출발점 근처' in Y[-1][1] or '계단' in Y[-1][1],N+' 돌아온 끝 '+Y[-1][1])
        for e in I['ev']:
            if e['k'] in('t','up','kb') and e['b']<L-45:Z=[z for z in Y if e['b']+6<=z[0]<=e['b']+22];t(all(any(q in z[1] for q in('계단','턱','가파른')) for z in Z),f"{N} 돌아올 때 {e['k']} {Z}")
        put(L/2,70,0);t('정확하지 않' in T(g),N+' 흐린 위치에서도 말함 '+T(g));put(L/2,8,0,60);t(bool(re.search('이 길로|벗어|찻길|바닥|포장|계단|앞|턱|가파',T(g))),N+' 옆길')
        la,lo=o[0]+.2,o[1];c.set_geolocation(dict(latitude=la,longitude=lo,accuracy=8));g.wait_for_timeout(60);t('멀리' in T(g) and g.locator('#lead').is_visible() and '22km' in T(g,'#sub'),f"{N} 멀 때 {T(g)} {T(g,'#sub')}")
        put(L*.4,14,0);g.click('#report');g.click('#tiles button:has-text("돌길")');g.wait_for_timeout(30);t("‘돌길’로 저장했습니다" in T(g,'#saved') and '오차' not in T(g,'#saved'),N+' 남김 '+T(g,'#saved'));g.wait_for_timeout(650);g.click('#report');g.click('#tiles button:has-text("턱")');g.wait_for_timeout(30);t(g.locator('#say').is_hidden(),N+' 판 안 닫힘');g.click('#saved button');t(g.locator('#saved').is_hidden() and len(json.loads(g.evaluate("k=>localStorage[k]",'g-walk-'+s)))==1,N+' 목록에서 지운 뒤 취소')
        g.evaluate("k=>{const a=JSON.parse(localStorage[k]);a[0].t-=864e5;localStorage[k]=JSON.stringify(a)}",'g-walk-'+s);g.click('#stop');t(g.locator('#ready').is_visible() and g.locator('#going').is_hidden(),N+' 그만 걷기')
        g.reload();g.wait_for_selector('#sheet');g.evaluate(PREP);put(L*.4-15,8,0);g.click('#start');g.wait_for_timeout(150);t('지난번에 저장한 돌길' in T(g)+T(g,'#next') or '계단' in T(g),f"{N} 다시 왔을 때 남긴 곳 {T(g)} {T(g,'#next')}")
        t(not g.evaluate(OVER),f'{N} 넘침 {g.evaluate(OVER)}');g.click('#stop');t(not g.evaluate(OVER),f'{N} 출발 전 넘침 {g.evaluate(OVER)}');t(g.locator('#mine li').count()==1,N+' 남긴 목록');g.click('#mine li button');t(g.evaluate("k=>localStorage.getItem(k)===null",'g-walk-'+s),N+' 지우기')
        t(not er,f'{N} 오류 {er}');t(not out,f'{N} 바깥으로 나간 요청 {out}');c.close()
    c=b.new_context(service_workers='block',);g=c.new_page();g.goto(U);z=g.evaluate(SHAKE);print('흔들림별 [뒤집힘%, 계단 놓침%]',z);t(all(v[1]<=1 for k,v in z.items() if k!='8m/0.95'),f'튄 위치에 계단 놓침 {z}')
    b.close()
print(eng,sys.argv[1],'통과',ok,'실패',len(bad),*bad[:14],sep='\n ' if bad else ' ')
