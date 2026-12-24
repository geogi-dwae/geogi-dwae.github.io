"""실제 지도 화면 시험: 지도가 있는 곳 전부. 길이와 계단은 원본 지도에서 따로 다시 재어 견준다. 실행: python 지도시험.py 조각/전체 [chromium|webkit]"""
import sys,json,os,math,urllib.parse
import numpy as np
from pathlib import Path
from playwright.sync_api import sync_playwright
import 시험준비
i,n=map(int,sys.argv[1].split('/'));eng=sys.argv[2] if len(sys.argv)>2 else 'chromium';H=Path(__file__).parent
P=[p for p in json.load(open(H/'자료/places.json',encoding='utf8')) if (H/'자료/지도/화면'/(p['n'].replace(' ','-')+'.json')).exists()][i::n];U=os.environ.get("TEST_URL") or "http://localhost:8852/";bad=[];ok=0
PICK=json.load(open(H/'자료/지도/고른위치.json',encoding='utf8'))
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
for q in [q for q in P if not (H/'자료/지도'/(q['n'].replace(' ','-')+'.json')).exists()]:bad.append(q['n']+' 원본 지도 없음(검산 못 함)');P.remove(q)
for q in list(P):  # 자료 검산: 길의 모든 점이 원본 지도의 길 위에 있고, 계단을 피했다고 한 길은 계단을 따라가지 않는다
    N=q['n'];s=N.replace(' ','-')+'.json';D=json.load(open(H/'자료/지도/화면'/s,encoding='utf8'));la,lo,_=PICK[N];kx=111320*math.cos(math.radians(la));ways=[(e['tags']['highway'],[((g['lon']-lo)*kx+D['t'][0],(g['lat']-la)*110950+D['t'][1]) for g in e['geometry'] if g]) for e in json.load(open(H/'자료/지도'/s,encoding='utf8'))['elements'] if e['type']=='way' and 'highway' in e.get('tags',{})]
    L=0;far=0;onstep=0
    SG={v:np.array([(*x,*y) for h,w in ways if (h=='steps')==v for x,y in zip(w,w[1:])]).reshape(-1,4) for v in(False,True)}
    def near(c,v):
        S=SG[v]
        if not len(S):return 9e9
        a=S[:,:2];d=S[:,2:]-a;l=(d*d).sum(1);l[l==0]=1;k=np.clip(((c-a)*d).sum(1)/l,0,1)[:,None];return float(np.sqrt((((c-a)-k*d)**2).sum(1)).min())
    for m in D['m']:
        p=[(m[k]/2,m[k+1]/2) for k in range(1,len(m),2)];L+=sum(math.dist(a,b) for a,b in zip(p,p[1:]))
        for a,b in zip(p,p[1:]):
            c=np.array([(a[0]+b[0])/2,(a[1]+b[1])/2]);w,st=near(c,False),near(c,True);far=max(far,min(w,st));onstep+=m[0]!='t' and w>2 and st<1
    t(abs(L-D['i']['len'])<max(6,D['i']['len']*.03),f"{N} 길이 {L:.0f} {D['i']['len']}");t(far<3,f'{N} 길에서 벗어남 {far:.1f}');t(not onstep,f'{N} 계단 위를 지남');t(D['i']['free']==(not any(m[0]=='t' for m in D['m'])),N+' 계단 표시')
    SF={'p':[],'u':[],'q':[],'car':[]}
    for e in json.load(open(H/'자료/지도'/s,encoding='utf8'))['elements']:
        T=e.get('tags',{})
        if e['type']!='way' or 'highway' not in T or T['highway']=='steps':continue
        w=[((g['lon']-lo)*kx+D['t'][0],(g['lat']-la)*110950+D['t'][1]) for g in e['geometry'] if g];S='surface' in T
        for x,y in zip(w,w[1:]):SF['p' if S else 'q'].append((*x,*y))
    for m in D['m']:  # 포장이라 한 곳은 원본에 바닥이 적힌 길 위여야 한다
        if m[0].lower()!='p':continue
        SG[True]=np.array(SF['p']).reshape(-1,4);p=[(m[k]/2,m[k+1]/2) for k in range(1,len(m),2)];t(all(near(np.array([(a[0]+b[0])/2,(a[1]+b[1])/2]),True)<2.5 for a,b in zip(p,p[1:]) if math.dist(a,b)>6),N+' 적히지 않은 포장')
    for v,L_ in D['i']['inc']:t(any(T.get('incline','').lstrip('-').startswith(v.rstrip('°%')) for T in (e.get('tags',{}) for e in json.load(open(H/'자료/지도'/s,encoding='utf8'))['elements'])),N+' 경사 값')
    t(D['off']<=60,N+' 장소에서 너무 멂');t(D['i']['short']<=D['i']['len']*1.35 or not D['i']['free'],f"{N} 짧은 길 {D['i']}")
