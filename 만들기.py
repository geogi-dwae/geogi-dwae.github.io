"""자료/places.json → docs/ (첫 화면 + 장소 58쪽). 실행: python 만들기.py  (필요: pip install fonttools)"""
import json,html,shutil,os,urllib.parse
from pathlib import Path
H=Path(__file__).resolve().parent;P=json.load(open(H/'자료/places.json',encoding='utf8'));S=Path(os.environ.get('OUT') or H/'docs')
E=html.escape;BASE=os.environ.get('SITE_URL','').rstrip('/')  # 배포 주소를 정하면 공유 그림과 대표 주소를 넣는다
WEEK='2026년 12월 20일';WD=WEEK[6:];Q='https://www.genrank.com/ko-kr/q/attractions-families-ko'
COS='https://access.visitkorea.or.kr/cos/detail.do?cotId='
# ChatGPT가 출처로 단 관광공사 안내 세 건. 원문을 열어 확인한 내용만 적는다
CITED=[('한국민속촌','f8dc2edb-615e-4dbc-ae1e-cdbcd7591187','문턱 있는 옛집에 경사로를 놓아 유모차나 휠체어로 드나들 수 있지만, 계단이 남은 구간과 경사가 심한 구간이 있다고 적혀 있습니다.'),
('서울대공원','362886c2-507a-4542-8601-c9a3c19597ef','안전요원이 유모차를 스카이리프트 앞자리에 실어 준다고 적혀 있습니다.'),
('에코랜드 테마파크','da5a2297-3088-49fb-a4cf-f0a20965cdc2','유모차로 다닐 수 있고, 호수 위 데크에 계단이 몇 개 있지만 큰 불편은 없다고 적혀 있습니다.')]
slug=lambda n:n.replace(' ','-');url=lambda n:urllib.parse.quote(slug(n));api=lambda p:p['c'].startswith('api');API='https://www.data.go.kr/data/15101897/openapi.do';READ='{}년 {}월 {}일'.format(*map(int,json.load(open(H/'자료/관광공사.json',encoding='utf8'))['받은날'].split('-')));pid=lambda p:p['c'][:8] or slug(p['n'])
GROUP=dict(ok='a',mostly='b',dirt='b',slope='b',steps='b',part='c',none='c',door='d',nodata='d')
GN=[('a','안쪽까지 다닐 수 있다고 적힌 곳'),('b','안쪽에 조심할 길이 적힌 곳'),('c','입구까지만, 또는 안쪽은 일부만 적힌 곳'),('d','입구까지 가는 길도 모르는 곳')]
SHORT=dict(ok='안쪽 길도 다니기 좋다고 적힘',mostly='안쪽 길은 대체로 좋고 조심할 곳이 있음',dirt='안쪽에 흙길',slope='안쪽에 경사진 길',steps='안쪽에 계단',part='안쪽 길은 일부만 적힘',none='안쪽은 전화로 확인',door='입구까지 가는 길 기록 없음',nodata='관광공사 자료 없음')
HEAD=dict(ok='안쪽 길도 다니기 좋다고 적혀 있습니다',mostly='대체로 다닐 만하고, 조심할 곳이 있습니다',dirt='안쪽에 흙길이 있습니다',slope='안쪽에 경사진 길이 있습니다',steps='안쪽에 계단이 있습니다',part='안쪽 길은 일부만 적혀 있어, 전화로 확인해야 합니다',none='입구까지는 길 기록이 있고, 안쪽은 전화로 확인해야 합니다',door='입구까지 가는 길부터 전화로 확인해야 합니다',nodata='관광공사 자료에 없어, 전화로 확인해야 합니다')
CAN=('한림공원','아쿠아플라넷 제주')  # ‘유모차 이동 가능’이라고만 적힌 곳
HEAD1={**{n:'유모차로 다닐 수 있다고 적혀 있습니다' for n in CAN},'원대리 자작나무숲':'산림 도로를 한 시간쯤 걷고, 나무계단도 있습니다','한국민속촌':'대체로 다닐 만하지만, ChatGPT가 말하지 않은 계단과 급경사가 있습니다','전주한옥마을':'대체로 다니기 좋고, 오목대에는 계단이 있습니다','동궁과 월지':'전각 둘레는 평탄하고, 바깥 길은 휠체어로 어렵습니다','남이섬':'단단한 흙길이라 다니기 어렵지 않은 편입니다','에코랜드 테마파크':'유모차로 다닐 수 있고, 계단이 몇 개 있습니다'}
road=lambda p,w:p['w'][0] if w=='w' and 'w' in p else p['road']
txt=lambda p,w:p['w'][1] if w=='w' and 'w' in p else p['txt']
src=lambda p,w:p['w'][2:] if w=='w' and 'w' in p else [p['src'],p['day']]
def head(p,w='s'):
    if road(p,w)=='door' and p['st'][0]=='x':return '입구까지 가는 길이 ‘없음’으로 표시돼, 전화로 확인해야 합니다'
    if p['n']=='동궁과 월지' and w=='s':return '전각 둘레는 평탄하고, 바깥 길에는 경사가 있습니다'
    return HEAD[road(p,w)] if w=='w' and 'w' in p else HEAD1.get(p['n'],HEAD[p['road']])
# 그림: c·z 기록이 끝나는 곳, r 흙길, f 일부 구간에 있다고 적힌 계단(t)·경사(u), m 길에서 만나는 작은 계단, e 멈추는 곳, l 이름표
SHAPE={}  # 끝에 세우는 상징 모양(scene.js의 PLACE). 실제 건물 모양이 아니다
for k,v in dict(hanok='한국민속촌 북촌한옥마을 창덕궁과후원 전주한옥마을 제주민속촌 강릉오죽헌 안동하회마을 수원화성 경주황리단길 동궁과월지',birch='원대리자작나무숲',forest='비자림 하동십리벚꽃길 거창항노화힐링랜드 뿌리공원 서울숲 제주김녕미로공원',park='에버랜드 경주월드 대전오월드 에코랜드테마파크',museum='키자니아서울 국립경주박물관 국립민속박물관 키덜트뮤지엄 경기도어린이박물관',dome='국립과천과학관 국립어린이과학관',aqua='아쿠아플라넷제주 아쿠아플라넷일산',beach='울진망양해변 을왕리해수욕장 강릉안목해변 쏠비치삼척',rock='고수동굴 밀양얼음골',tower='만천하스카이워크 남산케이블카',cheom='경주첨성대',peaks='도담삼봉',crater='성산일출봉',stream='한탄강물윗길',zoo='서울대공원 아침고요가족동물원',mound='경주대릉원',farm='알파카월드 안성팜랜드 파주타조마을 용인농촌테마파크',pool='캐리비안베이 산방산탄산온천 율암온천 파라다이스스파도고',garden='한림공원 서울식물원 세미원 양평두물머리 남이섬').items():
    for n in v.split():SHAPE[n]=k
