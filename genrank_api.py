"""GenRank.com API를 부르는 코드. 화면에 나오는 AI 추천과 AI 답에서 센 수는 모두 여기서 받은 답으로 만든다.

부르는 주소  GET https://www.genrank.com/api/v2/runs?language=ko                            새 주 측정이 끝났는지
            GET https://www.genrank.com/api/v2/questions/{slug}/results?language=ko&week=…  질문 하나의 AI 답 원문과 장소
질문        attractions-families-ko(가족이 가기 좋은 명소는?) 8주치, 국내 나들이 질문 다섯 개 4주치
실행        GENRANK_API_KEY=... python genrank_api.py      (키는 환경 변수로만 받고 파일과 화면에 남기지 않는다)
결과        data/genrank.json  장소마다 추천한 AI와 나온 순서, GenRank 장소 페이지 이름, 측정 주, 주마다 나온 곳, 낱말이 나온 답 수.
            만들기.py가 읽어 화면을 만든다.
갱신        한 주에 한 번 실행한다. /runs에서 새 주가 끝났을 때만 답을 다시 받고, 받은 주는 저장해 두고 다시 부르지 않는다.
            AI 답 원문은 공개 저장소에 올리지 않는다.
API 문서    https://www.genrank.com/api/v2/docs.md"""
import datetime,http.client,json,os,re,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path

H=Path(__file__).resolve().parent
BASE='https://www.genrank.com/api/v2'
QUESTION='attractions-families-ko'  # 「가족이 가기 좋은 명소는?」
DATA=H/'data/genrank.json'
STATUS=H/'data/status.json'          # 마지막으로 새 자료를 확인한 날과 그 결과
RAW=H/'자료/genrank'                # 원문 보관(.gitignore)
ALSO=('travel-attractions-best-general','travel-attractions-best-general-2','travel-attractions-best-general-3','travel-attractions-best-general-4','beaches-families-ko')  # 국내 관광 명소, 비 오는 날 실내, 야경, 데이트, 가족 해변
WORDS=('유모차','유아차','휠체어','계단','턱','경사')

# 최근 4주 답에서 그 이야기를 한 답을 센다. ‘계단식 골목’은 계단을 알린 말이 아니라서 뺀다
TALK={'유모차':'유모차|유아차|스트롤러','휠체어':'휠체어','계단':'계단(?!식)','턱':'(?<![가-힣])턱(?![가-힣]*걸이)','엘리베이터':'엘리베이터|승강기'}

# GenRank의 모델 이름 앞부분 → 화면에 쓰는 이름
AI={'anthropic/':'Claude','google/gemini':'Gemini','openai/':'ChatGPT','serpapi/google-ai-overview':'구글 AI 개요','serpapi/google-ai-mode':'구글 AI 모드','serpapi/bing-copilot':'Copilot','serpapi/naver-ai-mode':'네이버 AI탭','serpapi/naver-ai-overview':'네이버 AI 브리핑'}
# 이 서비스의 장소 이름 → GenRank의 이름(표기가 다른 곳만)
ALIAS={'원대리 자작나무숲':'강원 인제 원대리 자작나무 숲','서울대공원':'서울대공원 동물원','에코랜드 테마파크':'에코랜드','양평 두물머리':'두물머리','알파카월드':'홍천 알파카월드','산방산 탄산온천':'제주 산방산 탄산온천','창덕궁과 후원':'창덕궁 후원','안성팜랜드':'농협경제지주 안성팜랜드','을왕리해수욕장':'인천 을왕리해수욕장','하동 십리벚꽃길':'하동 화개장터 십리벚꽃길','만천하스카이워크':'단양 만천하스카이워크','경주 대릉원':'대릉원','경주 첨성대':'첨성대','경주 황리단길':'황리단길','강릉 오죽헌':'오죽헌','강릉 안목해변':'안목해변 커피거리','파라다이스 스파 도고':'아산 파라다이스 스파 도고','파주 타조마을':'타조마을','국립민속박물관':'국립민속박물관 어린이박물관','제주김녕미로공원':'김녕미로공원','용인농촌테마파크':'농촌테마파크'}
squash=lambda s:''.join(s.split()).lower()