print('자료 검산',ok,'통과',bad,flush=True)
if eng=='자료':sys.exit()
HIT="""()=>{const m=road3d.map,r=m.rects(),o=[],c=document.querySelector('.stage canvas').getBoundingClientRect();r.forEach((a,i)=>{if(a.x<0||a.x+a.w>innerWidth||a.y<0||a.y+a.h>c.height-m.foot+2)o.push('잘림 '+a.t);r.slice(i+1).forEach(b=>{if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h)o.push('겹침 '+a.t+'/'+b.t)})});const p=m.ride.position;return[o,r.map(a=>a.t),[p.x,p.y,p.z],road3d.r.info.render.calls,road3d.r.info.render.triangles,m.STOP,m.len,m.at(m.STOP)]}"""
mc=mt=0
with sync_playwright() as p:
    b=getattr(p,eng).launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if eng=='chromium' else []);g=b.new_page(viewport={'width':375,'height':760});g.set_default_timeout(20000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)))
    todo=list(enumerate(P));died=0
    while todo:
        k,q=todo.pop(0)
        N=q['n'];g.set_viewport_size({'width':375,'height':(760,600)[k//2%2]});g.goto('about:blank');g.goto(U+'p/'+urllib.parse.quote(N.replace(' ','-'))+'/#'+'sw'[k%2]);g.wait_for_selector('.on')
        try:
            g.click('[data-m=m]');g.wait_for_function('road3d.map');g.wait_for_timeout(500);o,L,a,*_=g.evaluate(HIT);t(not o,f'{N} 시작 {o}');t(any('출발' in x for x in L),N+' 출발 이름표')
            g.click('#push');g.wait_for_function("/처음부터/.test(document.querySelector('#push').textContent)");g.wait_for_timeout(500);o,L,z,c,tr,S,ln,e=g.evaluate(HIT);mc=max(mc,c);mt=max(mt,tr);t(not o,f'{N} 끝 {o}');t(all(v==v for v in z),N+' 빈 값');t(math.dist((z[0],z[2]),(e['x'],e['z']))<.05,N+' 끝까지 못 감');g.wait_for_timeout(2600);o,L,*_=g.evaluate(HIT);t(not o,f'{N} 도착 뒤 {o}');t((json.load(open(H/'자료/지도/화면'/(N.replace(' ','-')+'.json'),encoding='utf8'))['g'] or N) in L,N+' 도착 이름표 '+str(L));t(g.evaluate("(()=>{const m=road3d.map,r=m.ride.position,q=m.goal.position,f=m.ride.rotation.y,d=Math.hypot(q.x-r.x,q.z-r.z);return !m.free||((q.x-r.x)*-Math.sin(f)+(q.z-r.z)*-Math.cos(f))/d>.8&&d>1.3})()"),N+' 장소를 등지거나 뚫음');t(('지나야' in g.inner_text('#hint'))==(not g.evaluate('road3d.map.free')),N+' 안내 '+g.inner_text('#hint'));t(g.locator('.osm:visible').count()==1,N+' 지도 출처')
            g.click('[data-m=r]');g.wait_for_timeout(100);t(g.evaluate('!road3d.map') and g.locator('.steps button:visible').count()>1,N+' 기록으로 돌아오기')
        except Exception as x:
            if 'crashed' in str(x) and died<6:died+=1;todo.insert(0,(k,q));g=b.new_page(viewport={'width':375,'height':760});g.set_default_timeout(20000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)));continue
            bad.append(N+' '+str(x)[:120])
    b.close()
print(eng,sys.argv[1],'곳',len(P),'통과',ok,'실패',len(bad),'그리기',mc,'삼각형',mt,'화면이 죽어 다시 한 곳',died);print('\n'.join(bad[:30]))