OPEN='북촌한옥마을 경주황리단길 전주한옥마을 하동십리벚꽃길 안동하회마을 을왕리해수욕장 강릉안목해변 울진망양해변 도담삼봉'.split()  # 문 대신 낮은 푯말을 세우는 곳
def spec(p,w):k=p['n'].replace(' ','');return dict(spec_(p,w),p=dict(남산케이블카='cable',에코랜드테마파크='train',수원화성='fort').get(k,SHAPE[k]),**({'o':1} if k in OPEN else {}))
def spec_(p,w):
    k,n=road(p,w),p['n']
    if n=='비자림':return dict(r=[56,360],e=324,l=[['흙길',250]])
    if n=='한국민속촌':return dict(r=[176,360],f='t',e=324,l=[['흙길',186],['계단, 급경사 구간도 있음',222]])
    if n=='동궁과 월지':return dict(r=[176,360],f='u',e=324,l=[['전각 둘레는 평탄한 흙길',92],['바깥 길은 경사',262]])
    if n=='원대리 자작나무숲':return dict(z=284,f='t',e=262,l=[['산림 도로 1시간',120],['나무계단, 위치 모름',236]])
    if n=='만천하스카이워크':return dict(c=236,e=212,l=[['나선형 오르막, 경사 모름',84],['미조사',246]],s=1,q=1)
    if k=='door' and p['st'][0]=='x':return dict(c=0,e=48,l=[['시설표에 ‘없음’',60]])
    if n=='전주한옥마을':return dict(f='t',e=324,l=[['오목대는 계단',262]])
    if n=='에코랜드 테마파크' and w=='w':return dict(z=250,f='t',e=228,l=[['계단 몇 개, 위치 모름',216]])
    if k=='mostly' and n=='에코랜드 테마파크':return dict(m=250,e=324,l=[['계단 몇 개',240]])
    return dict(none=dict(c=158,e=134,l=[['안쪽은 기록 없음' if api(p) else '안쪽은 미조사',168]]),part=dict(c=236,e=212,l=[['미조사',246]]),door=dict(c=0,e=48,l=[['기록 없음',60]]),nodata=dict(c=0,e=48,l=[['기록 없음',60]]),ok=dict(e=324),mostly=dict(r=[246,290],e=324,l=[['돌길, 흙길',240]]),dirt=dict(r=[222,360],e=324,l=[['단단한 흙길' if n=='남이섬' else '흙길',270]]),slope=dict(f='u',e=324,l=[['일부 구간은 경사',246]]),steps=dict(f='t',e=324,l=[['계단도 있음',270]]))[k]
IN='안쪽까지 계단 없이 {v}로 갈 수 있는지';WAY='주차장에서 입구까지 {v}로 갈 수 있는지'
UNKNOWN=dict(ok='지금 공사나 통제로 막힌 길이 있는지',mostly='지금 공사나 통제로 막힌 길이 있는지',dirt='비가 온 뒤에도 {v}로 다닐 만한지',slope='급한 경사를 피해 {v}로 가는 길이 있는지',steps='계단을 피해 {v}로 가는 길이 있는지',part=IN,none=IN,door=WAY,nodata=WAY)
ASK=dict(ok='요즘 공사나 통제로 막힌 길이 있나요?',mostly='요즘 공사나 통제로 막힌 길이 있나요?',dirt='비가 온 뒤에도 {v}로 다닐 만한가요?',slope='급한 경사를 피해 {v}로 가는 길이 있나요?',steps='계단을 피해 {v}로 가는 길이 있나요?',part='입구에서 안쪽까지 계단 없이 {v}로 갈 수 있나요?',none='입구에서 안쪽까지 계단 없이 {v}로 갈 수 있나요?',door='주차장에서 입구까지 턱이나 계단 없이 {v}로 갈 수 있나요?',nodata='주차장에서 입구까지 턱이나 계단 없이 {v}로 갈 수 있나요?')
HEARD=dict(none=['all','half','stairs'],part=['all','half','stairs'],door=['entry','step'],nodata=['entry','step'],ok=['clear','blocked'],mostly=['clear','blocked'],dirt=['fine','bad'],slope=['detour','nodetour'],steps=['detour','nodetour'])
SAY=dict(all='계단 없이 갈 수 있대요',half='일부만 갈 수 있대요',stairs='계단이 있대요',entry='입구까지 갈 수 있대요',step='턱이나 계단이 있대요',clear='막힌 곳이 없대요',blocked='막힌 길이 있대요',fine='비 온 뒤에도 다닐 만하대요',bad='비 온 뒤에는 어렵대요',detour='피해 가는 길이 있대요',nodetour='피해 가는 길은 없대요')  # app.js의 SAY와 같다
def kind(p,w):  # 물어볼 것의 종류
    return {'한국민속촌':'steps','동궁과 월지':'dirt','전주한옥마을':'steps'}.get(p['n'],road(p,w))
def ask(p,w):
    if p['n']=='전주한옥마을':return f'계단을 피해 {V[w]}로 오목대에 오르는 길이 있나요?'
    if p['n']=='한국민속촌':return f'안내지도에 표시된 구간만 다니면 계단과 급경사를 피해 {V[w]}로 둘러볼 수 있나요?'
    return ASK[kind(p,w)].format(v=V[w])
KEEP={'한국민속촌':'비가 온 뒤에도 흙길을 다닐 만한지','동궁과 월지':'바깥 길의 경사가 얼마나 급한지','원대리 자작나무숲':'산림 도로의 바닥이 어떤지'}  # 답을 하나 들어도 남는 것
def unk(p,w):
    if p['n']=='전주한옥마을':return f'계단을 피해 {V[w]}로 오목대에 오르는 길이 있는지'
    if p['n']=='한국민속촌':return f'안내지도에 표시된 구간만으로 계단과 급경사를 피해 {V[w]}로 둘러볼 수 있는지'
    return UNKNOWN[kind(p,w)].format(v=V[w])
