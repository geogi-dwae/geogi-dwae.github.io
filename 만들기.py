"""data/genrank.json(GenRank API 답) + 자료/places.json(관광공사 기록) → docs/ (첫 화면 + 장소 58쪽). 실행: python 만들기.py  (필요: pip install fonttools)"""
import json,html,shutil,os,urllib.parse
import genrank_api
from pathlib import Path
H=Path(__file__).resolve().parent;P=json.load(open(H/'자료/places.json',encoding='utf8'));S=Path(os.environ.get('OUT') or H/'docs')
E=html.escape;BASE=os.environ.get('SITE_URL','').rstrip('/')  # 배포 주소를 정하면 공유 그림과 대표 주소를 넣는다
GR=genrank_api.load();WEEK='{}년 {}월 {}일'.format(*map(int,GR['week_start'].split('-')));WD=WEEK[6:];Q=GR['page']  # AI 추천, 측정 주, 질문 주소는 GenRank API 답에서 온다
for p in P:  # 누가 추천했는지는 API 답으로 정한다. places.json에는 추천한 이유를 한 줄로 줄인 말만 있다
    g=genrank_api.find(GR,p['n']);why=dict(p['ai']);who=g['ai'] if g else {}
    p['ai']=[[a,why.get(a,'')] for a in sorted(who,key=lambda a:(not why.get(a),list(why).index(a) if a in why else 9,who[a]))];p['gr']=g and g['slug'];p['at']=who
assert not any(GR['words'][w] for w in('휠체어','계단','턱')) and list(GR['words']['유모차'])==['Gemini'],'새 주의 답에 계단이나 유모차 이야기가 달라졌습니다. 화면의 문장을 다시 읽어 주세요.'
gr=lambda p:f'https://www.genrank.com/ko-kr/e/{urllib.parse.quote(p["gr"])}' if p.get('gr') else Q
COS='https://access.visitkorea.or.kr/cos/detail.do?cotId='
# ChatGPT가 출처로 단 관광공사 안내 세 건. 원문을 열어 확인한 내용만 적는다
CITED=[('한국민속촌','f8dc2edb-615e-4dbc-ae1e-cdbcd7591187','문턱 있는 옛집에 경사로를 놓아 유모차나 휠체어로 드나들 수 있지만, 계단이 남은 구간과 경사가 심한 구간이 있다고 합니다.'),
('서울대공원','362886c2-507a-4542-8601-c9a3c19597ef','안전요원이 유모차를 스카이리프트 앞자리에 실어 준다고 합니다.'),
('에코랜드 테마파크','da5a2297-3088-49fb-a4cf-f0a20965cdc2','유모차로 다닐 수 있고, 호수 위 데크에 계단이 몇 개 있지만 큰 불편은 없다고 합니다.')]
slug=lambda n:n.replace(' ','-');url=lambda n:urllib.parse.quote(slug(n));api=lambda p:p['c'].startswith('api');API='https://www.data.go.kr/data/15101897/openapi.do';READ='{}년 {}월 {}일'.format(*map(int,json.load(open(H/'자료/관광공사.json',encoding='utf8'))['받은날'].split('-')));pid=lambda p:p['c'][:8] or slug(p['n'])
OPEN_=json.load(open(H/'자료/관광공사.json',encoding='utf8'))['장소']  # 주소
GROUP=dict(ok='a',mostly='b',dirt='b',slope='b',steps='b',part='c',none='c',door='d',nodata='d')
GN=[('a','다닐 수 있음'),('b','조심할 곳 있음'),('c','안쪽은 전화 확인'),('d','입구부터 전화 확인')]
GD=dict(a='안쪽 길까지 다닐 수 있다고 안내된 곳',b='흙길, 경사, 계단이 있는 곳',c='입구까지는 나와 있고 안쪽은 모르는 곳',d='입구까지 가는 길부터 확인할 곳')
BADGE=dict(GN)
SHORT=dict(ok='안쪽 길도 다니기 좋다는 안내',mostly='대체로 좋고 조심할 곳이 있음',dirt='안쪽에 흙길',slope='안쪽에 경사진 길',steps='안쪽에 계단',part='안쪽 길은 일부만 확인됨',none='안쪽은 전화로 확인',door='입구까지 가는 길 정보 없음',nodata='관광공사 자료 없음')
HEAD=dict(ok='안쪽 길도 다니기 좋다고 합니다',mostly='대체로 다닐 만하고, 조심할 곳이 있습니다',dirt='안쪽에 흙길이 있습니다',slope='안쪽에 경사진 길이 있습니다',steps='안쪽에 계단이 있습니다',part='안쪽 길은 일부만 나와 있어, 전화로 확인해야 합니다',none='안쪽 길은 정보가 없어 전화로 확인해야 합니다',door='입구까지 가는 길부터 전화로 확인해야 합니다',nodata='입구와 안쪽 길 모두 전화로 확인해야 합니다')
CAN=('한림공원','아쿠아플라넷 제주')  # ‘유모차 이동 가능’이라고만 적힌 곳
HEAD1={**{n:'유모차로 다닐 수 있다고 합니다' for n in CAN},'원대리 자작나무숲':'산림 도로를 한 시간 남짓\u00a0걷고, 나무계단도 있습니다','한국민속촌':'대체로 다닐 만하지만, 계단과\u00a0급경사 구간이 있습니다','세미원':'대체로 평탄하고, 돌길과 흙길은 도움이 필요할 수 있습니다','수원 화성':'입구 앞 턱과 안쪽 길을 전화로 확인해야 합니다','제주민속촌':'입구로 가는 길에 가파른 곳이 있고, 안쪽은 전화로 확인해야 합니다','남산케이블카':'계단을 피해 들어가는 길을 전화로 확인해야 합니다','전주한옥마을':'대체로 다니기 좋고, 오목대에는 계단이 있습니다','동궁과 월지':'전각 둘레는 평탄하고, 바깥 길은 휠체어로 어렵습니다','비자림':'입구 앞은 정보가 없고, 숲 오솔길은 흙길입니다','북촌한옥마을':'길바닥은 고르고, 오르막과\u00a0내리막이 있습니다','대전오월드':'입구까지 오르막일 수 있고, 안쪽에 급한 경사가 있습니다','남이섬':'배를 타고 들어가고, 안쪽은 단단한 흙길입니다','에코랜드 테마파크':'유모차로 다닐 수 있고, 계단이 몇 개 있습니다'}
grp=lambda p,w:'d' if mapcare(p) or GROUP[road(p,w)]=='c' and (upway(p) or p.get('way')=='공간이 넓음') else GROUP[road(p,w)]  # 입구까지 오르막이거나 턱을 모르면 입구부터
road=lambda p,w:p['w'][0] if w=='w' and 'w' in p else p['road']
txt=lambda p,w:p['w'][1] if w=='w' and 'w' in p else p['txt']
src=lambda p,w:p['w'][2:] if w=='w' and 'w' in p else [p['src'],p['day']]
whole=lambda p:p.get('way')=='공간이 넓음' and not mapcare(p)  # 입구와 안쪽을 한 번에 묻는 곳
def rest(p,w):  # 답을 하나 들은 뒤에 이어서 물을 말 가운데 장소마다 다른 것
    n=p['n'];v=V[w];o=dict(q2=ASK[kind(p,w)].format(v=v),u2=UNKNOWN[kind(p,w)].format(v=v))
    if n=='에코랜드 테마파크' and w=='w':o=dict(q2='안쪽 길은 휠체어로 다닐 수 있나요?',u2='안쪽 길을 휠체어로 다닐 수 있는지')
    if n=='비자림':o=dict(q2=f'숲길은 비 온 뒤에도 {v}로 다닐 만한가요?',u2='비가 온 뒤에도 다닐 만한지')
    if n=='전주한옥마을':o['nq']={'nodetour':f'오목대 말고 {v}로 어려운 곳이 있나요?'}
    if whole(p):o['nq']={'stairs':f'입구부터 계단을 피해 {v}로 가는 길이 있나요?'}  # 입구부터 모르는 곳이라 입구를 넣어 묻는다
    if n=='울진 망양해변':o['nq']={'entry':f'해변 입구에서 바다 가까이까지 계단 없이 {v}로 갈 수 있나요?'}
    return o
def head(p,w='s'):
    if road(p,w)=='door' and p['st'][0]=='x':return '시설표에 ‘접근로 없음’이라고 나와, 전화로 확인해야 합니다'
    if p['n']=='에코랜드 테마파크' and w=='w':return '안쪽 길은 정보가 없고, 호수 데크에 계단이 있습니다'
    if p['n']=='원대리 자작나무숲' and w=='w':return '휠체어로 갈 수 있는 코스가 있고, 나무계단도 있습니다'
    if p['n']=='동궁과 월지' and w=='s':return '전각 둘레는 평탄한 흙길이고, 바깥 길에는 경사가 있습니다'
    if p.get('way')=='공간이 넓음' and not mapcare(p):return HEAD['nodata']
    if upway(p) and road(p,w) in('none','part'):return '입구까지 오르막일 수 있고, 안쪽은 전화로 확인해야 합니다'
    return HEAD[road(p,w)] if w=='w' and 'w' in p else HEAD1.get(p['n'],HEAD[p['road']])
# 그림: c·z 기록이 끝나는 곳, r 흙길, f 일부 구간에 있다고 적힌 계단(t)·경사(u), m 길에서 만나는 작은 계단, e 멈추는 곳, l 이름표
ALSO=dict(aqua=['수족관','아쿠아리움'],beach=['바다','해변','해수욕장','바닷가'],park=['놀이공원','테마파크'],museum=['박물관'],dome=['과학관'],**{'서울대공원':['동물원'],'대전오월드':['동물원'],'에버랜드':['동물원'],'서울식물원':['수목원']})  # 이름에 없어도 이 말로 찾는다
SHAPE={}  # 끝에 세우는 상징 모양(scene.js의 PLACE). 실제 건물 모양이 아니다
for k,v in dict(hanok='한국민속촌 북촌한옥마을 창덕궁과후원 전주한옥마을 제주민속촌 강릉오죽헌 안동하회마을 수원화성 경주황리단길 동궁과월지',birch='원대리자작나무숲',forest='비자림 하동십리벚꽃길 거창항노화힐링랜드 뿌리공원 서울숲 제주김녕미로공원',park='에버랜드 경주월드 대전오월드 에코랜드테마파크',museum='키자니아서울 국립경주박물관 국립민속박물관 키덜트뮤지엄 경기도어린이박물관',dome='국립과천과학관 국립어린이과학관',aqua='아쿠아플라넷제주 아쿠아플라넷일산',beach='울진망양해변 을왕리해수욕장 강릉안목해변 쏠비치삼척',rock='고수동굴 밀양얼음골',tower='만천하스카이워크 남산케이블카',cheom='경주첨성대',peaks='도담삼봉',crater='성산일출봉',stream='한탄강물윗길',zoo='서울대공원 아침고요가족동물원',mound='경주대릉원',farm='알파카월드 안성팜랜드 파주타조마을 용인농촌테마파크',pool='캐리비안베이 산방산탄산온천 율암온천 파라다이스스파도고',garden='한림공원 서울식물원 세미원 양평두물머리 남이섬').items():
    for n in v.split():SHAPE[n]=k
OPEN='북촌한옥마을 경주황리단길 전주한옥마을 하동십리벚꽃길 안동하회마을 을왕리해수욕장 강릉안목해변 울진망양해변 도담삼봉'.split()  # 문 대신 낮은 푯말을 세우는 곳
def spec(p,w):k=p['n'].replace(' ','');return dict(spec_(p,w),p=dict(남산케이블카='cable',에코랜드테마파크='train',수원화성='fort').get(k,SHAPE[k]),**({'o':1} if k in OPEN else {}),**({'y':mapcare(p)[1]} if mapcare(p) else {'y':'u'} if upway(p) else {}))
upway=lambda p:steepway(p) and mapd(p)['i']['up']>0  # 입구까지 오르막일 수 있는 곳
def spec_(p,w):
    o=spec__(p,w)
    if mapcare(p):
        o['l']=[[mapcare(p)[0],34],*o.get('l',[])]
        if mapcare(p)[1]=='t':o.update(c=158,e=84)  # 계단을 지나야 하는 곳은 계단 앞에서 멈춘다
    elif upway(p):o['l']=[['오르막일 수 있음',34],*o.get('l',[])]
    return o
