"""한국관광공사 무장애 여행 정보 API에서 장소마다 공식 시설 기록을 받아 자료/관광공사.json에 두고, 자료/places.json의 빈칸을 채운다.
실행: DATA_GO_KR_KEY=… python 공식기록.py   (키는 환경 변수로만 받는다. 파일과 화면에 남기지 않는다)
      python 공식기록.py 합치기             (받아 둔 기록으로 다시 합치기만)
원문이 지난번과 달라진 칸은 화면에 적는다. 짧게 줄인 말(X)은 사람이 원문을 보고 고친다.
출처: 한국관광공사_무장애 여행 정보 https://www.data.go.kr/data/15101897/openapi.do"""
import json,os,re,sys,time,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D=Path(__file__).resolve().parent/'자료';RAW=D/'관광공사.json'
# 장소 → 관광공사 콘텐츠 번호. 이름과 주소를 보고 맞췄다. 없는 곳은 API에 같은 장소가 없다(파주는 이름이 다른 농장뿐)
ID={"비자림": "126472",
"원대리 자작나무숲": "1818945",
"서울대공원": "126712",
"국립과천과학관": "660722",
"한국민속촌": "125578",
"에코랜드 테마파크": "1146121",
"세미원": "407051",
"양평 두물머리": "128918",
"알파카월드": "2495006",
"북촌한옥마을": "126537",
"수원 화성": "125555",
"서울숲": "128611",
"창덕궁과 후원": "127642",
"대전오월드": "127641",
"안성팜랜드": "2463653",
"에버랜드": "127797",
"캐리비안베이": "127889",
"국립어린이과학관": "2545920",
"키자니아 서울": "992130",
"전주한옥마을": "264284",
"성산일출봉": "126435",
"한림공원": "126455",
"제주민속촌": "130474",
"을왕리해수욕장": "128767",
"하동 십리벚꽃길": "2514467",
"만천하스카이워크": "2519536",
"도담삼봉": "125913",
"아쿠아플라넷 제주": "2048059",
"경주 대릉원": "1492402",
"경주 첨성대": "126207",
"경주 황리단길": "2658227",
"경주월드": "126228",
"국립경주박물관": "129778",
"동궁과 월지": "128526",
"강릉 오죽헌": "129784",
"강릉 안목해변": "127722",
"쏠비치 삼척": "2662796",
"경기도어린이박물관": "1605877",
"파라다이스 스파 도고": "631934",
"안동 하회마을": "894027",
"거창 항노화힐링랜드": "2756141",
"뿌리공원": "126838",
"아쿠아플라넷 일산": "1917066",
"아침고요가족동물원": "2575905",
"국립민속박물관": "2608977",
"제주김녕미로공원": "127046",
"키덜트뮤지엄": "2756965",
"서울식물원": "2589349",
"남이섬": "128019",
"용인농촌테마파크": "773293",
"남산케이블카": "128776"}
F=['route','exit','elevator','restroom','parking','wheelchair','stroller','lactationroom']  # places.json의 st 순서
MORE=['room','babysparechair','infantsfamilyetc','handicapetc','publictransport']
# 원문을 짧게 줄인 말. s 유모차, w 휠체어, p 장애인 주차, t 장애인 화장실, b 수유실
X={
'비자림':dict(w='관리사무소, 4대, 무료'),
'서울대공원':dict(w='장애인 주차장 입구에 3대, 하루 2,000원(장애인 무료). 전동은 10,000원',s='동물원 입구 오른쪽, 3,000원(쌍둥이용 5,000원)'),
'국립과천과학관':dict(s='50대, 36개월까지',w='1층 안내데스크 10대, 주차장 4대'),
'한국민속촌':dict(w='의무실·안내데스크, 보증금 10,000원',b='유아휴게실'),
'에코랜드 테마파크':dict(t='매표소 앞 메인역'),
'북촌한옥마을':dict(t='안국역, 정독도서관, 가회동주민센터',w='가회동주민센터'),
'수원 화성':dict(w='화성행궁, 4대',t='팔달문 말고는 모든 화장실에 있음',b='화성행궁 주차장 입구 화장실 옆'),
'서울숲':dict(s='방문자센터, 무료',w='방문자센터, 5대, 2시간 무료(신분증)',t='일반 화장실마다 있음'),
'창덕궁과 후원':dict(w='돈화문 왼쪽 안내부스, 6대',t='돈화문, 낙선재, 부용정 옆',b='낙선재 맞은편 화장실'),
'대전오월드':dict(w='편의시설센터 1층, 3,000원(복지카드 있으면 무료)',b='정문광장 편의시설센터 1층 등 3곳'),
'안성팜랜드':dict(w='정문 출입구, 무료',p='1주차장 8면, 2주차장 15면',b='놀이기구 매표소 오른쪽'),
'에버랜드':dict(w='정문 오른쪽 손님서비스센터, 3,000원(장애인등록증 있으면 무료)',t='정문 홈기프트샵 옆 등 11곳',b='사파리월드 오른쪽, 이솝기프트 근처 등'),
'키자니아 서울':dict(b='3층 엘리베이터 옆'),
'전주한옥마을':dict(w='관광안내소, 1대',t='경기전, 최명희문학관 등',b='공예품전시관, 관광안내소 2곳'),
'성산일출봉':dict(w='관리사무소, 1대',p='8면, 입구에서 100m쯤'),
'한림공원':dict(s='24개월까지, 1,000원',w='매표소 건물, 6대',p='5면'),
'제주민속촌':dict(w='정문 왼쪽, 10대, 무료'),
'을왕리해수욕장':dict(t='통합안전관리센터'),
'만천하스카이워크':dict(w='매표소, 2대, 무료'),
'도담삼봉':dict(p='3면'),
'경주 첨성대':dict(t='월성 입구'),
'경주월드':dict(p='12면, 입구 바로 앞',w='무료, 복지증 필요'),
'국립경주박물관':dict(b='신라역사관'),
'동궁과 월지':dict(w='관리사무실, 3대'),
'강릉 오죽헌':dict(p='지상주차장 4면, 서원커피 주차장 2면',w='매표소 지나 오른쪽, 5대'),
'강릉 안목해변':dict(t='안목 공영화장실'),
'쏠비치 삼척':dict(b='1층'),
'경기도어린이박물관':dict(s='25대, 24개월까지',b='1층 유아 휴게실'),
'안동 하회마을':dict(w='사무실 5대, 보관함 3대'),
'뿌리공원':dict(w='다리 건너 1층 안내데스크, 4대',b='한국족보박물관 안'),
'아쿠아플라넷 일산':dict(t='1~3층',b='1층, 3층'),
'제주김녕미로공원':dict(w='매표소, 1대'),
'남이섬':dict(w='섬 안 관광청, 무료',p='2주차장 10면, 4주차장 10면',b='고객센터, 관광청, 노래박물관 등'),
'남산케이블카':dict(p='민영주차장 1면, 60m쯤',t='지하 1층, 지상 1층과 3층'),
}
def call(key,op,**q):
    u='https://apis.data.go.kr/B551011/KorWithService2/'+op+'?'+urllib.parse.urlencode(dict(serviceKey=key,MobileOS='ETC',MobileApp='geogidwae',_type='json',**q))
    for n in range(4):
        try:
            with urllib.request.urlopen(u,timeout=30) as f:j=json.loads(f.read())
            if j['response']['header']['resultCode']!='0000':raise ValueError
            i=j['response']['body']['items'];return i['item'][0] if i else {}
        except Exception:time.sleep(2**n)  # 주소에 키가 있어 오류 글을 그대로 적지 않는다
    raise SystemExit(f'관광공사 API가 답하지 않았습니다: {op}')