INDOOR={'국립과천과학관','국립어린이과학관','키자니아 서울','아쿠아플라넷 제주','아쿠아플라넷 일산','국립경주박물관','경기도어린이박물관','국립민속박물관','키덜트뮤지엄','파라다이스 스파 도고','남산케이블카'}
STREET={'북촌한옥마을','경주 황리단길','전주한옥마을','하동 십리벚꽃길'}  # 출입문이 없는 거리
V={'s':'유모차','w':'휠체어'}
lift=lambda p:p['n'] in INDOOR or p['st'][2]=='y'
def both(f):return ''.join(f(w) for w in 'sw')
hid=lambda w:' hidden' if w=='w' else ''
KEEPQ={'한국민속촌':'비가 온 뒤에도 흙길을 {v}로 다닐 만한가요?','동궁과 월지':'바깥 길은 경사가 얼마나 급한가요? {v}로 갈 수 있나요?','원대리 자작나무숲':'산림 도로는 바닥이 어떤가요? {v}로 갈 수 있나요?'}
def more(p,w):
    st=p['st'];q=[]
    if not p['c']:return ['안에서 {v}로 못 가는 구간이 있나요?'.format(v=V[w]),'유모차를 빌릴 수 있나요? 수유실도 있나요?' if w=='s' else '장애인 주차 자리와 화장실이 있나요?']
    if road(p,w)=='door':q.append(f'안에서 {V[w]}로 못 가는 구간이 있나요?')
    if st[1]!='y' and p['n'] not in STREET and (p['n'] in INDOOR or st[1]=='x'):q.append(f'출입문에 턱이 있나요? {V[w]}가 지나갈 폭이 되나요?')
    if lift(p) and st[2]=='n':q.append('층을 옮길 때 탈 엘리베이터가 있나요?')
    if p['n'] in KEEPQ:q.insert(0,KEEPQ[p['n']].format(v=V[w]))
    if p['n']=='한림공원' and w=='s':q.append('수유실이 지금 있나요? 관광공사 글마다 다르게 적혀 있어서요.')
    for i,t in(((6,'유모차를 빌릴 수 있나요? 얼마인가요?'),(7,'수유실이나 기저귀 가는 곳이 있나요?')) if w=='s' else ((4,'장애인 주차 자리가 있나요? 입구에서 먼가요?'),(3,'장애인 화장실이 있나요? 어디에 있나요?'),(5,'휠체어를 빌릴 수 있나요? 몇 대인가요?'))):
        if st[i]=='n':q.append(t)
    return q
FAC=dict(s=[('유모차 대여',6,'s'),('수유실',7,'b')],w=[('장애인 주차',4,'p'),('장애인 화장실',3,'t'),('휠체어 대여',5,'w')])
rows=lambda p,w:FAC[w]+([('엘리베이터',2,'')] if lift(p) else [])
CLASH={('한림공원',7):'수유실 기록이 서로 다름',('동궁과 월지',6):'유모차 대여는 지도에만 표시'}  # 관광공사 글끼리 다르거나 한쪽에만 적힌 것
def chips(p):
    if not p['c']:return ''
    return both(lambda w:''.join(f'<li class="{p["st"][i]}" data-w="{w}"{hid(w)}>{CLASH.get((p["n"],i)) or n+" "+dict(y="있음",x="없음",n="기록 없음")[p["st"][i]]}</li>' for n,i,_ in rows(p,w)))
def fac(p):
    say=dict(y='있음',x='시설표에 ‘없음’으로 표시',n='기록 없음')
    o=f'<li><b>입구까지 가는 길</b><span class="{p["st"][0]}">{p["way"] if p["st"][0]=="y" else say[p["st"][0]]}</span></li><li><b>출입문</b><span class="{p["st"][1]}">{(p["door"] if p["door"]!="있음" else "있음(턱 정보 없음)") if p["st"][1]=="y" else say[p["st"][1]]}</span></li>'
    return o+both(lambda w:''.join(f'<li data-w="{w}"{hid(w)}><b>{n}</b><span class="{p["st"][i]}">{say[p["st"][i]]}{", "+E(p["x"][k]) if p["st"][i]=="y" and p["x"].get(k) else ""}</span></li>' for n,i,k in rows(p,w)))+f'<li><b>내부 이동</b><span class="n">{"기록 없음" if api(p) else "시설표에는 미조사"}</span></li>'
def mini(p,w):
    s=spec(p,w);g,y='#0a5c42','#a06f00';X=lambda v:round(2+v*80/360,1);o='';c=s.get('c',s.get('z'));e=c if c is not None else 360
    if e:o+=f'<path d="M2 18H{X(e)}" stroke="{g}" stroke-width="4"/>'
    if 'r' in s:a,b=map(X,s['r']);k=max(1,round((b-a)/8));o+=f'<path d="M{a} 18H{b}" stroke="#fff" stroke-width="6"/><path d="M{a} 18q{(b-a)/k/4:.1f}-7 {(b-a)/k/2:.1f} 0'+f't{(b-a)/k/2:.1f} 0'*(2*k-1)+f'" stroke="{y}" stroke-width="3.5" fill="none"/>'
    if 'm' in s:a=X(s['m']);o+=f'<path d="M{a} 18H84" stroke="#fff" stroke-width="6"/><path d="M{a} 18v-4h4v-4h6" stroke="{y}" stroke-width="3.5" fill="none"/><path d="M{a+10} 10H82" stroke="{g}" stroke-width="4"/>'
    if 'f' in s:o+=f'<path d="{"M60 12v-3h6v-3h6v-3h10" if s["f"]=="t" else "M60 12L82 3"}" stroke="{y}" stroke-width="3" fill="none"/>'
    if c is not None:o+=f'<path d="M{X(c)+(6 if c else 1)} 18H82" stroke="#6d7b74" stroke-width="3" stroke-dasharray="1 7" stroke-linecap="round"/>'
    return f'<svg class="mini" data-w="{w}"{hid(w)} viewBox="0 0 84 26" aria-hidden="true">{o}</svg>'
def short(p,w):
    if road(p,w)=='door' and p['st'][0]=='x':return '입구까지 가는 길이 ‘없음’으로 표시됨'
    if w=='s' and p['n'] in CAN:return '유모차로 다닐 수 있다고 적힘'
    return {'원대리 자작나무숲':'산림 도로 한 시간쯤, 나무계단','한국민속촌':'대체로 다닐 만하고, 계단과 급한 경사가 있음','전주한옥마을':'대체로 좋고, 오목대에 계단이 있음','동궁과 월지':'전각 둘레는 평탄, 바깥 길은 '+('휠체어로 어려움' if w=='w' else '경사가 있음'),'남이섬':'안쪽에 단단한 흙길'}.get(p['n'],SHORT[road(p,w)])