def spec__(p,w):
    k,n=road(p,w),p['n']
    if n=='비자림':return dict(r=[150,360],e=324,hz=1,l=[['입구 앞은 정보 없음',64],['흙길',250]])
    if n=='한국민속촌':return dict(r=[176,360],f='t',e=324,l=[['흙길',186],['계단, 급경사',222]])
    if n=='동궁과 월지':return dict(r=[176,360],f='u',e=324,l=[['전각 둘레는 평탄한 흙길',92],['바깥 길은 경사',262]])
    if n=='원대리 자작나무숲':return dict(f='t',e=324,l=[['산림 도로 1시간',120],['나무계단, 위치 모름',238]])
    if n=='만천하스카이워크':return dict(c=236,e=212,l=[['일부만 확인됨',246]],s=1,q=1)
    if k=='door' and p['st'][0]=='x':return dict(c=0,e=48,l=[['안내에 ‘없음’으로만 나옴',60]])
    if n=='전주한옥마을':return dict(f='t',e=324,l=[['오목대는 계단',262]])
    if n=='에코랜드 테마파크' and w=='w':return dict(z=250,f='t',e=228,l=[['호수 데크에 계단',216]])
    if k=='mostly' and n=='에코랜드 테마파크':return dict(f='t',e=324,l=[['호수 데크에 계단',262]])
    return dict(none=dict(c=158,e=134,l=[['안쪽은 정보 없음',168]]),part=dict(c=236,e=212,l=[['일부만 확인됨',246]]),door=dict(c=0,e=48,l=[['정보 없음',60]]),nodata=dict(c=0,e=48,l=[['정보 없음',60]]),ok=dict(e=324),mostly=dict(r=[246,290],e=324,l=[['돌길, 흙길',240]]),dirt=dict(r=[222,360],e=324,l=[['단단한 흙길' if n=='남이섬' else '흙길',270]],**({'boat':1} if n=='남이섬' else {})),slope=dict(f='u',e=324,l=[['급경사 구간' if n=='대전오월드' else '일부 구간은 경사',262]]),steps=dict(f='t',e=324,l=[['계단도 있음',270]]))[k]
IN='안쪽까지 계단 없이 {v}로 갈 수 있는지';WAY='주차장에서 입구까지 {v}로 갈 수 있는지'
UNKNOWN=dict(ok='지금 공사나 통제로 막힌 길이 있는지',mostly='지금 공사나 통제로 막힌 길이 있는지',dirt='비가 온 뒤에도 {v}로 다닐 만한지',slope='급한 경사를 피해 {v}로 가는 길이 있는지',steps='계단을 피해 {v}로 가는 길이 있는지',part=IN,none=IN,door=WAY,nodata=WAY)
ASK=dict(ok='요즘 공사나 통제로 막힌 길이 있나요?',mostly='요즘 공사나 통제로 막힌 길이 있나요?',dirt='비가 온 뒤에도 {v}로 다닐 만한가요?',slope='급한 경사를 피해 {v}로 가는 길이 있나요?',steps='계단을 피해 {v}로 가는 길이 있나요?',part='입구에서 안쪽까지 턱이나 계단 없이 {v}로 갈 수 있나요?',none='입구에서 안쪽까지 턱이나 계단 없이 {v}로 갈 수 있나요?',door='주차장에서 입구까지 턱이나 계단 없이 {v}로 갈 수 있나요?',nodata='주차장에서 입구까지 턱이나 계단 없이 {v}로 갈 수 있나요?')
HEARD=dict(none=['all','half','stairs'],part=['all','half','stairs'],door=['entry','step'],nodata=['entry','step'],ok=['clear','blocked'],mostly=['clear','blocked'],dirt=['fine','bad'],slope=['detour','nodetour'],steps=['detour','nodetour'])
SAY=dict(all='계단 없이 갈 수 있대요',half='일부만 갈 수 있대요',stairs='계단이 있대요',entry='입구까지 갈 수 있대요',step='턱이나 계단이 있대요',clear='막힌 곳이 없대요',blocked='막힌 길이 있대요',fine='비 온 뒤에도 다닐 만하대요',bad='비 온 뒤에는 어렵대요',detour='피해 가는 길이 있대요',nodetour='피해 가는 길은 없대요',hard='입구까지 가기 어렵대요',ride='배에 그대로 탈 수 있대요',noride='배에 그대로는 못 탄대요')  # app.js의 SAY와 같다
hill=lambda p,w:upway(p) and not mapcare(p) and road(p,w) in('none','part','slope')  # 입구까지 오르막인지부터 묻는 곳
gate=lambda p,w:bool(mapcare(p)) or hill(p,w) or p['n']=='비자림'
HILLQ='주차장이나 정류장에서 입구까지 오르막이 심한가요? {v}로 지나갈 만한가요?'
def kind(p,w):  # 물어볼 것의 종류
    return {'에코랜드 테마파크':'steps','한국민속촌':'steps','세미원':'steps','동궁과 월지':'dirt','전주한옥마을':'steps'}.get(p['n'],road(p,w))
def ask(p,w):
    if mapcare(p):return mapcare(p)[3].format(v=V[w])
    if p['n']=='세미원':return f'돌길과 흙길을 피해 {V[w]}로 둘러볼 수 있나요?'
    if p['n']=='남이섬':return f'배에 {V[w]}를 그대로 태울 수 있나요?'
    if p['n']=='비자림':return f'주차장에서 입구까지 턱이나 계단 없이 {V[w]}로 갈 수 있나요?'
    if hill(p,w):return HILLQ.format(v=V[w])
    if p['n']=='원대리 자작나무숲':return f'원정임도로 가면 나무계단 없이 {V[w]}로 숲까지 갈 수 있나요?'
    if p['n']=='북촌한옥마을':return f'경사진 길을 피해 {V[w]}로 둘러볼 수 있나요?'
    if p.get('way')=='공간이 넓음':return f'입구부터 안쪽까지 턱이나 계단 없이 {V[w]}로 갈 수 있나요?'
    if kind(p,w) in('door','nodata') and SHAPE[p['n'].replace(' ','')]=='beach' and p['n']!='쏠비치 삼척':return f'주차장에서 해변 입구까지 턱이나 계단 없이 {V[w]}로 갈 수 있나요?'
    if p['n'] in('경주 첨성대','도담삼봉'):return f'바로 앞까지 계단 없이 {V[w]}로 갈 수 있나요?'
    if p['n']=='하동 십리벚꽃길':return f'길 끝까지 계단 없이 {V[w]}로 갈 수 있나요?'
    if p['n']=='전주한옥마을':return f'오목대는 화장실 앞까지만 갈 수 있다고 봤는데, 계단을 피해 {V[w]}로 더 올라갈 길이 있나요?'
    if p['n']=='에코랜드 테마파크':return f'호수 데크의 계단을 피해 {V[w]}로 다닐 수 있나요?'
    if kind(p,w)=='none' and SHAPE[p['n'].replace(' ','')]=='beach' and p['n']!='쏠비치 삼척':return f'주차장에서 바다 가까이까지 계단과 모래를 피해 {V[w]}로 갈 수 있나요?'
    if p['n']=='경주 황리단길' and kind(p,w)=='none':return f'거리에 계단이나 높은 턱 없이 {V[w]}로 다닐 수 있나요?'
    if p['n']=='한국민속촌':return f'안내지도에 나온 구간만 다니면 계단과 급경사를 피해 {V[w]}로 둘러볼 수 있나요?'
    return ASK[kind(p,w)].format(v=V[w])
KEEP={'남이섬':'비가 온 뒤에도 다닐 만한지','한국민속촌':'비가 온 뒤에도 흙길을 다닐 만한지','동궁과 월지':'바깥 길의 경사가 얼마나 급한지','원대리 자작나무숲':'산림 도로의 바닥이 어떤지'}  # 답을 하나 들어도 남는 것
def unk(p,w):
    if p['n']=='전주한옥마을':return f'계단을 피해 {V[w]}로 오목대에 오르는 길이 있는지'
    if p['n']=='세미원':return f'돌길과 흙길을 피해 {V[w]}로 둘러볼 수 있는지'
    if p['n']=='남이섬':return f'배에 {V[w]}를 그대로 태울 수 있는지'
    if p['n']=='비자림':return f'주차장에서 입구까지 {V[w]}로 갈 수 있는지, 숲길이 비가 온 뒤에도 다닐 만한지'
    if hill(p,w):return '입구까지 오르막이 얼마나 심한지, '+UNKNOWN[kind(p,w)].format(v=V[w])
    if p['n']=='원대리 자작나무숲':return f'원정임도로 가면 나무계단 없이 {V[w]}로 숲까지 갈 수 있는지'
    if p['n']=='북촌한옥마을':return f'경사진 길을 피해 {V[w]}로 둘러볼 수 있는지'
    if p.get('way')=='공간이 넓음' and not mapcare(p):return f'입구부터 안쪽까지 턱이나 계단 없이 {V[w]}로 갈 수 있는지'
    if '해변 입구까지 턱이나' in ask(p,w):return f'주차장에서 해변 입구까지 턱이나 계단 없이 {V[w]}로 갈 수 있는지'
    if p['n']=='한국민속촌':return f'안내지도에 나온 구간만으로 계단과 급경사를 피해 {V[w]}로 둘러볼 수 있는지'
    return (mapcare(p)[4]+', ' if mapcare(p) else '')+UNKNOWN[kind(p,w)].format(v=V[w])
# 길 순서: (제목, 표시 k: ok·warn·unk, 짧은 말, 한두 문장, 멈추는 자리). 자료에 적힌 것만 옮긴다
def mapcare(p):  # 관광공사 안내에는 없는데 지도에 그려진 조심할 곳: (짧은 말, 설명, 물어볼 말, 모르는 것)
    m=mapd(p);i=m['i'] if m else None
    if not i:return None
    if not i['free']:return '가는 길에 계단','t','입구 앞은 공간이 넓다고 하지만, 지도에 그려진 길로는 계단을 지나야 합니다. 가까이에 승강기 ‘남산오르미’가 있습니다. 탈 수 있는지 물어보세요.','계단을 지나지 않고 {v}로 입구까지 가는 길이나 승강기가 있나요?','계단을 피해 입구까지 가는 길이 있는지'
    if i['kb']:return f'가는 길에 턱 {i["kb"]}곳','k',f'관광공사 안내에는 턱이 없다고 하는데, 지도에는 입구로 가는 길에 턱이 {i["kb"]}곳 있습니다. 전화로 확인해 보세요.',f'지도에 턱이 {i["kb"]}곳 있던데, 주차장에서 입구까지 {{v}}로 갈 만한가요?','입구 앞에 턱이 있는지'
    if i['stp']:return '가는 길에 가파른 곳','u',f'경사로가 있다고 하고, 지도에는 가파른 곳이 모두 {i["stp"]}m 있습니다.','입구로 가는 길이 가파른가요? {v}로 지나갈 만한가요?','입구로 가는 길이 얼마나 가파른지'
IN2={'비자림':('warn','흙길','숲 오솔길은 턱이 없지만, 포장하지 않은 흙길입니다.'),'원대리 자작나무숲':('warn','한 시간쯤 걷기','산림 도로를 한 시간쯤 걸어야 숲에 닿습니다. 바닥 상태는 나와 있지 않습니다.'),'한국민속촌':('warn','흙길','비교적 좋은 흙길입니다. 비나 눈이 온 뒤에는 조심하라고 합니다.'),'에코랜드 테마파크':('ok','다닐 수 있음','유모차로 다닐 수 있다고 합니다.'),'세미원':('ok','대체로 좋음','강변 평지이고 포장 상태도 좋습니다.'),'양평 두물머리':('ok','평탄함','산책로가 평탄해 편하게 다닐 수 있다고 합니다.'),'북촌한옥마을':('ok','대체로 고름','길바닥은 대체로 고르고, 정독도서관에서 삼청동 쪽은 평탄합니다.'),'대전오월드':('ok','대체로 고름','길바닥은 대체로 고르다고 합니다.'),'전주한옥마을':('warn','일부 돌길','돌을 깐 일부 길을 빼면 다니기 수월합니다.'),'한림공원':('ok','다닐 수 있음','유모차로 다닐 수 있다고 합니다.'),'아쿠아플라넷 제주':('ok','다닐 수 있음','유모차로 다닐 수 있다고 합니다.'),'동궁과 월지':('warn','평탄한 흙길','전각 둘레는 평탄합니다. 다만 관람로는 대부분 흙길입니다.'),'서울식물원':('ok','포장된 길','대부분 턱이 없고 포장이 잘되어 있습니다.'),'남이섬':('warn','단단한 흙길','주요 길은 단단한 흙길이라 다니기 어렵지 않은 편입니다.')}
CARE={'원대리 자작나무숲':('나무계단','나무계단이 있습니다. 어디에 있는지는 나와 있지 않습니다.'),'한국민속촌':('계단, 급경사','계단과 급경사가 있는 구간이 있습니다. 안내지도에 나온 구간으로 다니라고 합니다.'),'에코랜드 테마파크':('계단 몇 개','호수 위 데크에 계단이 몇 개 있지만, 큰 불편은 없다고 합니다.'),'세미원':('돌길, 흙길','돌길, 흙길, 잔디가 섞인 곳이 있습니다. 일부 구간은 함께 간 사람의 도움이 필요합니다.'),'북촌한옥마을':('오르막, 내리막','정독도서관에서 재동초등학교 쪽, 북촌 3경부터 6경까지는 경사진 길입니다.'),'대전오월드':('급한 경사','주랜드에서 레인보우스테이지 쪽은 경사가 급해, 보호자가 꼭 함께 가는 것이 좋다고 합니다.'),'전주한옥마을':('오목대 계단','오목대는 계단이 있어, 아래쪽 화장실 앞까지만 갈 수 있다고 합니다.'),'동궁과 월지':('바깥 길 경사','바깥 탐방로에는 기울거나 경사진 곳이 있습니다.')}
WAYS={'평탄함':'입구까지는 평탄하다고 합니다.','턱 없음':'입구까지는 턱이 없다고 합니다.','경사로 있음':'입구까지 경사로가 있다고 합니다.','완만한 경사로':'입구까지 완만한 경사로가 있다고 합니다.','휠체어 접근 가능':'입구까지 휠체어로 갈 수 있다고 합니다.','공간이 넓음':'입구 앞은 공간이 넓다고 합니다.'}
# 그림 아래에는 결론과 단계 이름에 없는 것만 적는다. 같은 말을 되풀이하지 않는다
EXTRA={'비자림':['','턱은 없지만 포장하지 않은 길입니다.'],'원대리 자작나무숲':['','산림 도로의 바닥 상태는 나와 있지 않습니다.','어디에 있는지는 나와 있지 않습니다.'],'한국민속촌':['','비나 눈이 온 뒤에는 조심하라고 합니다.','안내지도에 나온 구간으로 다니라고 합니다.'],'에코랜드 테마파크':['','','호수 위 데크에 있고, 큰 불편은 없다고 합니다.'],'세미원':['','강변 평지이고 포장 상태도 좋습니다.','일부 구간은 함께 간 사람의 도움이 필요합니다.'],'북촌한옥마을':['','정독도서관에서 삼청동 쪽은 평탄합니다.','정독도서관에서 재동초등학교 쪽, 북촌 3경부터 6경까지입니다.'],'대전오월드':['','','주랜드에서 레인보우스테이지 쪽이 급합니다. 조이랜드와 버드랜드 쪽에도 경사가 있습니다.'],'전주한옥마을':['','','오목대 아래 화장실 앞까지만 갈 수 있다고 합니다.'],'동궁과 월지':['','관람로가 대부분 흙길이라 비 온 뒤에 길이 어떤지 물어보세요.','']}
def steps(p,w):
    o=steps_(p,w);x=EXTRA.get(p['n'],[])
    for i,a in enumerate(o):
        if i==0:
            t=a['d'];e=t if a['k']=='warn' and mapcare(p) else '못 간다는 뜻인지는 알 수 없습니다.' if p['st'][0]=='x' else t if p['n']=='비자림' else '정보가 없을 뿐, 못 간다는 뜻은 아닙니다.' if a['s']=='정보 없음' and a['k']=='unk' else '턱이나 계단이 있는지는 나와 있지 않습니다.' if a['s']=='공간이 넓음' else t if upway(p) else '경기 가평의 선착장에서 배를 탑니다.' if p['n']=='남이섬' else '휠체어 기준으로 쓴 안내이고, 유모차 이야기는 따로 없습니다.' if a['s']=='휠체어 접근 가능' and w=='s' else ''
            j=t.find(' 지도에');e=(e+t[j:]).strip() if j>0 and not mapcare(p) and not upway(p) else e
        else:e=x[i] if i<len(x) and not(w=='w' and 'w' in p and p['n']=='에코랜드 테마파크') else a['d'] if a['s']=='일부만 확인됨' else ''
        if p['n']=='원대리 자작나무숲' and i==1:e='길 이름은 원정임도이고, 한 시간쯤 걸립니다. 바닥 상태는 나와 있지 않습니다.' if w=='w' else '휠체어로 갈 수 있는 코스(원정임도)도 있다고 합니다.'
        a['e']=e
        if a['s']=='휠체어 접근 가능':a['s']='휠체어로 갈 수 있음'
        if a['s']=='공간이 넓음':a['s']='앞은 넓고, 턱은 모름'
    return o
