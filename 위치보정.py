"""지도받기.py 위치 결과에서 못 찾거나 엉뚱한 곳을 다른 이름으로 다시 찾는다. 실행: python 위치보정.py"""
import json,time,urllib.parse,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent/'자료/지도';UA={'User-Agent':'python-client/1.0','Accept-Language':'ko'}
Q={'원대리 자작나무숲':['인제 자작나무숲','속삭이는 자작나무 숲','원대리 자작나무'],'수원 화성':['장안문 수원','화성행궁','팔달문'],'서울숲':['서울숲공원','서울숲 방문자센터'],'창덕궁과 후원':['창덕궁','돈화문'],'캐리비안베이':['캐리비안 베이','Caribbean Bay 용인'],'국립어린이과학관':['국립어린이과학관 창경궁로 과학관'],'전주한옥마을':['전주 경기전','전주한옥마을 관광안내소'],'울진 망양해변':['망양정해수욕장','망양해수욕장','망양정'],'하동 십리벚꽃길':['십리벚꽃길','화개장터','쌍계사'],'만천하스카이워크':['만천하 스카이워크','만천하테마파크','단양 만천하'],'경주 황리단길':['황리단길','포석로 경주'],'강릉 오죽헌':['오죽헌','오죽헌시립박물관'],'강릉 안목해변':['안목해변','안목해수욕장','강릉커피거리'],'경기도어린이박물관':['경기도 어린이박물관','경기도박물관'],'안동 하회마을':['하회마을','안동하회마을'],'파주 타조마을':['타조마을 파주','파주 타조'],'아침고요가족동물원':['아침고요 가족동물원'],'제주김녕미로공원':['김녕미로공원','김녕 미로공원'],'키덜트뮤지엄':['키덜트 뮤지엄 경주','한국대중음악박물관'],'밀양 얼음골':['얼음골 밀양','밀양 천황산 얼음골','얼음골 결빙지'],'남산케이블카':['남산케이블카'],'쏠비치 삼척':['쏠비치삼척'],'한탄강 물윗길':['한탄강 물윗길 태봉대교','순담계곡','직탕폭포']}
out={}
for n,qs in Q.items():
    for q in qs:
        u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode(dict(q=q,format='jsonv2',countrycodes='kr',limit=6))
        try:r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
        except Exception as e:r=[];print('실패',q,e)
        time.sleep(1.1);out[n+'|'+q]=[(round(float(a['lat']),5),round(float(a['lon']),5),a.get('category','')+'/'+a['type'],a['display_name'][:75]) for a in r]
        print(n,'|',q,*out[n+'|'+q],sep='\n   ',flush=True)
(O/'위치_다시.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