def item(p,pre,i=0):
    ai=', '.join(a for a,_ in p['ai'])+' 추천' if p['ai'] else 'GenRank 순위 10위 안';r=p['r'].replace(' ','')
    return f'<li data-s="{GROUP[road(p,"s")]}" data-v="{GROUP[road(p,"w")]}" data-n="{i}" data-i="{E(pid(p))}" data-k="{E("|".join([p["n"].replace(" ",""),r,p["r"].split()[0]+p["n"].replace(" ",""),p["r"].split()[-1].rstrip("시군구")+p["n"].replace(" ","")]).lower())}"><a href="{pre}{url(p["n"])}/"><b>{E(p["n"])}</b><small>{E(p["r"])}, {E(ai)}</small>'+both(lambda w:f'<small class="st" data-w="{w}"{hid(w)}>{short(p,w)}</small>')+both(lambda w:mini(p,w))+'</a></li>'
def said(p):
    src=f'<small><a href="{Q}" target="_blank" rel="noopener">{WEEK} 답 원문 (GenRank)</a></small>'
    if not p['ai']:return f'{WD} 답에는 나오지 않았고, 최근 4주 답을 모아 매긴 GenRank 순위에서 10위 안에 든 곳입니다.<small><a href="{Q}" target="_blank" rel="noopener">순위 보기 (GenRank)</a></small>'
    o=f'{E(p["ai"][0][0])}: {E(p["ai"][0][1])}.'
    if len(p['ai'])>1:o+=' '+E(', '.join(a for a,_ in p['ai'][1:]))+'도 추천했습니다.'
    return o+src
ai=lambda p:', '.join(a for a,_ in p['ai'])+' 추천' if p['ai'] else 'GenRank 순위 10위 안'
cited=lambda p:next((x for x in CITED if x[0]==p['n']),None)
who2=lambda p:'ChatGPT가 단 출처' if p['n'] in('한국민속촌','에코랜드 테마파크') else '관광공사 기록'  # 옮긴 글이 ChatGPT가 출처로 단 글에 있는 두 곳
def note(p):
    if not p['c']:
        return '이름이 비슷한 망양정해수욕장은 있지만, 같은 곳인지 확인하지 못했습니다.' if p['n']=='울진 망양해변' else '이 이름으로 올라온 무장애 시설 안내가 없습니다.'
    def one(w):
        k=road(p,w);t=E(txt(p,w)) or {'none':'공식 자료에는 입구까지 가는 길과 시설만 적혀 있습니다. 안쪽 길은 적혀 있지 않습니다.' if api(p) else '시설표에는 입구까지 가는 길과 시설만 적혀 있습니다. ‘내부 이동’ 칸은 ‘미조사’⁠입니다.','door':'시설은 일부 적혀 있지만, 입구까지 가는 길은 '+('‘없음’으로만 표시돼 있습니다.' if p['st'][0]=='x' else '적혀 있지 않습니다.')}[k]
        if w=='w':t=t.split(' ChatGPT가 출처로 단 글')[0]
        if w=='s' and '휠체어' in t and '유모차' not in t and '두고 적힌' not in t:t+=' 휠체어를 두고 적힌 말입니다.'
        if p['st'][1]=='x' and k!='door' and p['n'] not in STREET:t+=' 출입문은 시설표에 ‘없음’으로만 표시돼 있어, 턱이 있는지 알 수 없습니다.'
        s,d=src(p,w);return f'<span data-w="{w}"{hid(w)}>{t}<small>{(s+", " if s else "관광공사 시설 안내, ")+(d+"에 씀" if d else "2015년 10월 등록, 2021년 5월 수정" if "제주 여행" in s else p["ed"])}</small></span>'
    c=cited(p);l=f'<a href="{API}" target="_blank" rel="noopener">관광공사 공식 자료 안내</a>' if api(p) else f'<a href="https://access.visitkorea.or.kr/ms/detail.do?cotId={p["c"]}" target="_blank" rel="noopener">시설 안내 원문</a>'
    if c:l+=f'<a href="{COS}{c[1]}" target="_blank" rel="noopener">ChatGPT가 출처로 단 글</a>'
    elif 'w' in p:l+=f'<a data-w="s" href="{COS}{CITED[2][1]}" target="_blank" rel="noopener">제주 여행 안내 원문</a>'
    a,b=one('s'),one('w');same=a.replace(' data-w="s"','')==b.replace(' data-w="w" hidden','')  # 두 쪽 글이 같으면 한 번만
    return (a.replace(' data-w="s"','') if same else a+b)+f'<small>{l}</small>'
unknown=lambda p:both(lambda w:f'<span data-w="{w}"{hid(w)}>{unk(p,w)}{", "+KEEP[p["n"]] if p["n"] in KEEP else ""}</span>')
def ro(w):  # 받침에 맞춘 ‘로/으로’
    k=(ord(w[-1])-0xac00)%28 if '가'<=w[-1]<='힣' else 0;return w+('로' if k in(0,8) else '으로')
MAPS=H/'자료/지도/화면';NEXT=json.load(open(H/'자료/지도/바로앞.json',encoding='utf8'));OSM='<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap 기여자</a>'
def mapd(p):
    f=MAPS/(slug(p['n'])+'.json');return json.load(open(f,encoding='utf8')) if f.exists() else None