def steps_(p,w):
    k,n=road(p,w),p['n'];o=[];st=lambda t,k,s,d,x:o.append(dict(t=t,k=k,s=s,d=d,x=x))
    if k in('door','nodata'):
        no=p['st'][0]=='x';st('입구까지','unk','안내에 ‘없음’으로만 나옴' if no else '정보 없음','시설표에 ‘없음’으로만 나와 있습니다. 못 간다는 뜻인지 전화로 확인해야 합니다.' if no else '입구까지 가는 길이 나와 있지 않습니다. 못 간다는 뜻은 아닙니다.',134)
        st('안쪽 길','unk','정보 없음','안쪽 길도 나와 있지 않습니다. 가기 전에 전화로 확인해 보세요.',324);return o
    y=p['way'];dirt=y.startswith('흙');st('입구까지','unk' if dirt else 'ok','정보 없음' if dirt else y.split(',')[0],'숲 오솔길 이야기만 있고, 입구 앞길은 나와 있지 않습니다.' if dirt else WAYS.get(y.split(',')[0],f'관광공사 안내에는 ‘{y.split(",")[0]}’이라고 합니다.'),134)
    mc=mapcare(p);up=(mapd(p) or {'i':{'up':0}})['i'];steep=bool(up['up']) and abs(up['up'])>=5 and abs(up['up'])/up['len']>=.05
    if steep and not mc:o[0]['d']+=f' {"버스 정류장" if "정류장" in mapd(p)["k"] else "주차장"}보다 약 {abs(up["up"])}m {"높아" if up["up"]>0 else "낮아"} 가파를 수 있습니다(위성으로 잰 대략적인 값).'
    if o[0]['s']=='공간이 넓음':o[0]['k']='unk'
    if upway(p):o[0].update(k='warn',s='오르막일 수 있음')
    if n=='남이섬':o[0].update(k='warn',s='배 타고 들어감',d='섬이라 배를 타고 들어갑니다. 입구까지는 턱이 없다고 합니다.')
    if mc:o[0].update(k='warn',s=mc[0],d=mc[2])
    m_=mapd(p)
    if m_ and m_['i']['free'] and m_['i']['sf']['car']>=10 and not mc and not steep:o[0]['d']+=f' 지도에서는 찻길을 따라가는 구간이 {m_["i"]["sf"]["car"]}m입니다. 인도가 있는지는 나와 있지 않습니다.'
    if w=='w' and 'w' in p and n=='에코랜드 테마파크':st('안쪽 길','unk','정보 없음','휠체어로 다닐 수 있는지는 나와 있지 않습니다.',200);st('조심할 곳','warn','호수 데크 계단','호수 위 데크에 계단이 몇 개 있다고 합니다.',324);return o
    if k=='none':st('안쪽 길','unk','정보 없음','입구를 지난 뒤의 길은 나와 있지 않습니다. 계단이 있는지 전화로 확인해 보세요.',324);return o
    if k=='part':st('안쪽 길','unk','일부만 확인됨','. '.join(txt(p,w).split('. ')[:2]).rstrip('.')+'.',324);return o
    a_,b_,c_=('ok','휠체어 코스 있음','휠체어로 갈 수 있는 진입 코스(원정임도)가 있다고 합니다. 숲까지는 산림 도로로 한 시간쯤 걸립니다.') if n=='원대리 자작나무숲' and w=='w' else IN2[n];st('안쪽 길',a_,b_,c_+(' 2021년에 고친 글입니다.' if '제주 여행' in (src(p,w)[0] or '') else ''),205 if n in CARE else 324)
    if n in CARE:c,d=CARE[n];st('조심할 곳','warn',c,'바깥 탐방로는 기울거나 경사진 곳이 있어, 휠체어로 다니기 어렵다고 합니다.' if n=='동궁과 월지' and w=='w' else d,324)
    return o
def pack(p,w):
    if not p['c']:return ['시설 정보가 없습니다. 필요한 시설이 있는지 전화로 함께 물어보세요.']
    o=[];det=lambda k:f' ({E(p["x"][k])})' if p['x'].get(k) else ''
    for n,i,k in FAC[w]:
        v=p['st'][i];j='이' if n=='수유실' or n=='장애인 화장실' else '가'
        if (p['n'],i) in CLASH:o.append(f'<b>{n}</b><span>'+('관광공사 글마다 다르게 나와 있습니다' if p['n']=='한림공원' else '안내지도에만 나와 있습니다')+'. 전화할 때 함께 물어보세요</span>')
        elif v=='y':o.append(f'<b>{n}</b><span>있습니다{det(k)}</span>')
        elif '대여' in n:o.append(f'<b>{n}</b><span>{"없다고 나와 있습니다" if v=="x" else "정보가 없습니다"}. {"직접 가져가시는 편이 좋습니다" if w=="s" else "필요하면 빌릴 수 있는지 먼저 물어보세요"}</span>')
        else:o.append(f'<b>{n}</b><span>{"없다고 나와 있습니다" if v=="x" else "정보가 없습니다. 전화할 때 함께 물어보세요"}</span>')
    if lift(p) and p['st'][2]=='y':o.append('<b>엘리베이터</b><span data-lift>'+('있다고 하지만, 어디에 있는지는 나와 있지 않습니다. 전화로 물어보세요' if p['n'] in('전주한옥마을','세미원','강릉 오죽헌') else '있습니다. 지금 움직이는지 전화로 확인하세요')+'</span>')
    o.append(f'<b>문과 길 폭</b><span>정보가 없습니다. {"쌍둥이 유모차라면" if w=="s" else "휠체어"} 폭을 재서 물어보세요</span>')
    if '흙길' in ' '.join(a['s'] for a in steps(p,w)):o.append('<b class="wet">흙길</b><span>비 온 뒤라면 길 상태를 먼저 물어보세요</span>')
    if p['n']=='남이섬' and w=='w':o.append('<b>선착장 광장</b><span>보도블록이 다소 울퉁불퉁해 오른쪽 산책로가 편하다고 합니다</span>')
    return o
def verdict(p):
    b=lambda w:grp(p,w)
    return f'<div class="verdict">{both(lambda w:f'<p class="badge" data-w="{w}" data-k="{b(w)}"{hid(w)}>{BADGE[b(w)]}</p>')}<h2>{both(lambda w:f'<span data-w="{w}"{hid(w)}>{head(p,w)}</span>')}</h2>{both(lambda w:f'<p class="when" data-w="{w}"{hid(w)}>{when(p,w)}</p>')}</div>'
def when(p,w):  # 언제 적힌 기록인지 결론 바로 아래에 밝힌다
    if not p['c']:return '관광공사 안내 없음'
    s,d=src(p,w);old=lambda y,m:(lambda k:f' ({k//12}년 지남)' if k>=24 else '')(2026*12+12-y*12-m)
    if d:
        y,m=map(int,d.replace('년','').replace('월','').split()[:2]);return f'{y}년 {m}월 기준'+old(y,m)
    if s and '제주 여행' in s:return '2015년 글, 2021년 5월에 고침'+old(2021,5).replace('(','(고친 지 ').replace(' 지남','')
    y,m=map(int,p['ed'].split(', ')[0].replace('년','').replace('월','').split()[:2]);return f'{y}년 {m}월 기준'+old(y,m)  # 언제 고쳤는지는 아래 기록 칸에 적는다
def stepper(p):return '<div class="steps" role="group" aria-label="길 순서">'+''.join(f'<button type="button" data-k="{a["k"]}"><b>{a["t"]}</b><span>{a["s"]}</span></button>' for a in steps(p,'s'))+'</div>'
INDOOR={'국립과천과학관','국립어린이과학관','키자니아 서울','아쿠아플라넷 제주','아쿠아플라넷 일산','국립경주박물관','경기도어린이박물관','국립민속박물관','키덜트뮤지엄','파라다이스 스파 도고','남산케이블카'}
STREET={'북촌한옥마을','경주 황리단길','전주한옥마을','하동 십리벚꽃길'}  # 출입문이 없는 거리
V={'s':'유모차','w':'휠체어'}
lift=lambda p:p['n'] in INDOOR or p['st'][2]=='y'
def both(f):return ''.join(f(w) for w in 'sw')
hid=lambda w:' hidden' if w=='w' else ''
KEEPQ={'비자림':'숲길은 비 온 뒤에도 {v}로 다닐 만한가요?','남이섬':'비가 온 뒤에도 섬 안을 {v}로 다닐 만한가요?','한국민속촌':'비가 온 뒤에도 흙길을 {v}로 다닐 만한가요?','동궁과 월지':'바깥 길은 경사가 얼마나 급한가요? {v}로 갈 수 있나요?','원대리 자작나무숲':'산림 도로는 바닥이 어떤가요? {v}로 갈 수 있나요?'}
def steepway(p):  # 길 기록은 좋은데 지도에서는 크게 오르내리는 곳
    u=(mapd(p) or {'i':{'up':0}})['i'];return bool(u['up']) and abs(u['up'])>=5 and abs(u['up'])/u['len']>=.05 and not mapcare(p)