def get(path,key,**query):
    """GenRank API를 부른다. 붐비면(429, 503) 기다렸다가 다시 부르고, 그래도 안 되면 이유를 말하고 멈춘다."""
    request=urllib.request.Request(f'{BASE}{path}?{urllib.parse.urlencode(dict(language="ko",**query))}',headers={'Authorization':'Bearer '+key,'User-Agent':'python-client/1.0'})
    for n in range(4):
        try:
            with urllib.request.urlopen(request,timeout=30) as f:return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in(429,503) and n<3:w=e.headers.get('Retry-After') or '';time.sleep(min(60,int(w) if w.isdigit() and int(w) else 5*2**n));continue
            raise SystemExit(f'GenRank API가 {e.code}로 답했습니다: {path}. 저장해 둔 {DATA.name}을 그대로 둡니다.')
        except (OSError,http.client.HTTPException,ValueError):  # 끊김, 시간 초과, 받다 만 답, JSON이 아닌 답
            if n<3:time.sleep(2**n);continue
            raise SystemExit(f'GenRank에 연결하지 못했습니다: {path}. 저장해 둔 {DATA.name}을 그대로 둡니다.')

def note(ok,why=''):
    """새 자료를 받았는지 적어 둔다. 실패했으면 만들기.py가 화면에 알린다."""
    was=status()
    if not ok or was and not was['ok']:print('python 만들기.py로 화면을 다시 만들어야 새 자료 알림이 바뀝니다.')
    STATUS.write_text(json.dumps({'at':str(datetime.date.today()),'ok':ok,'why':why},ensure_ascii=False),encoding='utf8')

def status():
    return json.loads(STATUS.read_text(encoding='utf8')) if STATUS.exists() else None

def label(model_id):
    return next((name for head,name in AI.items() if model_id.startswith(head)),model_id)

def summarize(d):
    """API 답 → 화면에 쓰는 것만. 장소마다 추천한 AI와 답에 나온 순서, GenRank 페이지 이름."""
    ok=[r for r in d['responses'] if r['status']=='ok' and r.get('response_text')]
    if not ok:raise SystemExit('이번 주 답이 비어 있어 바꾸지 않았습니다.')
    places={e['name']:{'slug':e['slug'],'ai':{}} for e in d['entities']}
    for r in ok:
        for e in r['entities']:
            x=places.setdefault(e['name'],{'slug':e['slug'],'ai':{}})['ai'];a=label(r['model_id']);x[a]=min(e['rank'],x.get(a,999))
    text={label(r['model_id']):r['response_text'] for r in ok}
    # 낱말이 어느 장소를 두고 한 말인지: 쉼표나 마침표로 끊은 한 토막 안에 장소 이름이 함께 있을 때만 그 장소 이야기로 본다
    part=[(a,c) for a,t in text.items() for c in re.split(r'[,.\n]',t)]
    about={w:{n:sorted({a for a,c in part if w in c and n in c}) for n in places if any(w in c and n in c for _,c in part)} for w in WORDS}
    return {'source':'GenRank.com','endpoint':f'{BASE}/questions/{QUESTION}/results?language=ko','page':f'https://www.genrank.com/ko-kr/q/{QUESTION}','question':d['question']['text'],'week_start':d['week_start'],'measured_at':d['meta']['measured_at'],'fetched_at':d['meta']['generated_at'],
        'answers':sorted(text),'words':{w:{a:t.count(w) for a,t in text.items() if w in t} for w in WORDS},'about':about,'places':dict(sorted(places.items()))}

def week(slug,start,key):
    """한 질문의 한 주 답. 받아 둔 것이 있으면 그것을 쓰고, 없으면 받아서 저장한다."""
    f=RAW/slug/f'{start}.json'
    if f.exists():return json.loads(f.read_text(encoding='utf8'))
    d=get(f'/questions/{slug}/results',key,week=start)
    if not answered(d):raise SystemExit(f'{slug}의 {start} 답이 비어 있어 바꾸지 않았습니다.')  # 빈 답은 저장하지 않는다. 다음에 다시 받는다
    f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(d,ensure_ascii=False),encoding='utf8');time.sleep(6.2);return d  # 1분에 10번까지