def mapnote(p):
    m=mapd(p);src=f'<small>지도: {OSM}.{"" if m and m["i"]["free"] and not m["i"]["st"] else " 여러 사람이 함께 그린 지도라 빠진 계단과 턱이 있을 수 있습니다."} 관리하는 곳이 정한 길이 아니고, 그림 속 장소 모형은 실제보다 큽니다.</small>'
    if p['n'] in NEXT:return f'지도에서는 주차장이 바로 앞에 붙어 있어 길을 따로 그리지 않았습니다. 주차장에서 문까지 턱이 있는지는 적혀 있지 않습니다.<small>지도: {OSM}</small>'
    if not m:return f'오픈스트리트맵에서 주차장이나 정류장부터 이곳까지 이어지는 길을 확인하지 못해 지도를 넣지 않았습니다.<small>지도: {OSM}</small>'
    i=m['i'];k=m['k'];nm=m['n'];a=('가까운 길' if k=='길' else nm if nm and k.split()[-1] in nm else f'{k}({nm})' if nm else k)
    pt=m['g'] or f'지도에 {ro(p["n"])} 표시된 곳';to=f'{E(pt)}까지' if m['off']<15 else f'{E(pt)}에 {m["off"]}m 못 미친 곳까지'
    t=f'{E(a)}에서 {to}, '+((f'지도에 그려진 계단을 돌아가면 {i["len"]}m입니다.' if i['st'] else f'지도에 계단 표시가 없는 길로 {i["len"]}m입니다. 표시가 없을 뿐 계단이나 턱이 있을 수 있습니다.') if i['free'] else f'지도에 그려진 길로는 계단을 지나야 합니다. 계단은 {i["st"]}곳, 모두 {i["stm"]}m쯤입니다.')
    if i['free'] and i['st'] and i['short']<i['len']:t+=f' 계단으로 가면 {i["short"]}m입니다.'
    s=i['sf'];q=[f'{n} {s[c]}m' for c,n in(('p','포장'),('u','비포장'),('q','안 적힌 곳')) if s[c]>=10]
    t+=' 바닥은 '+('적혀 있지 않습니다.' if s['p']<10 and s['u']<10 else ', '.join(q)+'입니다.')
    if s['car']>=10:t+=f' 이 가운데 {s["car"]}m는 찻길이고, 지도에 인도 표시가 없습니다.'
    if i['inc']:t+=' 지도에 적힌 경사는 '+', '.join(f'{v} {L}m' for v,L in i['inc'])+'입니다.'+(f' 이 가운데 {i["stp"]}m는 경사로 기준(약 4.8°)보다 가파릅니다.' if i['stp'] else '')
    if i['near']:t+=' 도착점에서 직선으로 '+', '.join(f'{max(5,round(d2,-1))}m쯤 떨어진 곳에 {"다른 " if k2==k else ""}{k2}{"("+E(n2)+")" if n2 else ""}' for k2,n2,d2 in i['near'])+'도 표시돼 있습니다.'
    if i['kb']:t+=f' 길 위에 턱(연석) 표시가 {i["kb"]}곳 있고, 높이는 적혀 있지 않습니다.'
    if i['lim']:t+=f' {i["lim"]}m는 휠체어가 다니기 어려울 수 있다고 적혀 있습니다.'
    if not i['free'] and i['el']:t+=f' 가까이에 승강기{"("+E(i["el"])+")" if i["el"]!="승강기" else ""} 표시가 있지만 이 길과 이어지는지는 모릅니다.'
    if i['up'] is not None and abs(i['up'])>=5:t+=f' 도착점이 출발점보다 약 {abs(i["up"])}m {"높습니다" if i["up"]>0 else "낮습니다"}(위성으로 잰 어림값).'+(' 길이에 견주면 가파를 수 있습니다.' if abs(i['up'])/i['len']>=.05 else '')
    return t+src
MODE='<div class="mode" role="group" aria-label="그림 고르기"><button type="button" data-m="r" aria-pressed="true">관광공사 기록</button><button type="button" data-m="m" aria-pressed="false">실제 지도</button></div>'
def stage(p,tag,tabs=''):
    c=chips(p);return f'''<section class="stage" aria-label="{E(p['n'])} 길 그림">{tabs}<div class="sign"><{tag}>{E(p['n'])}</{tag}><span>{E(p['r'])}</span></div><p class="ai" id="ai">{E(ai(p))}</p>{MODE}<svg id="road" viewBox="0 40 360 124" tabindex="0" role="slider" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-valuetext="출발" aria-label="{E(p['n'])} 밀기"><!--길--></svg><a class="osm" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap 기여자</a><div class="bar"><span id="hint">오른쪽으로 밀어 보세요</span><button type="button" id="push">밀어 보기</button>'''+('' if tabs else '<button type="button" id="toask" hidden>전화로 묻기</button>')+f'''</div>{f'<ul class="chips" aria-label="시설">{c}</ul>' if c or tabs else ''}</section>'''
def evidence(p,home=False):  # 장소 쪽에서는 AI 답이 그림 위에 이미 있으므로 원문은 아래로 보낸다
    return f'''<h2 class="hid">{both(lambda w:f'<span data-w="{w}"{hid(w)}>{head(p,w)}</span>')}</h2><p id="rec" hidden></p><dl class="ev">{f'<div><dt>AI 답 요약</dt><dd id="said">{said(p)}</dd></div>' if home else ''}<div><dt id="who2">{who2(p)}</dt><dd class="hid"><span id="note">{note(p)}</span></dd></div><div><dt>지도에서 잰 길</dt><dd id="mapnote">{mapnote(p)}</dd></div><div id="told" hidden><dt>전화로 들음</dt><dd><span></span><button type="button" id="drop" hidden>받은 답 지우기</button></dd></div><div id="unknown"><dt>아직 모름</dt><dd class="hid">{unknown(p)}</dd></div></dl>'''
