"""GenRank API에서 이번 주 AI 답을 받아 자료/genrank/에 저장하고, 지난 저장분과 달라진 장소를 알려 준다.
실행: GENRANK_API_KEY=… python 받아오기.py [질문 슬러그 …]   (키는 환경 변수로만 받는다. 파일과 화면에 남기지 않는다)
문서: https://www.genrank.com/api/v2/docs.md"""
import json,os,sys,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
H=Path(__file__).resolve().parent;OUT=H/'자료/genrank';BASE=os.environ.get('GENRANK_BASE','https://www.genrank.com/api/v2');Q=['attractions-families-ko']
squash=lambda s:''.join(s.split()).lower()
def get(path,key,**q):
    r=urllib.request.Request(f'{BASE}{path}?{urllib.parse.urlencode(dict(language="ko",**q))}',headers={'Authorization':'Bearer '+key,'User-Agent':'python-client/1.0'})
    for n in range(4):
        try:
            with urllib.request.urlopen(r,timeout=30) as f:return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in(429,503) and n<3:time.sleep(min(60,int(e.headers.get('Retry-After') or 0) or 5*2**n));continue
            raise SystemExit(f'GenRank API가 {e.code}로 답했습니다: {path}')
        except (urllib.error.URLError,TimeoutError) as e:
            if n<3:time.sleep(2**n);continue
            raise SystemExit(f'GenRank에 연결하지 못했습니다: {path}')
def places(d):  # 장소 이름 → 추천한 AI
    name={m['model_id']:m['name'] for m in d['models']};o={}
    for r in d['responses']:
        if r['status']!='ok':continue
        for e in r['entities']:
            a=o.setdefault(e['name'],[]);n=name.get(r['model_id'],r['model_id'])
            if n not in a:a.append(n)
    return o
def main():
    key=os.environ.get('GENRANK_API_KEY')
    if not key:raise SystemExit('GENRANK_API_KEY가 없습니다. https://www.genrank.com/api-key 에서 받아 환경 변수로 넣어 주세요.')
    known={squash(p['n']) for p in json.load(open(H/'자료/places.json',encoding='utf8'))}
    for slug in sys.argv[1:] or Q:
        d=get(f'/questions/{urllib.parse.quote(slug)}/results',key);week=d['week_start'];ok=[r for r in d['responses'] if r['status']=='ok' and r.get('response_text')]
        if not ok:print(slug,week,'답이 비어 있어 저장하지 않았습니다.');continue
        w=OUT/slug;w.mkdir(parents=True,exist_ok=True);old=sorted(f for f in w.glob('*.json') if f.stem<week)
        t=w/f'{week}.tmp';t.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8');t.replace(w/f'{week}.json')
        now=places(d);before=places(json.loads(old[-1].read_text(encoding='utf8'))) if old else {}
        text=' '.join(r['response_text'] for r in ok);print(f"{slug} {week}: AI 답 {len(ok)}개, 장소 {len(now)}곳");print('  답에 나온 말:',', '.join(f'{k} {text.count(k)}' for k in('유모차','유아차','휠체어','계단','경사','무장애')))
        if old:print(f'  {old[-1].stem}보다 새로 나온 곳:',', '.join(sorted(set(now)-set(before))) or '없음');print('  빠진 곳:',', '.join(sorted(set(before)-set(now))) or '없음')
        print('  관광공사 기록을 아직 찾지 않은 이름:',', '.join(n for n in now if squash(n) not in known) or '없음')
main()