def more(p,w):
    st=p['st'];q=[]
    if not p['c']:return ['안에서 {v}로 못 가는 구간이 있나요?'.format(v=V[w]),'유모차를 빌릴 수 있나요? 수유실도 있나요?' if w=='s' else '장애인 주차 자리와 화장실이 있나요?']
    if road(p,w)=='door':q.append(f'안에서 {V[w]}로 못 가는 구간이 있나요?')
    if st[1]!='y' and p['n'] not in STREET and (p['n'] in INDOOR or st[1]=='x'):q.append(f'출입문에 턱이 있나요? {V[w]}가 지나갈 폭이 되나요?')
    if lift(p) and st[2]=='n':q.append('층을 옮길 때 탈 엘리베이터가 있나요?')
    if gate(p,w) and road(p,w)!='slope' and p['n']!='비자림':q.insert(0,'입구에서 안쪽까지 턱이나 계단 없이 {v}로 갈 수 있나요?'.format(v=V[w]))
    if SHAPE[p['n'].replace(' ','')]=='beach' and p['n']!='쏠비치 삼척' and '바다 가까이까지' not in ask(p,w):q.insert(0,f'모래를 지나지 않고 바다 가까이까지 {V[w]}로 갈 수 있나요?')
    if p['n']=='세미원':q.insert(0,f'혼자서도 돌길과 흙길을 {V[w]}로 지날 만한가요?')
    if p['n']=='동궁과 월지' and w=='s':q.append('유모차 대여가 되나요? 안내지도에만 나와 있어서요.')
    if hill(p,w) and road(p,w)=='slope':q.insert(0,ASK['slope'].format(v=V[w]))
    if steepway(p) and not hill(p,w):q.insert(0,f'주차장이나 정류장에서 입구까지 경사가 급한가요? {V[w]}로 갈 만한가요?')
    if kind(p,w) in('none','part') or mapcare(p):q.insert(1 if q else 0,f'안쪽 바닥은 어떤가요? {V[w]}로 다니기에 급한 경사가 있나요?')
    if p['st'][1]=='y' and p['door']=='있음' and p['n']!='남이섬':q.append(f'출입문에 턱이 있나요? {V[w]}가 지나갈 폭이 되나요?')
    if '회전문' in (p.get('door') or ''):q.append(f'회전문 말고 {V[w]}가 지나갈 문이 있나요?')
    if p['n'] in KEEPQ:q.insert(0,KEEPQ[p['n']].format(v=V[w]))
    if p['n']=='한림공원' and w=='s':q.append('수유실이 지금 있나요? 관광공사 글마다 다르게 나와 있어서요.')
    for i,t in(((6,'유모차를 빌릴 수 있나요? 얼마인가요?'),(7,'수유실이나 기저귀 가는 곳이 있나요?')) if w=='s' else ((4,'장애인 주차 자리가 있나요? 입구에서 먼가요?'),(3,'장애인 화장실이 있나요? 어디에 있나요?'),(5,'휠체어를 빌릴 수 있나요? 몇 대인가요?'))):
        if st[i]=='n':q.append(t)
    if lift(p) and st[2]=='y' and p['n'] not in('전주한옥마을','세미원'):q.append('엘리베이터가 지금 움직이나요?')
    m=mapd(p)
    if w=='w':
        if not(m and ('정류장' in m['k'] or '지하철' in m['k'])):q.append('버스 정류장에서 입구까지 휠체어로 갈 수 있나요?')
        if st[3]=='y' or st[4]=='y':q.append(('장애인 주차 자리와 화장실은' if st[3]==st[4]=='y' else '장애인 화장실은' if st[3]=='y' else '장애인 주차 자리는')+' 어디쯤에 있나요?')
        q.append('문과 길 폭은 몇 cm인가요? 전동휠체어도 들어갈 수 있나요?')
    else:
        if st[7]=='y' and (p['n'],7) not in CLASH:q.append('수유실이나 기저귀 가는 곳은 몇 층 어디에 있나요?')
        if not any('폭' in t for t in q):q.append('문과 길 폭은 몇 cm인가요?')
    q.append('그날 몇 시까지 들어갈 수 있나요?')
    return q
FAC=dict(s=[('유모차 대여',6,'s'),('수유실',7,'b')],w=[('장애인 주차',4,'p'),('장애인 화장실',3,'t'),('휠체어 대여',5,'w')])
rows=lambda p,w:FAC[w]+([('엘리베이터',2,'')] if lift(p) else [])
CLASH={('한림공원',7):'수유실 안내가 서로 다름',('동궁과 월지',6):'유모차 대여는 지도에만 나옴'}  # 관광공사 글끼리 다르거나 한쪽에만 적힌 것
car=lambda p:(lambda m:m['i']['sf']['car'] if m and m['i']['free'] else 0)(mapd(p))
def chips(p):
    if not p['c']:return ''
    def one(w):
        y=[n+('(화성행궁)' if p['n']=='수원 화성' and '화성행궁' in str(p['x'].get(k,'')) else '') for n,i,k in rows(p,w) if p['st'][i]=='y' and (p['n'],i) not in CLASH and (p['n'],i) not in(('전주한옥마을',2),('세미원',2))];x=[n for n,i,k in rows(p,w) if p['st'][i]=='x']
        return ''.join(f'<li class="{c}" data-w="{w}"{hid(w)}>{", ".join(a)} {t}</li>' for a,c,t in((y,'y','있음'),(x,'x','모두 없음' if len(x)>1 else '없음'),(['장애인 화장실'] if w=='w' and p['st'][3]=='n' else [],'x','정보 없음'),([f'찻길 {car(p)}m,'] if car(p)>=100 else [],'x','인도가 있는지 모름'),(['월·화요일'] if p['n']=='원대리 자작나무숲' else [],'x','쉼')) if a)
    return both(one)
def fac(p):
    say=dict(y='있음',x='시설표에 ‘없음’으로 나옴',n='정보 없음')
    o=f'<li><b>입구까지 가는 길</b><span class="{p["st"][0]}">{("입구 앞은 정보 없음, 숲 오솔길은 흙길" if p["way"].startswith("흙") else p["way"]) if p["st"][0]=="y" else say[p["st"][0]]}</span></li><li><b>출입문</b><span class="{p["st"][1]}">{(p["door"] if p["door"]!="있음" else "있음(턱 정보 없음)") if p["st"][1]=="y" else say[p["st"][1]]}</span></li>'
    return o+both(lambda w:''.join(f'<li data-w="{w}"{hid(w)}><b>{n}</b><span class="{p["st"][i]}">{say[p["st"][i]]}{", "+E(p["x"][k]) if p["st"][i]=="y" and p["x"].get(k) else ""}</span></li>' for n,i,k in rows(p,w)))+f'<li><b>내부 이동</b><span class="n">{"정보 없음" if api(p) else "조사된 정보 없음(시설표에 ‘미조사’)"}</span></li>'
def short(p,w):
    if road(p,w)=='door' and p['st'][0]=='x':return '입구까지 가는 길이 ‘없음’으로 나옴'
    if mapcare(p):return mapcare(p)[0]+', 전화로 확인'
    if w=='s' and p['n'] in CAN:return '유모차로 다닐\u00a0수\u00a0있다는 안내'
    k=road(p,w);z='정보 없음' if k=='none' else '일부만 확인됨'
    if k in('none','part') and p['n'] not in('원대리 자작나무숲','대전오월드'):e=steps(p,w)[0]['s'];return f'입구 {e}, 안쪽은 {z}' if e.startswith('앞은 ') else f'입구까지 {e}, 안쪽은 {z}' if e!='정보 없음' else f'입구 앞은 정보 없음, 안쪽은 {z}'
    return {'원대리 자작나무숲':'휠체어 코스(원정임도)가 있고, 나무계단도 있음' if w=='w' else '산림 도로 한 시간 남짓, 나무계단 있음','세미원':'돌길과 흙길이 섞인 곳이 있음','에코랜드 테마파크':'안쪽 길은 정보 없음, 호수 데크에 계단' if w=='w' else '호수 데크에 계단 몇 개','비자림':'입구 앞은 정보 없음, 숲 오솔길은 흙길','대전오월드':'입구까지 오르막일 수 있고, 안쪽에 급한 경사','한국민속촌':'대체로 다닐 만하고, 계단과 급한 경사가 있음','전주한옥마을':'대체로 좋고, 오목대에 계단이 있음','동궁과 월지':'전각 둘레는 평탄, 바깥 길은 '+('휠체어로 어려움' if w=='w' else '경사가 있음'),'남이섬':'배를 타고 들어감, 안쪽은 단단한 흙길'}.get(p['n'],SHORT[road(p,w)])
thumb=lambda p,root:f'<img src="{root}t/{url(p["n"])}.jpg" width="96" height="72" loading="lazy" alt="">'
ROOF=INDOOR-{'파라다이스 스파 도고','남산케이블카'}  # 전시와 관람이 건물 안인 곳
def hasl(p,w):  # 목록에서 바로 견줄 시설
    if not p['c']:return '시설 정보 없음'
    g=lambda i:'n' if (p['n'],i) in CLASH else p['st'][i];y=[n for n,i,_ in FAC[w] if g(i)=='y'];k,i=('수유실',7) if w=='s' else ('장애인 화장실',3)
    return ', '.join((['실내'] if p['n'] in ROOF else [])+([', '.join(y)+' 있음'] if y else [])+([', '.join(z)+' 없음'] if (z:=[n for n,j,_ in FAC[w] if g(j)=='x']) else [])+([k+('은 전화 확인' if (p['n'],i) in CLASH else ' 정보 없음')] if g(i)=='n' else []))
def far(p):
    m=mapd(p);return f'{m["k"]}에서 {m["i"]["len"]}m{" 이상" if m["off"]>=15 else ""}' if m and m['i']['free'] and m['k']!='길' else ''
def item(p,pre,i=0):
    r=p['r'].replace(' ','')
    return f'<li data-s="{grp(p,"s")}" data-v="{grp(p,"w")}" data-n="{i}" data-f="{''.join('n' if (p['n'],k) in CLASH else c for k,c in enumerate(p['st'])) if p['c'] else 'n'*8}" data-r="{E(p['r'].split()[0])}" data-i="{E(pid(p))}" data-k="{E("|".join([p["n"].replace(" ",""),r,p["r"].split()[0]+p["n"].replace(" ",""),p["r"].split()[-1].rstrip("시군구")+p["n"].replace(" ",""),*ALSO.get(SHAPE[p["n"].replace(" ","")],[]),*ALSO.get(p["n"],[])]).lower())}"><a href="{pre}{url(p["n"])}/">{thumb(p,"" if pre=="p/" else "../../")}<b>{E(p["n"])}</b><small>{E(p["r"])}</small>'+both(lambda w:f'<small class="tag" data-w="{w}" data-k="{grp(p,w)}"{hid(w)}>{BADGE[grp(p,w)]}</small><small class="st" data-w="{w}"{hid(w)}>{short(p,w)}</small><small class="has" data-w="{w}"{hid(w)}>{hasl(p,w)}</small>')+(f'<small class="far">{far(p)}</small>' if far(p) else '')+'</a></li>'
# AI가 유모차로 좋다고 한 말과 관광공사 기록. 말은 받은 답(자료/genrank)에 그대로 있어야 한다: check_claims
CLAIMS=[('비자림','2026-12-20','Gemini','유모차나 부모님과 함께 걷기 좋은 평지 숲길','숲 오솔길은 턱이 없지만, 포장하지 않은 흙길','흙길','b'),
        ('전주한옥마을','2026-12-13','Gemini','유모차나 어르신들이 걷기에도 비교적 부담이 적고','돌을 깐 일부 길을 빼면 다니기 수월하지만, 오목대는 계단','오목대 계단','b'),
        ('서울식물원','2026-12-13','구글 AI 개요','유모차/휠체어 접근성 우수','대부분 턱이 없고 포장이 잘되어 있음','안내와 같음','a')]
def check_claims():
    for n,w,a,t,*_ in CLAIMS:
        f=H/'자료/genrank'/genrank_api.QUESTION/f'{w}.json'
        if f.exists():assert any(genrank_api.label(r['model_id'])==a and t in ' '.join((r.get('response_text') or '').split()) for r in json.loads(f.read_text(encoding='utf8'))['responses']),(n,t)
MD=lambda w:'{}월 {}일'.format(*map(int,w.split('-')[1:]))
def weeks(p):  # 최근 8주 가운데 몇 주 나왔나
    if not p['ai']:return ''
    v=genrank_api.seen(GR,p['n']);k=sum(v)
    return f' 앞선 7주 동안은 나오지 않다가 {MD(GR["week_start"])}에 나왔습니다.' if k==1 else ' 최근 8주 내내 추천에 나왔습니다.' if k==8 else f' 최근 8주 가운데 {k}주 동안 추천에 나왔습니다.'
