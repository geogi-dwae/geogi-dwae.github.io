"""받은 지도에서 장소마다 화면에 쓸 작은 파일(자료/지도/화면/<장소>.json)을 만든다.
주차장(없으면 정류장, 큰길)에서 장소 지점까지 길을 두 번 찾는다: 계단을 지나는 가장 짧은 길, 계단을 뺀 가장 짧은 길. 지도에 안 적힌 계단과 턱은 알 수 없다."""
import json,math,heapq,sys
from pathlib import Path
H=Path(__file__).resolve().parent;O=H/'자료/지도';OUT=O/'화면';OUT.mkdir(exist_ok=True)
PICK=json.load(open(O/'고른위치.json',encoding='utf8'));EL=json.load(open(O/'고도.json',encoding='utf8')) if (O/'고도.json').exists() else {}
CAR={'motorway','trunk','motorway_link','trunk_link','construction','proposed','raceway','bridleway','corridor'};BIG={'primary','secondary','tertiary','primary_link','secondary_link','tertiary_link'}
ROAD=BIG|{'residential','unclassified','service','living_street'};SW={'both','left','right','yes'}  # 찻길. 인도 표시가 있으면 찻길로 세지 않는다
BADNAME=('막힌','무빙웨이','폐쇄','공사')  # 이름에 이런 말이 있으면 쓰지 않는다
GOAL={'에버랜드':('entrance','정문'),'만천하스카이워크':('매표소','매표소'),'경주월드':('매표소','경주월드 매표소'),'강릉 오죽헌':('매표소','오죽헌 매표소'),'창덕궁과 후원':('','돈화문'),'전주한옥마을':('경기전 동문매표소','경기전 동문 매표소'),'안동 하회마을':('Samsindang Tree','삼신당 느티나무'),'수원 화성':('','장안문'),'경주 대릉원':('','황남대총'),'강릉 안목해변':('','안목해수욕장'),'서울숲':('','서울숲 방문자센터'),'경주 황리단길':('','황리단길(포석로)')}
FROM={'안동 하회마을':'하회마을'}  # 걷기 시작하는 곳이 정해진 장소: 마을 안쪽은 정류장부터 걷는다
OTHER=('하동 십리벚꽃길','국립어린이과학관')  # 지도에서 잡은 자리가 그 장소가 아니라 근처의 다른 곳  # 장소 한가운데 대신 도착점으로 삼을 곳
PAVED={'asphalt','paved','concrete','paving_stones','sett','concrete:plates','bricks','brick','metal','wood','cobblestone','cobblestone:flattened','tartan','unhewn_cobblestone','tiles','stone','rubber','urethane','stone_plates','Braille_blocks'}
def simp(p,e):
    if len(p)<3:return p
    (x0,y0),(x1,y1)=p[0],p[-1];L=math.hypot(x1-x0,y1-y0);m,k=0,0
    for i in range(1,len(p)-1):
        d=abs((x1-x0)*(y0-p[i][1])-(x0-p[i][0])*(y1-y0))/L if L else math.dist(p[0],p[i])
        if d>m:m,k=d,i
    return simp(p[:k+1],e)[:-1]+simp(p[k:],e) if m>e else [p[0],p[-1]]
def clip(p,R):  # 원 밖으로 나간 선은 나누어 자른다
    o,c=[],[]
    for a in p:
        if math.hypot(*a)<=R:c.append(a)
        else:
            if c:c.append(a);o.append(c);c=[]
    if c:o.append(c)
    return [x for x in o if len(x)>1]