answered=lambda d:[r for r in d['responses'] if r['status']=='ok' and r.get('response_text')]
def before(start,n):
    a=datetime.date.fromisoformat(start);return [str(a-datetime.timedelta(7*i)) for i in range(n)]

def talk(latest,key):
    """최근 4주, 국내 나들이 질문 여섯 개의 답에서 길과 시설을 말한 답이 몇 편인지 센다."""
    W=before(latest,4);D=[week(q,w,key) for q in (QUESTION,)+ALSO for w in W];T=[r['response_text'] for d in D for r in answered(d)]
    return {'from':W[-1],'to':W[0],'questions':{d['question']['slug']:d['question']['text'] for d in D},'answers':len(T),'words':{w:sum(bool(re.search(p,t)) for t in T) for w,p in TALK.items()}}

def history(latest,key):
    """최근 8주, 주마다 답에 나온 곳."""
    return {w:sorted({e['name'] for r in answered(week(QUESTION,w,key)) for e in r['entities']}) for w in reversed(before(latest,8))}

def load():
    return json.loads(DATA.read_text(encoding='utf8'))

def find(data,name):
    """이 서비스의 장소 이름으로 GenRank의 장소를 찾는다."""
    want=squash(ALIAS.get(name,name));return next((v for k,v in data['places'].items() if squash(k)==want),None)

def seen(data,name):
    """최근 8주, 주마다 그 장소가 답에 나왔는지. 표기가 조금 다른 이름(전주 한옥마을, 양평 세미원)도 같은 곳으로 본다."""
    mine={squash(name),squash(ALIAS.get(name,name))};same=lambda a,b:min(len(a),len(b))>=3 and (a in b or b in a)
    return [any(same(a,squash(b)) for a in mine for b in names) for names in data['history'].values()]

def main():
    key=os.environ.get('GENRANK_API_KEY')
    if not key:raise SystemExit('GENRANK_API_KEY가 없습니다. https://www.genrank.com/api-key 에서 받아 환경 변수로 넣어 주세요.')
    old=load() if DATA.exists() else None;done=[r['week_start'] for r in get('/runs',key)['runs'] if r['status']=='completed' and r['scope']=='national']
    if not done:raise SystemExit('끝난 측정이 없다는 답을 받아 바꾸지 않았습니다.')
    latest=max(done)
    if old and old['week_start']==latest and 'talk' in old:print(f'{latest} 측정이 가장 새 주입니다. 저장해 둔 것을 씁니다.');return
    new=summarize(week(QUESTION,latest,key));new['history']=history(latest,key);new['talk']=talk(latest,key)
    named=lambda x:{k for k,v in x['places'].items() if v['ai']}
    print(f"{new['question']} {new['week_start']} 측정: AI 답 {len(new['answers'])}개, 장소 {len(named(new))}곳")
    print('답에 나온 말:',', '.join(f'{w} {sum(c.values())}' for w,c in new['words'].items()))
    print(f"최근 4주 답 {new['talk']['answers']}편에서",new['talk']['words'])
    if old:print('새로 나온 곳:',', '.join(sorted(named(new)-named(old))) or '없음');print('빠진 곳:',', '.join(sorted(named(old)-named(new))) or '없음')
    known={squash(ALIAS.get(p['n'],p['n'])) for p in json.loads((H/'자료/places.json').read_text(encoding='utf8'))}
    print('아직 살펴보지 않은 이름:',', '.join(n for n in sorted(named(new)) if squash(n) not in known) or '없음')
    DATA.parent.mkdir(exist_ok=True);t=DATA.with_suffix('.tmp');t.write_text(json.dumps(new,ensure_ascii=False,indent=1),encoding='utf8');t.replace(DATA);print('data/genrank.json을 바꿨습니다. python 만들기.py로 화면을 다시 만드세요.')

if __name__=='__main__':
    try:main();note(True)
    except (SystemExit,Exception) as e:
        if os.environ.get('GENRANK_API_KEY'):note(False,str(e))  # 키를 안 넣은 것은 실패로 적지 않는다
        raise