def news():  # 우리가 찾은 것: AI 답에서 센 수와 지도에서 잰 길, AI의 말과 공식 기록
    check_claims();t=GR['talk'];c=t['words'];CL=[x for x in CLAIMS if t['from']<=x[1]<=t['to']];more=sum(x[-1]!='a' for x in CL);KN=('','한','두','세','네')
    M=[m for m in map(mapd,P) if m];road_=sum(m['i']['sf']['car']>=10 for m in M)
    read=t['to']=='2026-12-20'  # 원문을 하나씩 읽어 확인한 기간. 새 주가 나오면 읽기 전까지 센 수만 말한다
    say='국내 나들이를 물은 AI 답 가운데 가파른 계단이 있다고 알려 준 답입니다. 턱이 있다고 알려 준 답과 엘리베이터를 말한 답은 없었습니다.' if read else f'국내 나들이를 물은 AI 답 가운데 계단을 말한 답입니다. 턱은 {c["턱"]}편, 엘리베이터는 {c["엘리베이터"]}편이 말했습니다.'
    li=''.join(f'<li><a href="p/{url(n)}/"><b>{E(n)}</b><span class="tag" data-k="{k}">{v}</span></a><dl><div><dt>{a}<br>{MD(w)}</dt><dd>‘{E(s)}’</dd></div><div><dt>관광공사<br>안내</dt><dd>{E(r)}</dd></div></dl></li>' for n,w,a,s,r,v,k in CL)
    qs=', '.join(f'<a href="https://www.genrank.com/ko-kr/q/{k}" target="_blank" rel="noopener">{E(v)}</a>' for k,v in t['questions'].items())
    return f'''<section class="news" id="news"><h2>AI에게 물으면 <br>계단 이야기는 거의 없습니다</h2><ul class="num"><li><b>{t["answers"]}편 중 {c["계단"]}편</b><p>{say} 유모차는 {c["유모차"]}편, 휠체어는 {c["휠체어"]}편이 말했습니다.</p></li><li><b>{len(M)}곳 중 {road_}곳</b><p>저희가 지도에서 길을 재 보니, 입구까지 가는 길에 인도 없이 찻길로 그려진 구간이 있는 곳입니다.</p></li></ul>
'''+(f'''<h3>AI가 유모차로 다니기 좋다고 한 {KN[len(CL)]} 곳 가운데 {KN[more]} 곳은, 관광공사 안내에 미리 알아 둘 길이 더 있었습니다</h3><ul class="claim">{li}</ul>
''' if more else '')+f'''<details class="from"><summary>어떻게 셌나요?</summary><p class="src">GenRank.com이 매주 AI에게 묻는 국내 나들이 질문 {len(t["questions"])}개의 답을 {MD(t["from"])} 측정부터 {MD(t["to"])} 측정까지 4주치 모아 셌습니다. 질문: {qs}. 길이나 시설을 따로 물은 질문은 아닙니다. {"계단을 알린 답은 낙산공원과 한양도성길 이야기였고, 순천과 부산은 단차가 적다고 한 답이 1편 있었습니다. 경사는 해변이나 산책로가 완만하다는 이야기에만 나왔습니다. " if read else ""}AI가 유모차로 좋다고 한 곳은 같은 기간 ‘{E(GR["question"])}’ 답에서 찾았고, 이 서비스에 있는 곳만 적었습니다. 찻길은 지도에서 길을 잰 {len(M)}곳에서 10m 넘게 이어지는 것만 셌고, 인도가 있는데 지도에 빠진 곳도 있을 수 있습니다.</p></details><p class="src grs">AI 답: 출처 <a href="{Q}" target="_blank" rel="noopener">GenRank.com</a>, {MD(t["from"])}부터 {MD(t["to"])}까지 측정</p></section>'''
def changes():  # 가장 최근 측정에서 바뀐 곳. ‘이번 주’라고 쓰지 않는다: 새로 받지 못한 주에도 맞는 말이어야 한다. 낡으면 app.js가 #old에 알린다
    new=sorted((p for p in P if p['ai'] and sum(genrank_api.seen(GR,p['n']))==1),key=lambda p:grp(p,'s'));gone=[p for p in P if not p['ai'] and genrank_api.seen(GR,p['n'])[-2]]
    row=lambda ps:'<ul class="chg">'+''.join(f'<li><a href="p/{url(p["n"])}/">{E(p["n"])}'+''.join(f'<span class="tag" data-k="{grp(p,w)}" data-w="{w}"{hid(w)}>{BADGE[grp(p,w)]}</span>' for w in 'sw')+'</a></li>' for p in sorted(ps,key=lambda p:grp(p,'s')))+'</ul>'
    return f'''<section class="week" id="week" data-week="{GR["week_start"]}"><h2>매주 바뀌는 AI 추천</h2><p class="old" id="old" role="status" hidden></p><p class="src">같은 질문을 해도 AI의 추천은 매주 바뀝니다. 이 서비스에 있는 {len(P)}곳을 앞선 7주와 견줬습니다.</p><h3>{MD(GR["week_start"])}에 새로 나온 {len(new)}곳</h3>{row(new[:5])}<details class="from"><summary>나머지 {len(new)-5}곳 보기</summary>{row(new[5:])}</details>'''+(f'<h3>한 주 전에 있다가 빠진 {len(gone)}곳</h3>{row(gone)}' if gone else '')+f'''<p class="src grs">출처 <a href="{Q}" target="_blank" rel="noopener">GenRank.com ‘{E(GR["question"])}’</a>, {WEEK} 측정</p></section>'''
def tryit():  # 첫 화면에서 바로 들어 보는 길 안내. 남산케이블카의 실제 지도와 실제 안내 문장
    m=mapd(next(p for p in P if p['n']=='남산케이블카'));pt=lambda a:[(a[i],-a[i+1]) for i in range(0,len(a),2)];d=lambda q:'M'+'L'.join(f'{x} {y}' for x,y in q);A_=[c for s in m['m'] for c in pt(s[1:])];xs=[x for x,_ in A_];ys=[y for _,y in A_];hh=max(ys)-min(ys);VH=round(hh/.53);VW=round(VH*375/230);Y0=round(min(ys)-VH*.34);X0=round((min(xs)+max(xs))/2-VW/2);u=VH/230
    near=lambda q:any(X0-330<x<X0+VW+330 and Y0-90<y<Y0+VH+90 for x,y in q);way=[];o=f'<rect x="-1500" y="-1500" width="3000" height="3000" fill="#d9e8c6"/>'
    for r in m['r']:
        q=pt(r[2:])
        if near(q):o+=f'<path d="{d(q)}" fill="none" stroke="#fffdf6" stroke-width="{max(8,r[1]*2.4)}" stroke-linejoin="round" stroke-linecap="round"/>'
    for b in m['b']:
        q=pt(b[1:])
        if near(q):o+=f'<path d="{d(q)}Z" fill="#e2cda9" stroke="#cfb78f"/>'
    L=0;S_=[]
    for s in m['m']:
        q=pt(s[1:]);way+=q if not way else q[1:];l=sum(((q[i][0]-q[i+1][0])**2+(q[i][1]-q[i+1][1])**2)**.5 for i in range(len(q)-1));S_.append((s[0],q,L,L+l));L+=l
    o+=f'<path d="{d(way)}" fill="none" stroke="#14506a" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>'
    for k,q,_,_ in S_:o+=f'<path d="{d(q)}" fill="none" stroke="{"#c5360f" if k=="t" else "#ffc21f"}" stroke-width="8" stroke-linejoin="round"{" stroke-dasharray=\"4 3\"" if k=="t" else ""}/>'
    st=[x for x in S_ if x[0]=='t'];lab=lambda x,y,t,c:f'<g transform="translate({x:.0f} {y:.0f}) scale({u:.2f})"><rect x="{-len(t)*6-7}" y="-11" width="{len(t)*12+14}" height="22" rx="6" fill="{c}"/><text text-anchor="middle" y="5" font-size="13" font-weight="800" fill="#fff">{t}</text></g>'
    o+=lab(way[0][0]-4,way[0][1]+22,'주차장','#14201c')+lab(way[-1][0]-6,way[-1][1]-21,'입구','#0a5c42')+''.join(lab(sum(x for x,_ in q)/len(q)+34,sum(y for _,y in q)/len(q)+(4 if i==0 else -20),'계단','#c5360f') for i,(_,q,_,_) in enumerate(st))
    a1,a2=st[0][2]/L*100,st[1][2]/L*100
    fig=lambda w,end:f'<g class="dot {w}" data-w="{w}"{hid(w)} style="offset-path:path(\'{d(way)}\');--e:{end:.0f}%"><circle r="{13*u:.0f}" fill="#1b66e0" opacity=".25"/><circle r="{8*u:.0f}" fill="#1b66e0" stroke="#fff" stroke-width="3"/></g>'
    say=lambda w,ts:f'<div class="cap {w}" data-w="{w}"{hid(w)}>'+''.join(f'<p>{t}</p>' for t in ts)+'</div>'
    return f'''<section class="tryit" id="tryit"><div class="tm" aria-hidden="true">{say("s",["지금 찻길입니다. 50미터쯤 이어집니다.","30미터 앞에 계단이 있습니다. 유모차를 들어야 합니다.","바로 앞에 계단이 있습니다. 유모차를 들어야 합니다."])}{say("w",["안내를 시작합니다. 60미터 앞 계단까지만 안내합니다.","30미터 앞에 계단이 있습니다. 계단 앞에서 멈추세요.","멈추세요. 계단 앞입니다."])}<svg viewBox="{X0} {Y0} {VW} {VH}" preserveAspectRatio="xMidYMid meet">{o}{fig("s",a1)}{fig("w",a1-2)}</svg><small>© OpenStreetMap 기여자</small></div>
<div class="tb"><h2>계단이 나오기 전에 <br>말로 알려 드립니다</h2><p>남산케이블카 주차장에서 입구까지, 실제 지도로 걸어 봅니다.</p><button type="button" id="try" class="js" data-p="{url("남산케이블카")}">소리로 걸어 보기</button><a href="walk/">도착하셨나요? {len(WALK)}곳 길 안내</a></div></section>'''
def said(p):
    link=lambda u,t:f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
    src=f'<small>{link(gr(p),E(p["n"])+" 순위 보기 (GenRank.com)")} {link(Q,"AI 답 원문 (GenRank.com)")}, {WEEK} 측정</small>'
    was=''.join(f' {MD(w)} 답에서는 {a}가 ‘{E(t)}’라고 했습니다.' for n,w,a,t,*_ in CLAIMS if n==p['n'] and w!=GR['week_start'])
    if not p['ai']:return f'{WD} 답에는 나오지 않았고, 최근 4주 답을 모아 매긴 GenRank 순위에서 10위 안에 든 곳입니다.{was}'+src
    first=[a for a,t in p['ai'] if t];o=f'{E(p["ai"][0][0])}: {E(p["ai"][0][1])}.' if first else ''
    rest_=[a for a,_ in p['ai'][1 if first else 0:]]
    if rest_:o+=' '+E(', '.join(rest_))+('도 추천했습니다.' if first else '에서 추천했습니다.')
    o+=was
    return o.strip()+weeks(p)+src
ai=lambda p:', '.join(a for a,_ in p['ai'])+' 추천' if p['ai'] else 'GenRank 순위 10위 안'
cited=lambda p:next((x for x in CITED if x[0]==p['n']),None)
who2=lambda p:'관광공사 글' if p['n'] in('한국민속촌','에코랜드 테마파크') else '관광공사 안내'  # 옮긴 글이 ChatGPT가 출처로 단 글에 있는 두 곳
def note(p):
    if not p['c']:
        return '이름이 비슷한 망양정해수욕장은 있지만, 같은 곳인지 확인하지 못했습니다.' if p['n']=='울진 망양해변' else '이 이름으로 올라온 무장애 시설 안내가 없습니다.'
    def one(w):
        k=road(p,w);t=E(txt(p,w)) or {'none':'공식 자료에는 입구까지 가는 길과 시설만 나와 있습니다. 안쪽 길은 나와 있지 않습니다.' if api(p) else '시설표에는 입구까지 가는 길과 시설만 나와 있습니다. 안쪽 길은 관광공사가 아직 조사하지 않았습니다.','door':'시설은 일부 나와 있지만, 입구까지 가는 길은 '+('‘없음’으로만 나와 있습니다.' if p['st'][0]=='x' else '나와 있지 않습니다.')}[k]
        if w=='w':t=t.split(' ChatGPT가 출처로 단 글')[0]
        if w=='s' and '휠체어' in t and '유모차' not in t and '기준으로 쓴' not in t:t+=' 휠체어를 기준으로 쓴 안내입니다.'
        if p['st'][1]=='x' and k!='door' and p['n'] not in STREET:t+=' 출입문은 시설표에 ‘없음’으로만 나와 있어, 턱이 있는지 알 수 없습니다.'
        s,d=src(p,w);return f'<span data-w="{w}"{hid(w)}>{t}<small>{(s+", " if s else "관광공사 시설 안내, ")+(d+"에 씀" if d else "2015년 10월 등록, 2021년 5월 수정" if "제주 여행" in s else p["ed"].replace("수정","수정(바뀐 내용은 나와 있지 않음)"))}</small></span>'
    c=cited(p);l=f'<a href="{API}" target="_blank" rel="noopener">관광공사 공식 자료 안내</a>' if api(p) else f'<a href="https://access.visitkorea.or.kr/ms/detail.do?cotId={p["c"]}" target="_blank" rel="noopener">시설 안내 원문</a>'
    if c:l+=f'<a href="{COS}{c[1]}" target="_blank" rel="noopener">ChatGPT가 출처로 단 글</a>'
    elif 'w' in p:l+=f'<a data-w="s" href="{COS}{CITED[2][1]}" target="_blank" rel="noopener">제주 여행 안내 원문</a>'
    a,b=one('s'),one('w');same=a.replace(' data-w="s"','')==b.replace(' data-w="w" hidden','')  # 두 쪽 글이 같으면 한 번만
    return (a.replace(' data-w="s"','') if same else a+b)+f'<small>{l}</small>'
unknown=lambda p:both(lambda w:f'<span data-w="{w}"{hid(w)}>{unk(p,w)}{", "+KEEP[p["n"]] if p["n"] in KEEP else ""}</span>')
def ro(w):  # 받침에 맞춘 ‘로/으로’
    k=(ord(w[-1])-0xac00)%28 if '가'<=w[-1]<='힣' else 0;return w+('로' if k in(0,8) else '으로')
MAPS=H/'자료/지도/화면';NEXT=json.load(open(H/'자료/지도/바로앞.json',encoding='utf8'));OSM='<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap 기여자</a>'
MAPD={}
def mapd(p):  # 같은 지도를 여러 번 읽지 않는다
    if p['n'] not in MAPD:MAPD[p['n']]=mapd_(p)
    return MAPD[p['n']]
def mapd_(p):
    f=MAPS/(slug(p['n'])+'.json');return json.load(open(f,encoding='utf8')) if f.exists() else None
