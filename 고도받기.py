"""장소 둘레 21x21 격자의 땅 높이를 받는다(미국 SRTM 위성 측정 30m 간격, 공공 자료, opentopodata.org 무료 창구). 나무나 건물 높이가 섞일 수 있어 어림값이다."""
import json,math,time,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent/'자료/지도';F=O/'고도.json';out=json.load(open(F,encoding='utf8')) if F.exists() else {};N=21
for n,(la,lo,r) in json.load(open(O/'고른위치.json',encoding='utf8')).items():
    if n in out:continue
    kx=111320*math.cos(math.radians(la));pt=[(la-(r*1.15)*(2*j/(N-1)-1)/110950,lo+(r*1.15)*(2*i/(N-1)-1)/kx) for j in range(N) for i in range(N)];v=[]
    for k in range(0,len(pt),100):
        for t in range(4):
            try:
                q=urllib.request.Request('https://api.opentopodata.org/v1/srtm30m',data=json.dumps({'locations':'|'.join(f'{a:.5f},{b:.5f}' for a,b in pt[k:k+100])}).encode(),headers={'Content-Type':'application/json','User-Agent':'python-client/1.0'})
                v+=[x['elevation'] for x in json.load(urllib.request.urlopen(q,timeout=40))['results']];break
            except Exception as e:print('다시',n,e,flush=True);time.sleep(5*(t+1))
        time.sleep(1.2)
    if len(v)==N*N:out[n]=dict(r=r*1.15,n=N,v=v);F.write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
    print(n,min(v,default=0),max(v,default=0),flush=True)