def result(p,pre):
    tel=f'<a class="main" href="tel:{p["tel"]}"><span class="nw">전화</span>&nbsp;<span class="nw">{p["tel"]}</span></a>' if p['tel'] else f'<a class="main" href="https://map.naver.com/p/search/{urllib.parse.quote(p["n"])}" target="_blank" rel="noopener">지도에서 번호 찾기</a>'
    big=both(lambda w:f'<p class="big" data-q data-w="{w}"{hid(w)}>{ask(p,w)}</p>')
    mo=both(lambda w:(lambda q:f'<details data-w="{w}"{hid(w)}><summary>{V[w]}로 더 물어볼 것 {len(q)}가지</summary><ul>'+''.join(f'<li data-q data-w="{w}"{hid(w)}>{E(t)}</li>' for t in q)+'</ul></details>' if q else '')(more(p,w)))
    he=both(lambda w:''.join(f'<button type="button" data-w="{w}"{hid(w)} data-i="{k}" aria-pressed="false">{SAY[k]}</button>' for k in HEARD[kind(p,w)]))
    reg=p['r'].split()[0];near=('서울','경기','인천') if reg in('서울','경기','인천') else (reg,)
    def alts(w):
        if road(p,w) in('ok','mostly'):return ''
        al=sorted([o for o in P if o is not p and road(o,w) in('ok','mostly') and 'f' not in spec(o,w) and o['r'].split()[0] in near],key=lambda o:(o['r'].split()[0]!=reg,road(o,w)!='ok',-o['st'].count('y')))[:3]
        return f'<section class="alt" data-w="{w}"{hid(w)}><h3>{"수도권" if len(near)>1 else reg}에서 안쪽 길이 대체로 좋다고 적힌 곳(조심할 곳 포함)</h3><ul class="list">'+''.join(item(o,pre) for o in al)+'</ul></section>' if al else ''
    alt=both(alts)
    return f'''<section class="res"><div class="ra">{evidence(p)}</div><div class="rb">
<section class="ask"><h3>전화로 물어보세요</h3>{big}<div class="two">{tel}<button type="button" id="cq">질문 복사</button></div>{f'<p class="src">{E(p["tn"])} 번호입니다.</p>' if p.get('tn') else ''}{mo}</section>
<section class="heard"><h3>전화로 들은 답</h3><p class="src">누르면 그림에 표시됩니다. 한 번 더 누르면 지워집니다.</p><div>{he}</div><button type="button" class="share" id="share">함께 가는 사람에게 보내기</button><p id="kept">답은 이 기기에만 저장됩니다. 보내기를 누르면 고른 답이 링크에 담깁니다.</p></section></div><div class="rc">
{f'<section class="facs"><h3>시설 자세히</h3><ul class="fac">{fac(p)}</ul></section>' if p['c'] else ''}<section class="facs"><h3>AI가 한 말</h3><p id="said">{said(p)}</p></section>{alt}</div></section>'''
ICON='data:image/svg+xml,'+urllib.parse.quote('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0a5c42"/><path d="M4 22h13" stroke="#fff" stroke-width="4"/><path d="M21 22h8" stroke="#ffd338" stroke-width="4" stroke-dasharray="3 2"/><circle cx="11" cy="15" r="4" fill="#ffd338"/></svg>')
def page(p,root,title,desc,main,heroes=None):
    at='' if heroes else f'p/{url(p["n"])}/';og='첫화면' if heroes else slug(p['n'])
    share=f'<link rel="canonical" href="{BASE}/{at}"><meta property="og:url" content="{BASE}/{at}"><meta property="og:image" content="{BASE}/og/{urllib.parse.quote(og)}.png"><meta name="twitter:card" content="summary_large_image">' if BASE else ''
    one=lambda p:dict(id=pid(p),n=p['n'],r=p['r'],m=slug(p['n']) if mapd(p) else '',**{w:dict(g=spec(p,w),h=head(p,w),a=HEARD[kind(p,w)],u=unk(p,w)+(', '+KEEP[p['n']] if p['n'] in KEEP else ''),k=KEEP.get(p['n'],'')) for w in 'sw'})
    d=one(p)
    if heroes:d['heroes']=[dict(one(o),said=said(o),note=note(o),ai=ai(o),who2=who2(o),mn=mapnote(o),chips=chips(o),url=f'p/{url(o["n"])}/') for o in heroes]
    data=json.dumps(d,ensure_ascii=False).replace('<','\\u003c')
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta name="theme-color" content="#0a5c42">{share}
<link rel="icon" href="{ICON}"><link rel="stylesheet" href="{root}style.css"><link rel="preload" href="{root}p800.woff" as="font" type="font/woff" crossorigin><link rel="preload" href="{root}three.min.js" as="script"><link rel="preload" href="{root}places.js" as="script"><link rel="preload" href="{root}scene.js" as="script"><noscript><style>.bar,.heard,.tabs,.who,#cq,#rest,#q,.rows,.axis,.js{{display:none!important}}[data-w][hidden]{{display:block!important}}.chips [hidden]{{display:list-item!important}}.fac [hidden]{{display:grid!important}}h1 [data-w=w][hidden],.list li [data-w=w][hidden],#told,#rec{{display:none!important}}.list .st[data-w=s]::before,.chips [data-w=s]::before,.fact [data-w=s]::before,.res h2 [data-w=s]::before,.ev [data-w=s]::before,.big[data-w=s]::before{{content:"유모차: "}}.chips [data-w=w]::before,.fact [data-w=w]::before,.res h2 [data-w=w]::before,.ev [data-w=w]::before,.big[data-w=w]::before{{content:"휠체어: "}}</style></noscript></head>
<body><main><header class="top"><a class="logo" href="{root}">거기 돼?</a>{"" if heroes else f'<a class="seekl" href="{root}?find">찾기</a>'}<div class="who" role="group" aria-label="무엇과 함께 가나요"><button type="button" data-w="s" aria-pressed="true">유모차</button><button type="button" data-w="w" aria-pressed="false">휠체어</button></div></header>
{main}
<footer><details><summary>그림 읽는 법</summary><p>‘관광공사 기록’ 그림은 지도가 아닙니다. 걷는 길을 지도대로 그린 것은 ‘실제 지도’입니다. 기록에 적힌 데까지는 흰 길, 흙길은 갈색, 기록이 없는 곳은 점선으로 그렸습니다. 어디 있는지 적혀 있지 않은 계단과 경사는 길 옆에 띄웠습니다. 하늘색 길은 기록이 아니라 AI 추천만 보고 떠올린 길입니다. 거리와 높이, 순서는 실제와 다르고, 끝에 선 건물과 나무는 장소를 나타내는 상징입니다.</p><p>‘실제 지도’의 길, 계단, 건물, 물은 <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap 기여자</a>(ODbL), 땅 높이는 미국 SRTM 위성 측정값입니다. 높이는 눈에 보이게 1.6배로 키웠고, 나무와 도착점 모형, 건물의 창문과 한옥 동네의 기와지붕은 상징입니다.</p></details><p>AI가 한 말: 출처 <a href="{Q}" target="_blank" rel="noopener">GenRank.com ‘가족이 가기 좋은 명소는?’</a>, {WEEK} 측정. GenRank는 AI 여섯 곳에 같은 질문을 하고 답을 공개하는 곳입니다. AI의 추천이며 품질이나 방문객 순위가 아닙니다.</p><p>길과 시설: 한국관광공사 <a href="https://access.visitkorea.or.kr/ms/list.do" target="_blank" rel="noopener">열린관광 모두의 여행</a>, 웹에서 2026년 12월 23일에 읽었습니다. 시설 칸은 공공데이터포털 <a href="{API}" target="_blank" rel="noopener">한국관광공사_무장애 여행 정보</a> API와 {READ}에 맞췄습니다. 장소마다 시설 안내 한 쪽과 ChatGPT가 출처로 단 글 세 편만 봤으니, 다른 글에 더 적혀 있을 수 있습니다.</p><p>{READ} 기준입니다. 서버에는 아무것도 저장하지 않습니다.</p></footer></main>
<p id="live" class="sr" aria-live="polite"></p><script type="application/json" id="data">{data}</script><script src="{root}app.js"></script></body></html>'''
QS='가족이-가기-좋은-명소'
REG={}
for p in sorted(P,key=lambda p:p['r']):REG.setdefault(p['r'].split()[0],[]).append(p)
REG=dict(sorted(REG.items(),key=lambda t:-len(t[1])))
def listing(at,title,h,lead,ps,extra=''):  # 지역·질문마다 따로 열리는 쪽. 자바스크립트 없이 읽는다
    li=''.join(f'<li><a href="../../p/{url(p["n"])}/"><b>{E(p["n"])}</b><small>{E(p["r"])}, {E(", ".join(a for a,_ in p["ai"])+" 추천" if p["ai"] else "GenRank 순위 10위 안")}</small><small class="st">유모차: {short(p,"s")}</small><small class="st">휠체어: {short(p,"w")}</small>{mini(p,"s")}</a></li>' for p in sorted(ps,key=lambda p:(GROUP[p['road']],-p['st'].count('y'))))
    share=f'<link rel="canonical" href="{BASE}/{at}"><meta property="og:url" content="{BASE}/{at}"><meta property="og:image" content="{BASE}/og/{urllib.parse.quote("첫화면")}.png"><meta name="twitter:card" content="summary_large_image">' if BASE else ''
    regs=''.join(f'<a href="../../r/{urllib.parse.quote(k)}/">{k} {len(v)}</a>' for k,v in REG.items())
    d=S/at;d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_text(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} | 거기 돼?</title><meta name="description" content="{E(lead)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(lead)}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta name="theme-color" content="#0a5c42">{share}<link rel="icon" href="{ICON}"><link rel="stylesheet" href="../../style.css"></head>
<body><main><header class="top"><a class="logo" href="../../">거기 돼?</a></header><h1>{E(h)}</h1><p>{E(lead)}</p>{extra}<ul class="list">{li}</ul><nav class="regs" aria-label="지역별로 보기"><h3>지역별로 보기</h3>{regs}<a href="../../q/{QS}/">AI에 물은 질문으로 보기</a></nav><footer><p>AI가 한 말: 출처 <a href="{Q}" target="_blank" rel="noopener">GenRank.com ‘가족이 가기 좋은 명소는?’</a>, {WEEK} 측정.</p><p>길과 시설: 한국관광공사 <a href="https://access.visitkorea.or.kr/ms/list.do" target="_blank" rel="noopener">열린관광 모두의 여행</a>, 2026년 12월 23일에 읽었습니다. 시설 칸은 공공데이터포털 <a href="{API}" target="_blank" rel="noopener">한국관광공사_무장애 여행 정보</a> API와 {READ}에 맞췄습니다.</p></footer></main></body></html>''',encoding='utf8')
def desc(p):  # 문장 단위로 150자까지
    o=f'{p["n"]}({p["r"]}): {head(p)}.'
    for t in (p['txt'] or '무엇을 전화로 물어볼지 정리했습니다.').split('. '):
        t=t.rstrip('.')+'.'
        if len(o)+len(t)>149:break
        if t.rstrip('.') not in o:o+=' '+t
    return o