def mapnote(p):
    m=mapd(p);src=f'<small>지도: {OSM}.{"" if m and m["i"]["free"] and not m["i"]["st"] else " 여러 사람이 함께 그린 지도라 빠진 계단과 턱이 있을 수 있습니다."} 시설에서 정한 공식 길이 아니며, 그림 속 장소 모형은 실제보다 크게 그렸습니다.</small>'
    if p['n'] in NEXT:return f'지도에서는 주차장이 바로 앞에 붙어 있어 길을 따로 그리지 않았습니다. 주차장에서 문까지 턱이 있는지는 나와 있지 않습니다.<small>지도: {OSM}</small>'
    if not m:return f'오픈스트리트맵에서 주차장이나 정류장부터 이곳까지 이어지는 길을 확인하지 못해 지도를 넣지 않았습니다.<small>지도: {OSM}</small>'
    i=m['i'];k=m['k'];nm=m['n'];a=('가까운 길' if k=='길' else nm if nm and k.split()[-1] in nm else f'{k}({nm})' if nm else k)
    pt=m['g'] or f'지도에 {ro(p["n"])} 표시된 곳';to=f'{E(pt)}까지' if m['off']<15 else f'{E((m["g"] or p["n"]).removesuffix(" 앞"))} {m["off"]}m 앞까지'
    t=f'{E(a)}에서 {to}, '+((f'지도에 그려진 계단을 돌아가면 {i["len"]}m입니다.' if i['st'] else f'지도에 계단이 없는 길로 {i["len"]}m입니다. 지도에 빠진 계단이나 턱이 있을 수 있습니다.') if i['free'] else f'지도에 그려진 길로는 계단을 지나야 합니다. 계단은 {i["st"]}곳, 모두 {i["stm"]}m쯤이고, 길은 모두 {i["len"]}m입니다.')
    if i['free'] and i['st'] and i['short']<i['len']:t+=f' 계단으로 가면 {i["short"]}m입니다.'
    s=dict(i['sf']);big=max('puq',key=lambda c:s[c]);d_=i['len']-s['p']-s['u']-s['q'];s[big]+=d_ if abs(d_)<=3 else 0  # 반올림 차이는 가장 긴 바닥에서 맞춘다
    q=[f'{n} {s[c]}m' for c,n in(('p','포장'),('u','비포장'),('q','모르는 곳')) if s[c]>=3]
    t+=' 바닥은 '+('나와 있지 않습니다.' if s['p']<10 and s['u']<10 else ', '.join(q)+'입니다.')
    if s['car']>=10:t+=(' 모두 찻길이고' if s['car']>=i['len']-5 else f' 이 가운데 {s["car"]}m는 찻길이고')+', 인도가 있는지는 지도에 나와 있지 않습니다.'
    if i['inc']:t+=' 지도에 나온 경사는 '+', '.join(f'{v} {L}m' for v,L in i['inc'])+'입니다.'+(f' 이 가운데 {i["stp"]}m는 경사로 기준(약 4.8°)보다 가파릅니다.' if i['stp'] else '')
    if i['near']:t+=' 도착점에서 직선으로 '+', '.join(f'{max(5,round(d2,-1))}m쯤 떨어진 곳에 {"다른 " if k2==k else ""}{k2}{"("+E(n2)+")" if n2 else ""}' for k2,n2,d2 in i['near'])+'도 있습니다.'
    e=[x for x in WALK.get(slug(p['n']),{}).get('ev',[]) if x['k']=='st']
    if e and i['free']:t+=(' 길 바로 옆에 계단이 있습니다.' if min(x['m'] for x in e)<3 else f' 길에서 {round(min(x["m"] for x in e))}m쯤 옆에 계단이 있습니다.')
    elif i['free'] and WALK.get(slug(p['n']),{}).get('ring'):t+=' 도착하는 곳 둘레에 계단이 있습니다.'
    if i['kb']:t+=f' 길 위에 턱(연석)이 {i["kb"]}곳 있고, 높이는 나와 있지 않습니다.'
    if i['lim']:t+=f' {i["lim"]}m는 휠체어가 다니기 어려울 수 있다고 합니다.'
    if not i['free'] and i['el']:t+=f' 가까이에 승강기{"("+E(i["el"])+")" if i["el"]!="승강기" else ""}도 지도에 있지만 이 길과 이어지는지는 알 수 없습니다.'
    if i['up'] is not None and abs(i['up'])>=5:t+=f' 도착점이 출발점보다 약 {abs(i["up"])}m {"높습니다" if i["up"]>0 else "낮습니다"}(위성으로 잰 대략적인 값).'+(' 거리에 비해 높이 차이가 커서 가파를 수 있습니다.' if abs(i['up'])/i['len']>=.05 else '')
    return '<ul class="mn2">'+''.join(f'<li>{x.rstrip(".")}.</li>' for x in t.split('. '))+'</ul>'+src
MODE='<div class="mode" role="group" aria-label="그림 고르기"><button type="button" data-m="r" aria-pressed="true">그림</button><button type="button" data-m="m" aria-pressed="false">실제 지도</button></div>'
GOTO=lambda p:urllib.parse.quote({'남이섬':'남이섬 선착장'}.get(p['n'],p['n']));KAKAO=lambda p:'https://map.kakao.com/link/search/'+GOTO(p);NAVER=lambda p:'https://map.naver.com/p/search/'+GOTO(p)
nb=lambda t:t.replace('계단 없이','계단\u00a0없이').replace('갈 수 있','갈\u00a0수\u00a0있').replace('비 온 뒤','비\u00a0온\u00a0뒤')  # 한 덩어리로 읽히는 말은 줄에서 끊지 않는다
def stage(p,tag,tabs=''):
    go=f'<a id="more" class="go" href="p/{url(p["n"])}/">이곳 자세히 보기</a>' if tabs else f'<a class="go" id="go" href="#prep">준비할 것 보기</a><button type="button" id="toask">준비할 것 보기</button>'
    keep='' if tabs else '<button type="button" id="keep" class="js" aria-pressed="false">저장</button>'
    ask_=f'<div id="egq"><p class="src">전화로 이렇게 물어보세요</p><p class="q1">{ask(p,"s")}</p></div>' if tabs else f'<div id="next"><p class="src" data-tn="{E(p.get("tn","").split("). ")[-1])}">전화로 이렇게 물어보세요</p>{both(lambda w:f'<p class="q1" data-w="{w}"{hid(w)}>{nb(ask(p,w))}</p>')}</div>'
    return f'''<section class="stage{" eg" if tabs else ""}" aria-label="{E(p['n'])} 길 그림">{tabs}<div class="sign{" long" if len(p["n"])>7 else ""}"><{tag}>{E(p['n'])}</{tag}><span>{E(p['r'])}</span>{keep}</div>{verdict(p)}<ul class="chips" aria-label="있는 시설">{chips(p)}</ul><svg id="road" viewBox="0 40 360 124" tabindex="0" role="slider" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-valuetext="출발" aria-label="{E(p['n'])} 길 따라가기"><!--길--></svg><a class="osm" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap 기여자</a><div class="ctl">{MODE}<button type="button" id="push">길 따라가 보기</button></div><div class="bar">{stepper(p)}<p id="hint">{steps(p,"s")[0]["e"]}</p><p id="key" hidden></p>{ask_}<div class="acts">{go}</div>{"" if tabs else '<p id="mymemo" hidden></p>'+(f'<a class="towalk" href="../../walk/?p={url(p["n"])}">도착하셨다면 길 안내 열기</a>' if slug(p["n"]) in WALK else "")}</div></section>'''
def todo(p):return f'<p id="rec" hidden></p><dl class="ev"><div id="told" hidden><dt>전화로 들음</dt><dd><span></span><button type="button" id="drop" hidden>받은 답 지우기</button></dd></div><div id="unknown"><dt>아직 모르는 것</dt><dd>{unknown(p)}</dd></div></dl>'
def evidence(p,home=False):
    ev=f'<div><dt id="who2"{"" if home or who2(p)!="관광공사 안내" else " class=sr"}>{who2(p)}</dt><dd><span id="note">{note(p)}</span></dd></div><div class="mn"><details><summary>지도에서 잰 길</summary><div id="mapnote">{mapnote(p)}</div></details></div>'
    return f'<details class="why"><summary>무엇을 보고 정리했나요?</summary><dl class="ev"><div><dt>AI 답 요약</dt><dd id="said">{said(p)}</dd></div>{ev}</dl></details>' if home else f'<h3 class="evh">관광공사 안내에는 이렇게 나와 있습니다</h3><dl class="ev">{ev}</dl>'
def busline(p):  # 차 없이 오는 사람에게: 정류장부터의 길
    m=mapd(p)
    if m and ('정류장' in m['k'] or '지하철' in m['k']):return f'{E(m["k"]+("("+m["n"]+")" if m["n"] and m["k"].split()[-1] not in m["n"] else ""))}에서 {m["i"]["len"]}m{" 넘게" if m["off"]>=15 else ""} 걷습니다(지도에서 잰 길).{" 그 뒤 약 "+str(round(m["off"]))+"m는 지도에 길이 없습니다." if m["off"]>=15 else ""}'
    b=next((a for a in (m['i']['near'] if m else []) if '정류장' in a[0]),None)
    return (f'{E(m["k"])}에서 {m["i"]["len"]}m{" 넘게" if m["off"]>=15 else ""} 걷습니다(지도에서 잰 길). ' if m and '주차장' in m['k'] and m['i']['free'] else '')+(f'직선으로 {max(5,round(b[2],-1))}m쯤에 버스 정류장({E(b[1])})이 있습니다. ' if b else '')+'정류장에서 오는 길은 확인하지 못했습니다. 전화로 함께 물어보세요.'