NEXT=[]  # 지도에서 주차장이 바로 앞에 붙어 있는 장소
def one(n):
    if n in OTHER:(OUT/(n.replace(' ','-')+'.json')).unlink(missing_ok=True);return print(n,'그 장소의 자리가 지도에 없어 쓰지 않음')
    la,lo,rad=PICK[n];d=json.load(open(O/(n.replace(' ','-')+'.json'),encoding='utf8'))['elements'];kx=111320*math.cos(math.radians(la))
    xy=lambda g:((g['lon']-lo)*kx,(g['lat']-la)*110950)
    ways=[(e['tags'],[xy(g) for g in e['geometry'] if g],e) for e in d if e['type']=='way' and e.get('geometry')]
    pts=[(e['tags'],xy(e)) for e in d if e['type']=='node' and 'tags' in e]
    # 도착점: 매표소나 정문이 지도에 있으면 그곳
    tx,ty,tn=0,0,''
    if n in GOAL and GOAL[n][0]:
        k,tn=GOAL[n];c=[]
        for e in d:
            t=e.get('tags',{});g=e if e['type']=='node' else (e.get('geometry') or [None])[0]
            if g and (t.get('entrance')=='main' and not t.get('name') if k=='entrance' else t.get('name','').replace(' ','').endswith(k.replace(' ',''))):c.append(xy(g))
        if c:tx,ty=min(c,key=lambda a:math.hypot(*a))
        else:tn=''
    elif n in GOAL:tn=GOAL[n][1]
    def inside(q,p):
        o=False
        for (a,b),(c,e) in zip(p,p[1:]+p[:1]):
            if (b>q[1])!=(e>q[1]) and q[0]<(c-a)*(q[1]-b)/(e-b)+a:o=not o
        return o
    def seg(q,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1];L=dx*dx+dy*dy;k=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/L)) if L else 0;return math.hypot(q[0]-a[0]-k*dx,q[1]-a[1]-k*dy)
    todo=lambda q,p:0 if inside(q,p) else min(seg(q,a,b) for a,b in zip(p,p[1:]))  # 넓은 곳까지 남은 거리
    hb=[(p,t.get('name','')) for t,p,e in ways if 'building' in t and len(p)>3 and inside((tx,ty),p)][:1];home=[p for p,_ in hb];hn=hb[0][1] if hb else ''
    if not home and n not in GOAL:  # 같은 이름의 건물이 가까이 있으면 그 건물 앞까지. 띄어쓰기는 보지 않는다
        same=[(math.dist((tx,ty),(sum(x for x,_ in p)/len(p),sum(y for _,y in p)/len(p))),p) for t,p,e in ways if 'building' in t and len(p)>3 and t.get('name','').replace(' ','')==n.replace(' ','')]
        if same and min(same)[0]<120:p=min(same)[1];home=[p];hn=n;tx,ty=sum(x for x,_ in p)/len(p),sum(y for _,y in p)/len(p)
    info={}  # 길 조각마다 지도에 적힌 경사와 휠체어 표시
    curb={e['id']:e['tags'].get('kerb','') for e in d if e['type']=='node' and (e.get('tags',{}).get('barrier')=='kerb' or 'kerb' in e.get('tags',{}))}
    def slope(t):
        m=__import__('re').match(r'^-?(\d+(?:\.\d+)?)\s*(°|%)?$',t.get('incline','').strip());return f'{m[1]}{m[2] or "%"}' if m else ''
    # 길 그물
    E={};pos={}
    for t,p,e in ways:
        h=t.get('highway')
        if not h or h in CAR or t.get('foot')=='no' or t.get('access') in('private','no') and t.get('foot') not in('yes','designated') or t.get('area')=='yes' or any(b in t.get('name','') for b in BADNAME) or t.get('conveying'):continue
        st=h=='steps'
        if not st and t.get('wheelchair')=='no':continue  # 휠체어가 못 다닌다고 적힌 길은 유모차도 지나지 않는다
        sf=t.get('surface','');car=h in ROAD and not any(t.get(k) in SW for k in('sidewalk','sidewalk:both','sidewalk:left','sidewalk:right'))
        s=('p' if sf in PAVED else 'u' if sf else 'q');s=s.upper() if car else s  # 지도에 적힌 바닥만 믿는다. q는 안 적힘, 대문자는 찻길
        ids=e['nodes'] if len(e.get('nodes',[]))==len(p) else [(round(x,1),round(y,1)) for x,y in p]
        for i in range(len(ids)):pos[ids[i]]=p[i]
        for i in range(len(ids)-1):
            info[ids[i],ids[i+1]]=info[ids[i+1],ids[i]]=(slope(t),t.get('wheelchair',''));L=math.dist(p[i],p[i+1]);w=L*(1.6 if h in BIG and car else 1.25 if car else 1)
            for a,b in((ids[i],ids[i+1]),(ids[i+1],ids[i])):E.setdefault(a,[]).append((b,L,w,st,s))
    if not E:return print(n,'길 없음')
    def dij(src,nostep):
        D={src:0};B={};q=[(0,0,src)];c=0
        while q:
            w,_,a=heapq.heappop(q)
            if w>D[a]:continue
            for b,L,ww,st,s in E[a]:
                if st and nostep:continue
                v=w+ww
                if v<D.get(b,1e9):D[b]=v;B[b]=(a,L,st,s);c+=1;heapq.heappush(q,(v,c,b))
        return D,B
    # 가장 큰 그물 위의 도착점
    near=lambda p,S:min(S,key=lambda k:math.dist(pos[k],p))
    left=set(E);best=set()
    while left:
        a=next(iter(left));c=set(dij(a,False)[0]);left-=c
        if len(c)>len(best):best=c
    goal=min(best,key=lambda k:todo(pos[k],home[0])) if home else near((tx,ty),best)
    if home:m=todo(pos[goal],home[0]);goal=min((k for k in best if todo(pos[k],home[0])<m+6),key=lambda k:math.dist(pos[k],(tx,ty)))
    off=todo(pos[goal],home[0]) if home else math.dist(pos[goal],(tx,ty))
    if off>60 or home and math.dist(pos[goal],(tx,ty))>100:(OUT/(n.replace(' ','-')+'.json')).unlink(missing_ok=True);return print(n,'지도 길이 장소에서',round(off),'m 떨어져 끝나거나 건물 안쪽이 너무 깊어 쓰지 않음')
    D1,B1=dij(goal,False);D2,B2=dij(goal,True)
    cand=[]
    for t,p,e in ways:
        if t.get('amenity')=='parking' and t.get('access') not in('private','no','employees'):cand.append(('주차장','' if '장애인' in t.get('name','') else t.get('name',''),p))
    for t,p in pts:
        if t.get('amenity')=='parking' and t.get('access') not in('private','no'):cand.append(('주차장',t.get('name',''),[p]))
        if t.get('highway')=='bus_stop':cand.append(('버스 정류장',t.get('name',''),[p]))
        if t.get('railway')=='subway_entrance' and t.get('wheelchair')!='no':cand.append(('지하철 출구',t.get('description:ko','').replace('번출구','번 출구') or ((t.get('ref','')+'번 출구') if t.get('ref') else ''),[p]))
    if n in FROM:cand=[c for c in cand if c[1]==FROM[n]]
    def ends(lo):
        r=[]
        for k,m,p in cand:
            c=(sum(x for x,_ in p)/len(p),sum(y for _,y in p)/len(p));ds=(lambda q:todo(q,p)) if len(p)>3 else (lambda q:math.dist(q,c))
            ok=[a for a in best if ds(pos[a])<=(3 if len(p)>3 else 25) and a in D1]
            if not ok:
                if len(p)<4:continue
                ok=[a for a in best if ds(pos[a])<=25 and a in D1]
                if not ok:continue
            s=min(ok,key=lambda a:math.dist(pos[a],c));w=D1[s]
            if lo<=w<900:r.append((w+(0 if k=='주차장' else 150),k,m,s))
        return sorted(r,key=lambda a:a[0])
    c=ends(60) or ends(40)  # 가장 가까운 곳부터. 바로 옆(60m 안)은 길이라 할 것이 없어 다음 곳을 쓰고 글로 알린다
    c=[x for x in c if x[3] in D2] or c  # 계단 없이 이어지는 출발점이 있으면 그곳부터
    if c:_,kind,name,src=c[0]
    else:(OUT/(n.replace(' ','-')+'.json')).unlink(missing_ok=True);return print(n,'이어진 주차장이나 정류장이 지도에 없어 쓰지 않음')
    side=[k for k,m,p in cand if k=='주차장' and n not in FROM and (todo(pos[goal],p) if len(p)>3 else math.dist(pos[goal],p[0]))<=20]
    if side and src in D2:  # 계단으로만 이어지면 높이가 다른 곳이므로 그대로 그린다
        NEXT.append(n);(OUT/(n.replace(' ','-')+'.json')).unlink(missing_ok=True);return print(n,'주차장이 바로 앞이라 길을 그리지 않음')
    gap=lambda p:todo(pos[goal],p) if len(p)>3 else math.dist(pos[goal],p[0]);me=gap(next(p for k,m,p in cand if k==kind and m==name and (todo(pos[src],p) if len(p)>3 else math.dist(pos[src],p[0]))<26))
    nr=sorted((gap(p),k,m) for k,m,p in cand if gap(p)<me*.6);nr=[[k,m,round(g)] for i,(g,k,m) in enumerate(nr) if k not in [x[1] for x in nr[:i]] and k!='지하철 출구']
    def path(B):
        a=src;o=[(a,None,None,0)]
        while a!=goal:b,L,st,s=B[a];o.append((b,st,s,L));a=b
        return o
    A=path(B1);F=path(B2) if src in D2 else None;ln=lambda P:sum(x[3] for x in P);main=F or A
    if ln(A)<30:return print(n,'길이 너무 짧음')
    q=[pos[x[0]] for x in main];cx=(min(x for x,_ in q)+max(x for x,_ in q)+0)/2;cy=(min(y for _,y in q)+max(y for _,y in q))/2
    R=max(130,min(rad*.98,max(math.dist((cx,cy),x) for x in q)+55));mv=lambda p:[(x-cx,y-cy) for x,y in p];I=lambda p:[c for x,y in p for c in(round(x*2),round(y*2))]
    out=dict(R=round(R),t=[round(-cx),round(-cy)],k=kind,n=name.replace('.','·'),b=[],w=[],f=[],r=[],s=[],off=round(off),g=tn or (hn+' 앞' if hn else n+' 앞' if home else ''),p=[round(((pos[goal][0] if home else tx)-cx)*2),round(((pos[goal][1] if home else ty)-cy)*2)])
    for t,p,e in ways:
        p=mv(p);ins=any(math.hypot(*a)<R for a in p)
        if not ins:continue
        if 'building' in t:
            if all(math.hypot(*a)<R*.97 for a in p):
                try:h=float(t.get('height','').split()[0])
                except Exception:
                    try:h=float(t['building:levels'])*3.2
                    except Exception:h=4.5
                area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:])))/2
                out['b'].append((-area,[round(min(h,60)*2)]+I(simp(p[:-1],1.2))))
        elif t.get('natural')=='water' or t.get('waterway') in('riverbank',):out['w'].append(I(simp(p,1.5)))
        elif 'waterway' in t:out['r'].append(['w',{'river':14,'canal':8}.get(t['waterway'],3)]+I(simp(p,1.5)))
        elif t.get('natural') in('wood',) or t.get('landuse')=='forest':out['f'].append(['t']+I(simp(p,3)))
        elif t.get('natural') in('beach','sand'):out['f'].append(['s']+I(simp(p,2)))
        elif t.get('leisure') in('park','garden') or t.get('landuse')=='grass':out['f'].append(['g']+I(simp(p,2)))
        elif 'highway' in t:
            h=t['highway']
            if h in('construction','proposed','corridor'):continue
            for c in clip(p,R):
                if h=='steps':out['s'].append(I(simp(c,1)))
                else:out['r'].append(['b' if h in BIG|CAR else 'r' if h in('residential','service','unclassified','living_street') else 'd' if t.get('surface') and t['surface'] not in PAVED else 'p',{'primary':16,'trunk':18,'motorway':20,'secondary':13,'tertiary':10}.get(h,6 if h in('residential','unclassified') else 5 if h=='service' else 3)]+I(simp(c,1.2)))
    for e in d:  # 물: 여러 조각으로 된 것
        if e['type']=='relation' and e.get('tags',{}).get('natural')=='water':
            ring=[]
            seg=[[xy(g) for g in m['geometry'] if g] for m in e['members'] if m.get('geometry') and m.get('role')!='inner']
            while seg:
                c=seg.pop(0);go=True
                while go and math.dist(c[0],c[-1])>1:
                    go=False
                    for i,s in enumerate(seg):
                        if math.dist(c[-1],s[0])<1:c+=s[1:]
                        elif math.dist(c[-1],s[-1])<1:c+=s[::-1][1:]
                        else:continue
                        seg.pop(i);go=True;break
                ring.append(c)
            for c in ring:
                if len(c)>3 and any(math.hypot(x-cx,y-cy)<R*1.6 for x,y in c) and math.dist(c[0],c[-1])<30:out['w'].append(I(simp(mv(c),2)))
    out['b']=[b for _,b in sorted(out['b'],key=lambda a:a[0])[:320]]
    def enc(P):  # 바닥 종류가 바뀌는 곳에서 나눈다
        o=[];cur=None
        for (a,_,_,_),(b,st,s,L) in zip(P,P[1:]):
            k='t' if st else s
            if cur is None or cur[0]!=k:cur=[k,[pos[a]]];o.append(cur)
            cur[1].append(pos[b])
        return [[k]+I(simp(mv(p),.8)) for k,p in o]
    out['m']=enc(main)
    if F and any(x[1] for x in A):out['a']=enc(A)
    e=EL.get(n);cl=None
    if e:
        r,N,v=e['r'],e['n'],e['v'];v=[x if x is not None else 0 for x in v]
        def z(x,y):
            u=max(0,min(N-1.001,(x/r+1)/2*(N-1)));w=max(0,min(N-1.001,(1-y/r)/2*(N-1)));i,j=int(u),int(w);u-=i;w-=j;g=lambda a,b:v[b*N+a];return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-w)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*w
        M=17;gr=[[z(cx+R*1.02*(2*i/(M-1)-1),cy+R*1.02*(1-2*j/(M-1))) for i in range(M)] for j in range(M)]
        for _ in range(2):gr=[[sum(gr[b][a] for b in range(max(0,j-1),min(M,j+2)) for a in range(max(0,i-1),min(M,i+2)))/((min(M,j+2)-max(0,j-1))*(min(M,i+2)-max(0,i-1))) for i in range(M)] for j in range(M)]
        lo_=min(map(min,gr));out['z']=[round((c-lo_)*2) for q in gr for c in q];zz=[z(*pos[x[0]]) for x in main];cl=round(zz[-1]-zz[0])
    sf={k:round(sum(x[3] for x in main[1:] if x[2].lower()==k and not x[1])) for k in 'puq'};sf['car']=round(sum(x[3] for x in main[1:] if x[2].isupper() and not x[1]))
    inc={};wh=0;kb=[];go=0;qs=[]
    for (a,_,_,_),(b,st,s,L) in zip(main,main[1:]):
        v,w=info[a,b];go+=L
        if v and not st:
            if qs and qs[-1][0]==v and qs[-1][2]>go-L-1:qs[-1][2]=go
            else:qs.append([v,go-L,go])
        if v and not st:inc.setdefault(v,[0,b]);inc[v][0]+=L
        if w=='limited':wh+=L
        if curb.get(b,'flush') not in('flush','lowered','no'):kb.append(b)
    dg=lambda v:float(v[:-1])*(1 if v[-1]=='°' else .57)
    inc=sorted(([v,round(L),b] for v,(L,b) in inc.items() if dg(v)>=3 and L>=5),key=lambda a:-dg(a[0]))
    out['x']=[[f'경사 {v}',*I(mv([pos[b]]))] for v,L,b in inc[:1]]+[['턱',*I(mv([pos[b]]))] for b in kb[:2]]
    out['q']=[[v,round(a),round(b)] for v,a,b in qs if dg(v)>=3 and b-a>=5]
    lift=[t.get('name') or '' for t,p in [(t,p) for t,p in pts if t.get('highway')=='elevator' or '오르미' in t.get('name','')] if math.dist(p,pos[goal])<200]
    ns=lambda P:sum(1 for a,b in zip(P,P[1:]) if b[1] and not a[1])
    out['i']=dict(len=round(ln(main)),free=bool(F),short=round(ln(A)),st=ns(A),all=len(out['s']),sf=sf,up=cl,inc=[[v,L] for v,L,_ in inc],kb=len(kb),near=nr,deg=round(dg(inc[0][0]),1) if inc else 0,stp=sum(L for v,L,_ in inc if dg(v)>4.8),stm=round(sum(x[3] for x in main[1:] if x[1])),lim=round(wh),el=(max(lift,key=len) or '승강기') if lift else '')
    (OUT/(n.replace(' ','-')+'.json')).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print(n,out['k'],name,out['i'],'R',round(R),'건물',len(out['b']),'벗어남',round(off),'KB',round((OUT/(n.replace(' ','-')+'.json')).stat().st_size/1024));return out
if len(sys.argv)<2:[f.unlink() for f in OUT.glob('*.json')]  # 지난번 결과가 남지 않게 비우고 시작한다
for n in PICK:
    if (O/(n.replace(' ','-')+'.json')).exists() and (len(sys.argv)<2 or n in sys.argv[1:]):one(n)

if len(sys.argv)<2:(O/'바로앞.json').write_text(json.dumps(NEXT,ensure_ascii=False),encoding='utf8')