def main():
    (S/'p').mkdir(parents=True,exist_ok=True)  # 지우지 않고 덮어쓴다
    for f in('style.css','app.js','places.js','scene.js','map.js','three.min.js'):shutil.copy(H/f,S/f)
    (S/'m').mkdir(exist_ok=True)
    for f in MAPS.glob('*.json'):shutil.copy(f,S/'m'/f.name)
    cnt={g:sum(GROUP[p['road']]==g for p in P) for g,_ in GN};cw={g:sum(GROUP[road(p,'w')]==g for p in P) for g,_ in GN};n=len(P);said_n=sum(bool(p['ai']) for p in P)
    heroes=[next(p for p in P if p['n']==x) for x in('한국민속촌','수원 화성','원대리 자작나무숲')];hero=heroes[0]
    G,Y='#0a5c42','#a06f00';dot=lambda a:f'<path d="M{a} 13H358" stroke="#6d7b74" stroke-width="3" stroke-dasharray="1 8" stroke-linecap="round"/>'
    pic=dict(a=f'<path d="M2 13H358" stroke="{G}" stroke-width="5"/>',b=f'<path d="M2 13H222" stroke="{G}" stroke-width="5"/><path d="M222 13q4-8 8 0t8 0 8 0 8 0 8 0 8 0h24V9h16V5h42" stroke="{Y}" stroke-width="4" fill="none"/>',c=f'<path d="M2 13H158" stroke="{G}" stroke-width="5"/>'+dot(168),d=dot(4))
    rows_=''.join(f'<button type="button" data-g="{g}" aria-pressed="false"><span>{t}</span><b><i data-w="s">{cnt[g]}</i><i data-w="w" hidden>{cw[g]}</i></b><svg viewBox="0 0 360 20" aria-hidden="true">{pic[g]}</svg></button>' for g,t in GN)
    order=sorted(P,key=lambda p:(GROUP[p['road']],-p['st'].count('y')))
    tabs='<div class="tabs" role="group" aria-label="밀어 볼 곳">'+''.join(f'<button type="button" aria-pressed="{"true" if i==0 else "false"}">{t}</button>' for i,t in enumerate(('한국민속촌','수원 화성','자작나무숲')))+'</div>'
    fact=f'''<p class="fact"><span data-w="s">‘가족이 가기 좋은 명소는?’에 {WD} ChatGPT가 답하며 출처로 단 안내 3건에는 모두 유모차 이야기가 있습니다. <b>답에는 한&nbsp;번도 없습니다.</b></span><span data-w="w" hidden>{WD} ChatGPT가 한국민속촌을 추천하며 출처로 단 글에는 계단과 심한 경사가 적혀 있습니다. <b>답에는 없습니다.</b></span></p>'''
    nav='<nav class="regs" aria-label="지역별로 보기"><h3>지역별로 보기</h3>'+''.join(f'<a href="r/{urllib.parse.quote(k)}/">{k} {len(v)}</a>' for k,v in REG.items())+f'<a href="q/{QS}/">AI에 물은 질문으로 보기</a></nav>'
    m=f'''<div class="hero"><h1>AI가 추천한 곳, <br><span data-w="s">유모차로</span><span data-w="w" hidden>휠체어로</span> 어디까지 될까?</h1><form class="seek js" id="seek" role="search"><input id="q0" type="search" placeholder="58곳에서 찾기 (예: 첨성대, 경주)" aria-label="가려는 곳 찾기" autocomplete="off" enterkeyhint="go"><ul id="hits" hidden></ul></form><p class="lead">AI 여섯 곳의 답에는 ‘계단’이 한 번도 나오지 않았습니다. 가기 전에 여기서 밀어 보세요.</p></div>
{stage(hero,'h2',tabs)}<button type="button" class="jump js" id="jump" hidden>이어서 보기</button><div class="cols"><section class="res">{evidence(hero,True)}<a class="main" id="more" href="p/{url(hero['n'])}/">전화로 물어보고 길 잇기</a></section>
<section class="src3"><h2>ChatGPT가 출처에서 <span class="nw">빼놓은 말</span></h2>{fact}<ul>{''.join(f'<li><b>{E(a)}</b><br>{E(t)}<br><a href="{COS}{c}" target="_blank" rel="noopener">관광공사 안내 원문</a></li>' for a,c,t in CITED)}</ul><p class="src">같은 날 다른 AI 다섯 곳의 답에서 ‘유모차’는 한 번 나왔습니다. Gemini가 비자림을 두고 한 말입니다. 네이버 AI탭은 아쿠아플라넷 일산에 장애인 편의시설이 있다고 했습니다.</p></section></div>
<section class="find"><div class="left"><h2>{n}곳 모두 보기</h2><input id="q" type="search" placeholder="이름이나 지역으로 찾기" aria-label="장소 찾기" autocomplete="off">
<p class="src" style="margin:12px 0 0">{WD} AI 답에 나온 {said_n}곳과 GenRank 순위 10위 안의 {n-said_n}곳입니다. 관광공사 시설표가 있는 {sum(bool(p["c"]) and not api(p) for p in P)}곳 모두 ‘내부 이동’ 칸이 <b>‘미조사’</b>입니다. 안쪽 길은 소개글과 현장 글에서 찾아 옮겼습니다.<span class="js"> 줄을 누르면 그곳만 보입니다.</span></p><div class="axis" aria-hidden="true"><i>출발</i><i>입구</i><i>안쪽 길</i></div><div class="rows">{rows_}</div></div><div>
<p class="key" aria-hidden="true"><span><svg viewBox="0 0 26 14"><path d="M1 7H25" stroke="#0a5c42" stroke-width="4"/></svg>적힌 길</span><span><svg viewBox="0 0 26 14"><path d="M1 7q3-7 6 0t6 0 6 0 6 0" stroke="#a06f00" stroke-width="3" fill="none"/></svg>흙길</span><span><svg viewBox="0 0 26 14"><path d="M1 12h7V8h7V4h10" stroke="#a06f00" stroke-width="3" fill="none"/></svg>계단</span><span><svg viewBox="0 0 26 14"><path d="M1 12L25 3" stroke="#a06f00" stroke-width="3"/></svg>경사</span><span><svg viewBox="0 0 26 14"><path d="M3 7H25" stroke="#6d7b74" stroke-width="3" stroke-dasharray="1 7" stroke-linecap="round"/></svg>모르는 길</span></p><div class="cnt"><span id="cnt" aria-live="polite">{n}곳</span><button type="button" id="every" hidden>전체 {n}곳 보기</button></div><ul class="list" id="list">{''.join(item(p,'p/',i) for i,p in enumerate(order))}</ul><button type="button" class="rest" id="rest">나머지 {n-10}곳 더 보기</button></div></section>
{nav}'''
    (S/'index.html').write_text(page(hero,'./','거기 돼? | AI가 추천한 나들이, 유모차·휠체어로 갈 수 있을까',f'AI 답과 순위에 나온 나들이 장소 {n}곳을 한국관광공사 기록과 맞췄습니다. 유모차나 휠체어를 밀어 보면 길이 어디까지 알려져 있는지 보이고, 모르는 길은 전화로 물어 이을 수 있습니다.',m,heroes),encoding='utf8')
    for p in P:
        d=S/'p'/slug(p['n']);d.mkdir(exist_ok=True)
        d.joinpath('index.html').write_text(page(p,'../../',f'{p["n"]}, 유모차·휠체어로 돼? | 거기 돼?',desc(p),stage(p,'h1')+result(p,'../')+'<a class="back" href="../../?list">58곳 모두 보기</a>'),encoding='utf8')
    for k,v in REG.items():
        a=sum(GROUP[p['road']] in 'ab' for p in v);listing(f'r/{k}/',f'{k}에서 AI가 추천한 나들이, 유모차·휠체어로 돼?',f'{k}, 유모차로 어디까지 될까?',f'AI 답과 GenRank 순위에 나온 {k} 장소 {len(v)}곳입니다. 유모차 기준으로 {a}곳은 안쪽 길까지 적혀 있고, {len(v)-a}곳은 일부만 적혔거나 기록이 없습니다.',v)
    ais={}
    for p in P:
        for a_,_ in p['ai']:ais[a_]=ais.get(a_,0)+1
    listing(f'q/{QS}/','가족이 가기 좋은 명소는? AI 여섯 곳의 답을 유모차로 밀어 봄','가족이 가기 좋은 명소는?',f'{WEEK}에 AI 여섯 곳이 추천한 {said_n}곳을 관광공사 기록과 맞췄습니다. 답에 ‘유모차’는 한 번, ‘계단’은 한 번도 나오지 않았습니다.',[p for p in P if p['ai']],'<p class="src">'+', '.join(f'{k} {v}곳' for k,v in sorted(ais.items(),key=lambda t:-t[1]))+f'을 추천했습니다. <a href="{Q}" target="_blank" rel="noopener">답 원문 (GenRank)</a></p>')
    if BASE:
        us=['']+[f'q/{urllib.parse.quote(QS)}/']+[f'r/{urllib.parse.quote(k)}/' for k in REG]+[f'p/{url(p["n"])}/' for p in P];(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{u}</loc></url>' for u in us)+'</urlset>',encoding='utf8');(S/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n',encoding='utf8')
    from fontTools import subset  # 글꼴: 쓰는 글자만 담는다
    chars=set(''.join(f.read_text(encoding='utf8') for f in S.rglob('*.html'))+(S/'app.js').read_text(encoding='utf8')+(S/'style.css').read_text(encoding='utf8'))|{chr(c) for c in range(32,127)}
    for w,nm in(('500','Medium'),('800','ExtraBold')):
        o=subset.Options();o.flavor='woff';o.layout_features=['*']
        f=subset.load_font(str(H/f'글꼴/Pretendard-{nm}.ttf'),o);s=subset.Subsetter(o);s.populate(text=''.join(chars));s.subset(f);subset.save_font(f,str(S/f'p{w}.woff'),o)
    print(n,'곳',cnt,'자료',sum(bool(p['c']) for p in P))
main()