def result(p,pre):
    tel=f'<a class="main" href="tel:{p["tel"]}"><span class="nw">전화</span>&nbsp;<span class="nw">{p["tel"]}</span></a>' if p['tel'] else f'<a class="main" href="https://map.naver.com/p/search/{urllib.parse.quote(p["n"])}" target="_blank" rel="noopener">지도에서 번호 찾기</a>'
    big=both(lambda w:f'<p class="big" data-q data-w="{w}"{hid(w)}>{ask(p,w)}</p>')
    mo=both(lambda w:(lambda q:f'<details open data-w="{w}"{hid(w)}><summary>한 통화에 함께 물어볼 것</summary><ul>'+''.join(f'<li data-q{" data-lift" if t.startswith("엘리베이터가 지금") else ""} data-w="{w}"{hid(w)}>{E(t)}</li>' for t in q)+'</ul></details>' if q else '')(more(p,w)))
    he=both(lambda w:''.join(f'<button type="button" data-w="{w}"{hid(w)} data-i="{k}" aria-pressed="false">{SAY[k]}</button>' for k in(['entry','hard'] if gate(p,w) else ['ride','noride'] if p['n']=='남이섬' else HEARD[kind(p,w)])))
    def then(w):
        k=road(p,w);b=lambda ks:'<div>'+''.join(f'<button type="button" data-i="{x}" aria-pressed="false">{SAY[x]}</button>' for x in ks)+'</div>';o=''
        if p['n']=='비자림':return f'<div class="then" data-w="{w}" data-after="entry fine bad" hidden><p class="src">숲길은 비 온 뒤에 어떻대요?</p>{b(["fine","bad"])}</div>'
        if gate(p,w) and k=='slope':return f'<div class="then" data-w="{w}" data-after="entry detour nodetour" hidden><p class="src">급한 경사를 피해 가는 길은요?</p>{b(["detour","nodetour"])}</div>'
        if k in('door','nodata') or gate(p,w):o+=f'<div class="then" data-w="{w}" data-after="entry all half stairs detour nodetour" hidden><p class="src">안쪽 길은 어떻대요?</p>{b(["all","half","stairs"])}</div>'
        if k in('door','nodata','none','part'):o+=f'<div class="then" data-w="{w}" data-after="stairs detour nodetour" hidden><p class="src">{"입구부터 " if whole(p) else ""}계단을 피해 가는 길은요?</p>{b(["detour","nodetour"])}</div>'
        return o
    CAU=[('bump','입구에 턱'),('st','계단'),('way','피해 가는 길은 있대요'),('steep','가파른 곳'),('stone','돌길'),('mud','질척함'),('narrow','좁은 곳'),('lift','엘리베이터 못 씀'),('help','직원이 도와줌')]
    cau=lambda w:f'<div class="also" data-w="{w}"{hid(w)}><p class="src">함께 들은 말이 있으면 모두 눌러 주세요</p><div class="cau">'+''.join(f'<button type="button" data-c="{k}" aria-pressed="false"{" hidden" if k=="way" else ""}>{t}</button>' for k,t in CAU if (k!='lift' or lift(p)) and not(k in('st','way') and 'stairs' in HEARD[kind(p,w)]+(['stairs'] if road(p,w) in('door','nodata') or gate(p,w) and road(p,w)!='slope' and p['n']!='비자림' else [])))+'</div></div>'
    reg=p['r'].split()[0];near=('서울','경기','인천') if reg in('서울','경기','인천') else (reg,)
    def alts(w):
        if road(p,w) in('ok','mostly'):return ''
        al=sorted([o for o in P if o is not p and road(o,w) in('ok','mostly') and 'f' not in spec(o,w) and o['r'].split()[0] in near],key=lambda o:(o['r'].split()[0]!=reg,road(o,w)!='ok',-o['st'].count('y')))[:3]
        return f'<section class="alt" data-w="{w}"{hid(w)}><h3>{"수도권" if len(near)>1 else reg}에서 안쪽 길이 대체로 좋은 곳</h3><ul class="list">'+''.join(item(o,pre) for o in al)+'</ul></section>' if al else ''
    alt=both(alts)
    take=both(lambda w:f'<ul class="pack" data-w="{w}"{hid(w)}>'+''.join(f'<li>{t}</li>' for t in pack(p,w))+'</ul>')
    adr=(OPEN_.get(p['n']) or {}).get('addr') or p['r']
    return f'''<section class="res"><div class="rb"><section class="prep" id="prep"><h3>떠나기 전 준비</h3><ol>
<li id="p1"><h4>전화로 물어볼 것</h4><details id="askbox" open><summary>막힌 길이 없는지 전화로 확인하기</summary>{todo(p)}<button type="button" id="other" hidden>가까운 다른 곳 보기</button><div class="ask"><p class="src" id="askl">이렇게 물어보세요</p>{big}{mo}<div class="two">{tel}<button type="button" id="cq">질문 복사</button></div>{f'<p class="src">{E(p["tn"])} 번호입니다.</p>' if p.get('tn') else ''}</div>
<details id="heardbox"><summary>통화했나요? 들은 답 남기기</summary><div class="heard"><p class="src">들은 답을 누르면 위쪽 결론에 바로 반영됩니다. 다시 누르면 취소됩니다.</p><div>{he}</div><div id="now" hidden><span></span><button type="button" aria-label="바뀐 결론 보기">보기</button></div>{both(then)}{both(cau)}<div class="missb"><p class="src">답을 못 들었나요?</p><div class="cau"><button type="button" data-t="na" aria-pressed="false">전화를 안 받아요</button><button type="button" data-t="dk" aria-pressed="false">직원도 모른대요</button></div><div id="miss" hidden><p></p><div class="two">{f'<a class="sub" href="tel:{p["tel"]}">다시 전화</a>' if p['tel'] else ''}<button type="button" id="misso">다른 곳 보기</button></div></div></div><label class="memo js">들은 말을 직접 적어 두기<textarea id="memo" rows="2" placeholder="예: 정문 왼쪽에 경사로 있음"></textarea></label></div></details></details></li>
<li><h4>시설과 챙길 것</h4>{take}</li>
<li><h4>가는 길</h4><p class="adr">{E(adr)}{"<br>배 타는 곳은 경기 가평에 있습니다." if p["n"]=="남이섬" else ""}</p><p class="src">{busline(p)}</p><div class="two"><a class="sub" href="{KAKAO(p)}" target="_blank" rel="noopener">카카오맵 열기</a><a class="sub" href="{NAVER(p)}" target="_blank" rel="noopener">네이버지도 열기</a></div><div class="remind js"><label for="day">가는 날을 고르고 달력에 넣으면, 전날 오전에 알려 드립니다</label><input type="date" id="day"><div class="two"><button type="button" id="gcal">구글 캘린더에 넣기</button><button type="button" id="ics">휴대폰 달력에 넣기</button></div><p class="src" id="daymsg" role="status">전화번호와 물어볼 말이 알림에 함께 담깁니다.</p></div></li>
<li><h4>함께 가는 사람에게 알리기</h4><label id="withmemo" hidden><input type="checkbox" checked><span>적어 둔 말도 함께 보내기<i></i></span></label><button type="button" class="share" id="share">링크 보내기</button><p class="src" id="kept">답과 메모는 이 기기에만 저장됩니다. 링크에는 고른 답이 담기고, 적어 둔 말은 함께 보낼 때만 글에 들어갑니다.</p></li></ol></section>{walkgo(p,"../../")}</div><div class="ra">{evidence(p)}{f'<details class="facs"><summary>시설 정보 자세히 보기</summary><ul class="fac">{fac(p)}</ul></details>' if p['c'] else ''}<details class="facs" open><summary>AI는 뭐라고 했나요?</summary><p id="said">{said(p)}</p></details></div><div class="rc">{alt}</div></section>'''
FIND='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM15.5 15.5L20.5 20.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg><span>찾기</span>'
MARK='<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="9" fill="#0a5c42"/><path d="M4 23h24" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M11 23c0-7 10-5 10-12" fill="none" stroke="#ffd338" stroke-width="3" stroke-linecap="round" stroke-dasharray=".1 4.6"/><circle cx="21" cy="8.5" r="3" fill="#ffd338"/><circle cx="10" cy="12.5" r="3" fill="#fff"/></svg>'
ICON='data:image/svg+xml,'+urllib.parse.quote('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0a5c42"/><path d="M4 22h13" stroke="#fff" stroke-width="4"/><path d="M21 22h8" stroke="#ffd338" stroke-width="4" stroke-dasharray="3 2"/><circle cx="11" cy="15" r="4" fill="#ffd338"/></svg>')
def page(p,root,title,desc,main,heroes=None):
    at='' if heroes else f'p/{url(p["n"])}/';og='첫화면' if heroes else slug(p['n'])
    share=f'<link rel="canonical" href="{BASE}/{at}"><meta property="og:url" content="{BASE}/{at}"><meta property="og:image" content="{BASE}/og/{urllib.parse.quote(og)}.png"><meta name="twitter:card" content="summary_large_image">' if BASE else ''
    WH={'전주한옥마을':'오목대 계단을','한국민속촌':'계단과 급경사를','북촌한옥마을':'경사진 길을','대전오월드':'급한 경사를','원대리 자작나무숲':'나무계단을','에코랜드 테마파크':'호수 데크 계단을','세미원':'돌길과 흙길을'}
    one=lambda p:dict(part={'전주한옥마을':'오목대','에코랜드 테마파크':'호수 데크'}.get(p['n'],''),wh=WH.get(p['n'],'계단을'),u=url(p['n']),id=pid(p),n=p['n'],r=p['r'],m=slug(p['n']) if mapd(p) else '',tel=p['tel'],map=KAKAO(p),**{w:dict(g=spec(p,w),wn=when(p,w),q=ask(p,w),h=head(p,w),v=[grp(p,w),BADGE[grp(p,w)]],st=steps(p,w),gate=1 if gate(p,w) else 0,whole=1 if whole(p) else 0,**rest(p,w),a=['ride','noride'] if p['n']=='남이섬' else ['entry','hard','fine','bad'] if p['n']=='비자림' else ['entry','hard','detour','nodetour'] if gate(p,w) and road(p,w)=='slope' else ['entry','hard','all','half','stairs','detour','nodetour'] if gate(p,w) else HEARD[kind(p,w)]+(['all','half','stairs','detour','nodetour'] if road(p,w) in('door','nodata') else ['detour','nodetour'] if road(p,w) in('none','part') else []),u=unk(p,w)+(', '+KEEP[p['n']] if p['n'] in KEEP else ''),k=KEEP.get(p['n'],'')) for w in 'sw'})
    d=one(p)
    if heroes:d['heroes']=[dict(one(o),said=said(o),note=note(o),ai=ai(o),who2=who2(o),mn=mapnote(o),chips=chips(o),url=f'p/{url(o["n"])}/') for o in heroes]
    data=json.dumps(d,ensure_ascii=False).replace('<','\\u003c')
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta name="theme-color" content="#0a5c42">{share}
<link rel="icon" href="{ICON}"><link rel="stylesheet" href="{root}style.css"><link rel="preload" href="{root}p800.woff" as="font" type="font/woff" crossorigin><link rel="preload" href="{root}three.min.js" as="script"><link rel="preload" href="{root}places.js" as="script"><link rel="preload" href="{root}scene.js" as="script"><noscript><style>#push,.acts,.badge,.mode,.heard,.tabs,.who,#cq,#rest,#q,.rows,.js{{display:none!important}}[data-w][hidden]{{display:block!important}}.stage .chips [hidden]{{display:none!important}}.fac [hidden]{{display:grid!important}}h1 [data-w=w][hidden],.list li [data-w=w][hidden],#told,#rec{{display:none!important}}.list .st[data-w=s]::before,.fact [data-w=s]::before,.verdict h2 [data-w=s]::before,.ev [data-w=s]::before,.big[data-w=s]::before{{content:"유모차: "}}.fact [data-w=w]::before,.verdict h2 [data-w=w]::before,.ev [data-w=w]::before,.big[data-w=w]::before{{content:"휠체어: "}}</style></noscript></head>
<body><main><header class="top"><a class="logo" href="{root}">{MARK}나들이 길동무</a>{"" if heroes else f'<a class="seekl" href="{root}?find">{FIND}</a>'}<div class="who" role="group" aria-label="무엇과 함께 가나요"><button type="button" data-w="s" aria-pressed="true">유모차</button><button type="button" data-w="w" aria-pressed="false">휠체어</button></div></header>
{main}
<footer><details><summary>그림 읽는 법</summary><p>‘그림’은 지도가 아니라, 관광공사 안내에 나온 길을 순서대로 보여 줍니다. 거리와 방향은 실제와 다릅니다. 안개로 덮인 길은 정보가 없는 길입니다. 못 간다는 뜻은 아닙니다. 길가의 표지판은 계단이나 경사가 있다는 뜻입니다. 정확한 위치를 모르는 곳이 많아, 실제 자리와는 다를 수 있습니다. 끝에 선 건물과 나무는 장소를 나타내는 상징입니다.</p><p>‘실제 지도’의 길, 계단, 건물, 물은 <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap 기여자</a>(ODbL), 땅 높이는 미국 SRTM 위성으로 잰 값입니다. 오르내림이 잘 보이도록 높이를 1.6배로 키워 그렸습니다. 나무, 창문, 기와지붕과 도착점 모형은 이해를 돕는 그림입니다.</p></details><details><summary>자료와 출처</summary><p>AI가 한 말: 출처 <a href="{Q}" target="_blank" rel="noopener">GenRank.com ‘가족이 가기 좋은 명소는?’</a>, {WEEK} 측정. GenRank는 AI 여섯 곳에 같은 질문을 하고 답을 공개하는 곳입니다. AI의 추천이며 품질이나 방문객 순위가 아닙니다.</p><p>길과 시설: 한국관광공사 <a href="https://access.visitkorea.or.kr/ms/list.do" target="_blank" rel="noopener">열린관광 모두의 여행</a>, 2026년 12월 23일에 읽었습니다. 시설 정보는 공공데이터포털 <a href="{API}" target="_blank" rel="noopener">한국관광공사_무장애 여행 정보</a> API로 {READ}에 다시 확인했습니다. 장소마다 시설 안내 한 쪽과 ChatGPT가 출처로 단 글 세 편만 읽었습니다. 다른 글에 더 자세한 안내가 있을 수 있습니다.</p></details><p>출처: GenRank.com, 한국관광공사, 오픈스트리트맵. {READ} 기준입니다. 저장한 곳과 적어 둔 답은 이 기기에만 남습니다.</p></footer></main>
<p id="live" class="sr" aria-live="polite"></p><script type="application/json" id="data">{data}</script><script src="{root}app.js"></script></body></html>'''
WALK={}
QS='가족이-가기-좋은-명소'
REG={}
for p in sorted(P,key=lambda p:p['r']):REG.setdefault(p['r'].split()[0],[]).append(p)
REG=dict(sorted(REG.items(),key=lambda t:-len(t[1])))
def listing(at,title,h,lead,ps,extra=''):  # 지역·질문마다 따로 열리는 쪽. 자바스크립트 없이 읽는다
    li=''.join(f'<li><a href="../../p/{url(p["n"])}/">{thumb(p,"../../")}<b>{E(p["n"])}</b><small>{E(p["r"])}</small>{"".join(f'<small class="tag" data-k="{grp(p,w)}">{V[w]}: {BADGE[grp(p,w)]}</small><small class="st">{short(p,w)}</small>' for w in "sw")}{(lambda f:f'<small class="has">있는 시설: {f}</small>' if f else '')(', '.join(dict.fromkeys(n for w in 'sw' for n,i,_ in rows(p,w) if p['st'][i]=='y' and (p['n'],i) not in CLASH)))}</a></li>' for p in sorted(ps,key=lambda p:(grp(p,'s'),-p['st'].count('y'))))
    share=f'<link rel="canonical" href="{BASE}/{at}"><meta property="og:url" content="{BASE}/{at}"><meta property="og:image" content="{BASE}/og/{urllib.parse.quote(at.strip("/").replace("/","-"))}.png"><meta name="twitter:card" content="summary_large_image">' if BASE else ''
    regs=''.join(f'<a href="../../r/{urllib.parse.quote(k)}/">{k} {len(v)}</a>' for k,v in REG.items())
    d=S/at;d.mkdir(parents=True,exist_ok=True);(d/'index.html').write_text(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} | 나들이 길동무</title><meta name="description" content="{E(lead)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(lead)}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta name="theme-color" content="#0a5c42">{share}<link rel="icon" href="{ICON}"><link rel="stylesheet" href="../../style.css"></head>
<body><main><header class="top"><a class="logo" href="../../">{MARK}나들이 길동무</a><a class="seekl" href="../../?find">{FIND}</a></header><h1>{E(h)}</h1><p>{E(lead)}</p>{extra or f'<p class="src grs">AI 추천: 출처 <a href="{Q}" target="_blank" rel="noopener">GenRank.com ‘{E(GR["question"])}’</a>, {WEEK} 측정</p>'}<ul class="list two2">{li}</ul><nav class="regs" aria-label="지역별로 보기"><h3>지역별로 보기</h3>{regs}<a href="../../q/{QS}/">‘가족이 가기 좋은 명소’ 모두 보기</a></nav><footer><p>AI가 한 말: 출처 <a href="{Q}" target="_blank" rel="noopener">GenRank.com ‘가족이 가기 좋은 명소는?’</a>, {WEEK} 측정.</p><p>길과 시설: 한국관광공사 <a href="https://access.visitkorea.or.kr/ms/list.do" target="_blank" rel="noopener">열린관광 모두의 여행</a>, 2026년 12월 23일에 읽었습니다. 시설 정보는 공공데이터포털 <a href="{API}" target="_blank" rel="noopener">한국관광공사_무장애 여행 정보</a> API로 {READ}에 다시 확인했습니다.</p></footer></main></body></html>''',encoding='utf8')
def desc(p):  # 문장 단위로 150자까지
    o=f'{p["n"]}({p["r"]}): {head(p)}.'
    for t in (p['txt'] or '무엇을 전화로 물어볼지 정리했습니다.').split('. '):
        t=t.rstrip('.')+'.'
        if len(o)+len(t)>149:break
        if t.rstrip('.') not in o:o+=' '+t
    return o
