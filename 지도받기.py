"""오픈스트리트맵에서 장소 둘레의 실제 길, 계단, 건물, 물을 받아 자료/지도/에 저장한다. 이미 받은 곳은 건너뛴다.
자료: © OpenStreetMap contributors, ODbL. 실행: python 지도받기.py [위치|길]"""
import json,sys,time,urllib.parse,urllib.request
from pathlib import Path
H=Path(__file__).resolve().parent;O=H/'자료/지도';UA={'User-Agent':'python-client/1.0','Accept-Language':'ko'}
P=json.load(open(H/'자료/places.json',encoding='utf8'));L=O/'위치.json';pos=json.load(open(L,encoding='utf8')) if L.exists() else {}
def get(u,data=None,t=90):
    for n in range(1 if data else 3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=t) as f:return json.load(f)
        except Exception as e:
            err=e;time.sleep(20)
    print('실패',u[:60],err,flush=True)
def where():
    for p in P:
        if p['n'] in pos:continue
        r=[]
        for q in (p['n'],p['n']+' '+p['r'].split()[-1],p['n'].replace(' ','')):
            r=get('https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode(dict(q=q,format='jsonv2',countrycodes='kr',limit=5))) or [];time.sleep(1.1)
            if r:break
        pos[p['n']]=[dict(lat=float(a['lat']),lon=float(a['lon']),k=a.get('category','')+'/'+a['type'],osm=f"{a['osm_type']}/{a['osm_id']}",name=a['display_name'],bb=a['boundingbox']) for a in r]
        L.write_text(json.dumps(pos,ensure_ascii=False,indent=1),encoding='utf8');print(p['n'],'|',p['r'],'|',[(a['k'],a['name'][:60]) for a in pos[p['n']][:2]],flush=True)
def roads():
    pick=json.load(open(O/'고른위치.json',encoding='utf8'));t0=time.time()
    file=lambda n:O/(n.replace(' ','-')+'.json')
    for turn in range(60):
        left=[n for n in pick if not file(n).exists()];print('남은 곳',len(left),flush=True)
        if not left or time.time()-t0>3300:break
        for n in left:
            lat,lon,rad=pick[n];a=f'(around:{rad},{lat},{lon})'
            q=f'[out:json][timeout:60];(way[highway]{a};way[building]{a};way[natural~"^(water|wood|beach|sand|coastline)$"]{a};way[waterway]{a};relation[natural=water]{a};way[leisure]{a};way[landuse~"^(forest|grass)$"]{a};node[entrance]{a};node[barrier]{a};node[highway~"^(bus_stop|elevator)$"]{a};node[railway=subway_entrance]{a};nwr[amenity~"^(parking|toilets)$"]{a};nwr[wheelchair]{a};nwr[tourism]{a};);out body geom;'
            d=get(['https://overpass-api.de/api/interpreter','https://lz4.overpass-api.de/api/interpreter','https://z.overpass-api.de/api/interpreter'][(turn+left.index(n))%3],urllib.parse.urlencode({'data':q}).encode())
            if not d or 'elements' not in d or d.get('remark'):time.sleep(9);continue
            file(n).write_text(json.dumps(d,ensure_ascii=False),encoding='utf8');e=d['elements'];h=[x['tags']['highway'] for x in e if 'highway' in x.get('tags',{})]
            print(n,len(e),'걷는 길',sum(x in('footway','path','pedestrian','steps') for x in h),'계단',h.count('steps'),'바닥',sum('surface' in x.get('tags',{}) for x in e),'휠체어',sum('wheelchair' in x.get('tags',{}) for x in e),flush=True);time.sleep(3)
(where if len(sys.argv)<2 or sys.argv[1]=='위치' else roads)()