def get(key,n):
    d=call(key,'detailWithTour2',contentId=ID[n]);c=call(key,'detailCommon2',contentId=ID[n])
    return dict(id=ID[n],title=c['title'],addr=c['addr1'],made=c['createdtime'][:8],mod=c['modifiedtime'][:8],**{k:re.sub(r'\s+',' ',(d.get(k) or '').replace('_무장애 편의시설',' ')).strip() for k in F+MORE})
def step(v):  # 턱·경사·문을 짧은 말로
    a=[];r=lambda p:re.search(p,v)
    if r('턱이 없|단차가 없|무단차'):a.append('턱 없음')
    elif r('경사로'):a.append('완만한 경사로' if r('완만') else '경사로 있음')
    if r('자동문'):a.append('자동문')
    elif r('회전문'):a.append('수동문·회전문')
    elif r('수동문'):a.append('수동문')
    return ', '.join(a)
def main():
    old=json.loads(RAW.read_text(encoding='utf8')) if RAW.exists() else {}
    if len(sys.argv)>1 and sys.argv[1]=='합치기':new=old['장소']
    else:
        key=os.environ.get('DATA_GO_KR_KEY') or sys.exit('DATA_GO_KR_KEY가 없습니다.')
        with ThreadPoolExecutor(4) as ex:new=dict(zip(ID,ex.map(lambda n:get(key,n),ID)))
        for n,o in old.get('장소',{}).items():
            for k in F+MORE:
                if n in new and new[n][k]!=o[k]:print(f'바뀜 {n} {k}: {o[k] or "(빈칸)"} → {new[n][k] or "(빈칸)"}')
        RAW.write_text(json.dumps(dict(출처='한국관광공사_무장애 여행 정보(공공데이터포털)',받은날=time.strftime('%Y-%m-%d'),장소=new),ensure_ascii=False,indent=1),encoding='utf8')
    P=json.loads((D/'places.json').read_text(encoding='utf8'));ch=0
    for p in P:
        d=new.get(p['n'])
        if not d:continue
        was=json.dumps(p,ensure_ascii=False);st=list(p['st'])
        for i,k in enumerate(F):
            if re.search('없음$|불가',d[k]) and not re.search('있음|가능',d[k]):print('살펴볼 말:',p['n'],k,d[k])
            elif d[k] and st[i]=='n':st[i]='y'  # ‘없음’(x)과 다른 글에서 찾은 ‘있음’은 그대로 둔다
        p['st']=''.join(st)
        if not p['c']:  # 열린관광 안내 페이지는 못 찾았고 API에만 있는 곳
            p['c']='api'+d['id'];p['road']='none';ym=lambda s:f'{s[:4]}년 {int(s[4:6])}월';p['ed']=f"{ym(d['made'])} 등록, {ym(d['mod'])} 수정"
        if step(d['route']) and p.get('way','있음')=='있음':p['way']=step(d['route'])
        if '대부분 흙길' in d['route']:p['way']='경사로 있음, 길은 대부분 흙길'
        if step(d['exit']):p['door']=step(d['exit'])
        p.setdefault('way','있음');p.setdefault('door','있음')
        p['x'].update(X.get(p['n'],{}));ch+=json.dumps(p,ensure_ascii=False)!=was
    (D/'places.json').write_text(json.dumps(P,ensure_ascii=False,indent=0),encoding='utf8');print('장소',len(new),'고친 곳',ch)
main()