def walkgo(p,root):  # 도착해서 걷기: 지도가 있는 곳만
    return f'<a class="walkgo" href="{root}walk/?p={url(p["n"])}"><small>도착하면</small><b>계단이 나오기 전에 말로 알려 드립니다</b><span>주차장이나 정류장에서 내려 켜 주세요. 턱과 가파른 길, 꺾이는 곳도 함께 알려 드립니다.</span><i>길 안내 열기</i></a>' if slug(p['n']) in WALK else '<p class="nowalk"><b>이곳은 걸을 때 쓰는 길 안내가 아직 없습니다.</b> 주차장이나 정류장에서 이어지는 길을 지도에서 확인하지 못했습니다.</p>'
def main():
    for nm in('Medium','ExtraBold'):
        if not (H/f'글꼴/Pretendard-{nm}.ttf').exists():raise SystemExit(f'글꼴/Pretendard-{nm}.ttf가 없습니다. README의 ‘만드는 법’을 보고 넣은 뒤 다시 실행하세요. 아무것도 바꾸지 않았습니다.')
    import 걷기만들기;WALK.update((w['s'],w) for w in 걷기만들기.main());(S/'walk').mkdir(exist_ok=True);shutil.copy(H/'걷기/cover.jpg',S/'walk/cover.jpg')
    if BASE:
        f=S/'walk/index.html';t=f.read_text(encoding='utf8')
        if 'og:image' not in t:f.write_text(t.replace('</head>',f'<link rel="canonical" href="{BASE}/walk/"><meta property="og:title" content="도착해서 걷기 | 나들이 길동무"><meta property="og:description" content="계단과 턱, 가파른 길이 나오기 전에 화면과 말로 알려 드립니다."><meta property="og:url" content="{BASE}/walk/"><meta property="og:image" content="{BASE}/og/walk.png"><meta name="twitter:card" content="summary_large_image"></head>',1),encoding='utf8')
    (S/'p').mkdir(parents=True,exist_ok=True)  # 지우지 않고 덮어쓴다
    for f in('style.css','app.js','places.js','scene.js','map.js','three.min.js'):shutil.copy(H/f,S/f)
    (S/'m').mkdir(exist_ok=True);(S/'t').mkdir(exist_ok=True)
    for f in (H/'자료/썸네일').glob('*.jpg'):shutil.copy(f,S/'t'/f.name)
    for f in MAPS.glob('*.json'):shutil.copy(f,S/'m'/f.name)
    cnt={g:sum(grp(p,'s')==g for p in P) for g,_ in GN};cw={g:sum(grp(p,'w')==g for p in P) for g,_ in GN};n=len(P);said_n=sum(bool(p['ai']) for p in P)
    heroes=[next(p for p in P if p['n']==x) for x in('한국민속촌','수원 화성','원대리 자작나무숲')];hero=heroes[0]
    need='<div class="need js"><label for="reg">지역</label><select id="reg" autocomplete="off"><option value="">전국</option><option value="수도권">서울, 경기, 인천</option>'+''.join(f'<option>{k}</option>' for k in REG)+'</select>'+both(lambda w:f'<div data-w="{w}"{hid(w)} role="group" aria-label="꼭 필요한 것">'+''.join(f'<button type="button" data-f="{i}" aria-pressed="false">{t}</button>' for t,i,_ in FAC[w]+[('엘리베이터',2,'')])+'</div>')+'</div>'
    rows_=''.join(f'<button type="button" data-g="{g}" aria-pressed="false"><span class="tag" data-k="{g}">{t}</span><b><i data-w="s">{cnt[g]}</i><i data-w="w" hidden>{cw[g]}</i>곳</b></button>' for g,t in GN)
    order=sorted(P,key=lambda p:(grp(p,'s'),-p['st'].count('y')))
    tabs='<div class="tabs" role="group" aria-label="예로 볼 곳">'+''.join(f'<button type="button" aria-pressed="{"true" if i==0 else "false"}">{t}</button>' for i,t in enumerate(('한국민속촌','수원 화성','자작나무숲')))+'</div>'
    fact=f'''<p class="fact"><span data-w="s">{WD} ChatGPT에게 ‘가족이 가기 좋은 명소’를 물었습니다. 참고했다고 밝힌 안내 3건에는 모두 유모차 이야기가 있지만, <b>답에는 한&nbsp;번도 나오지 않았습니다.</b></span><span data-w="w" hidden>{WD} ChatGPT가 한국민속촌을 추천하며 출처로 단 글에는 계단과 심한 경사가 나와 있습니다. <b>답에는 나오지 않았습니다.</b></span></p>'''
    nav='<nav class="regs" aria-label="지역별로 보기"><h3>지역별로 보기</h3>'+''.join(f'<a href="r/{urllib.parse.quote(k)}/">{k} {len(v)}</a>' for k,v in REG.items())+f'<a href="q/{QS}/">‘가족이 가기 좋은 명소’ 모두 보기</a></nav>'
    m=f'''<div class="home"><div class="hero"><h1><span data-w="s">유모차로</span><span data-w="w" hidden>휠체어로</span> 가도 괜찮을까?</h1><p class="lead"><span data-w="s">계단과 흙길, 수유실까지 떠나기 전에 미리 알려 드립니다.</span><span data-w="w" hidden>계단과 가파른 길, 화장실까지 떠나기 전에 미리 알려 드립니다.</span></p><noscript><p class="lead">유모차 기준과 휠체어 기준을 함께 적었습니다.</p></noscript><form class="seek js" id="seek" role="search"><input id="q0" type="search" placeholder="장소나 지역 이름" aria-label="가려는 곳 찾기" autocomplete="off" enterkeyhint="go"><button type="submit">찾기</button><ul id="hits" hidden></ul></form><p class="pick"><a class="js" href="#find">{n}곳에서 골라 보기</a><a href="#week">새로 나온 곳</a></p></div>
<section class="mybox js" id="mybox" hidden><h2>내가 보던 곳</h2><ul class="list" id="mylist"></ul><button type="button" id="forget">본 목록 지우기</button></section>
{tryit()}<div class="egbox"><h2 class="egh">떠나기 전에는 이렇게 알려 드립니다</h2>{stage(hero,'h2',tabs)}</div></div><div hidden>{todo(hero)}{evidence(hero,True)}</div>
{news()}{changes()}
<section class="find" id="find"><h2>{n}곳에서 골라 보기</h2><input id="q" type="hidden" value=""><div class="filt">{need}<div><p class="lab">길 상태</p><div class="rows" role="group" aria-label="길 상태">{rows_}</div></div></div>
<div class="cnt"><span id="cnt" aria-live="polite">{n}곳</span><button type="button" id="every" hidden>전체 {n}곳 보기</button></div><p class="src grs">AI 추천: 출처 <a href="{Q}" target="_blank" rel="noopener">GenRank.com ‘{E(GR["question"])}’</a>, {WEEK} 측정</p><button type="button" class="rest" id="wide" hidden></button><ul class="list two2" id="list">{''.join(item(p,'p/',i) for i,p in enumerate(order))}</ul><button type="button" class="rest" id="rest">나머지 {n-10}곳 더 보기</button><button type="button" id="see" hidden></button></section>
<details class="from"><summary>{n}곳은 어떻게 골랐나요?</summary><p class="src">{WD} AI 답에 나온 {said_n}곳과 GenRank 순위 10위 안의 {n-said_n}곳입니다. 그 전 주 답에만 나온 곳은 대부분 들어 있지 않습니다. 관광공사 시설표가 있는 {sum(bool(p["c"]) and not api(p) for p in P)}곳 모두 <b>안쪽 길은 아직 조사하지 않았다</b>고 되어 있어, 안쪽 길은 소개글과 관광공사가 현장을 둘러보고 쓴 글에서 찾아 정리했습니다.</p></details>
<details class="src3"><summary>AI 추천에 없던 계단과 경사 이야기</summary>{fact}<ul>{''.join(f'<li{"" if a=="한국민속촌" else " data-w=s"}><b>{E(a)}</b><br>{E(t)}<br><a href="{COS}{c}" target="_blank" rel="noopener">관광공사 안내 원문</a></li>' for a,c,t in CITED)}</ul><p class="src" data-w="s">같은 날 다른 AI 다섯 곳의 답에서 ‘유모차’는 한 번 나왔습니다. Gemini가 비자림을 두고 한 말입니다. 네이버 AI탭은 아쿠아플라넷 일산에 장애인 편의시설이 있다고 했습니다.</p></details>
<details class="from"><summary>지역별로 보기</summary>{nav}</details>'''
    (S/'index.html').write_text(page(hero,'./','나들이 길동무 | 유모차와 휠체어로 가는 나들이 길 안내',f'주차장이나 정류장에서 입구까지, 계단과 턱이 나오기 전에 말로 알려 드립니다. AI가 추천한 나들이 장소 {n}곳에 유모차나 휠체어로 가도 괜찮은지, 가기 전에 무엇을 물어야 하는지도 보여 줍니다.',m,heroes),encoding='utf8')
    for p in P:
        d=S/'p'/slug(p['n']);d.mkdir(exist_ok=True)
        d.joinpath('index.html').write_text(page(p,'../../',f'{p["n"]}, 유모차·휠체어로 갈 수 있을까 | 나들이 길동무',desc(p),stage(p,'h1')+result(p,'../')+'<a class="back" href="../../?list">58곳 모두 보기</a>'),encoding='utf8')
    for k,v in REG.items():
        a=sum(grp(p,'s') in 'ab' for p in v);listing(f'r/{k}/',f'{k}에서 AI가 추천한 나들이, 유모차·휠체어로 갈 수 있을까',f'{k}, 유모차나 휠체어로 가도 괜찮을까?',f'{k} {len(v)}곳 가운데 다닐 수 있거나 조심해서 갈 수 있는 곳은 유모차 {a}곳, 휠체어 {sum(grp(p,"w") in "ab" for p in v)}곳입니다. 나머지는 전화로 먼저 확인해 주세요.',v)
    ais={}
    for p in P:
        for a_,_ in p['ai']:ais[a_]=ais.get(a_,0)+1
    listing(f'q/{QS}/','가족이 가기 좋은 명소는? AI 여섯 곳의 답을 유모차 기준으로 정리','가족이 가기 좋은 명소는?',f'{WEEK}에 AI 여섯 곳이 추천한 {said_n}곳을 관광공사 안내와 맞춰 정리했습니다. 답에 ‘유모차’는 한 번, ‘계단’은 한 번도 나오지 않았습니다.',[p for p in P if p['ai']],'<p class="src">'+', '.join(f'{k} {v}곳' for k,v in sorted(ais.items(),key=lambda t:-t[1]))+f'을 추천했습니다. <a href="{Q}" target="_blank" rel="noopener">AI 답 원문 (GenRank.com)</a>, {WEEK} 측정</p>')
    if BASE:
        us=['']+[f'q/{urllib.parse.quote(QS)}/']+[f'r/{urllib.parse.quote(k)}/' for k in REG]+[f'p/{url(p["n"])}/' for p in P]+['walk/'];(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{u}</loc></url>' for u in us)+'</urlset>',encoding='utf8');(S/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n',encoding='utf8')
    from fontTools import subset  # 글꼴: 쓰는 글자만 담는다
    chars=set(''.join(f.read_text(encoding='utf8') for f in S.rglob('*.html'))+(S/'app.js').read_text(encoding='utf8')+(S/'style.css').read_text(encoding='utf8')+''.join(f.read_text(encoding='utf8') for f in(S/'walk').rglob('*.js*')))|{chr(c) for c in range(32,127)}
    for w,nm in(('500','Medium'),('800','ExtraBold')):
        o=subset.Options();o.flavor='woff';o.layout_features=['*']
        f=subset.load_font(str(H/f'글꼴/Pretendard-{nm}.ttf'),o);s=subset.Subsetter(o);s.populate(text=''.join(chars));s.subset(f);subset.save_font(f,str(S/f'p{w}.woff'),o)
    print(n,'곳',cnt,'자료',sum(bool(p['c']) for p in P))
main()
