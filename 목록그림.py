"""지역, 질문, 길 안내, 덜컹한 자리, AI 이야기 쪽의 공유 그림(1200x630). 만들기.py를 돌린 뒤 실행: python 목록그림.py"""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent;S=H/'docs';F=lambda n,s:ImageFont.truetype(str(H/f'글꼴/Pretendard-{n}.ttf'),s)
P=json.loads((H/'자료/places.json').read_text(encoding='utf8'));R={}
for p in P:R.setdefault(p['r'].split()[0],[]).append(p['n'].replace(' ','-'))
def card(name,title,sub,pics):
    im=Image.new('RGB',(1200,630),'#0a5c42');d=ImageDraw.Draw(im);d.text((70,60),'나들이 길동무',font=F('ExtraBold',34),fill='#ffd338')
    for i,t in enumerate(title):d.text((70,112+i*80),t,font=F('ExtraBold',64),fill='#fff')
    d.text((70,122+80*len(title)),sub,font=F('Medium',32),fill='#dff0e8');k=len(pics);w=1060 if k==1 and name=='bump' else 560 if k==1 else 337;h=236 if w==560 else 210
    for i,f in enumerate(pics):
        q=Image.open(f).convert('RGB');r=max(w/q.width,h/q.height);q=q.resize((round(q.width*r),round(q.height*r)),Image.LANCZOS);x=(q.width-w)//2;y=(q.height-h)//2;m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),24,fill=255);im.paste(q.crop((x,y,x+w,y+h)),(1130-w if k==1 and w<1060 else 70+i*(w+24),580-h),m)
    im.save(S/'og'/f'{name}.png',optimize=True)
th=lambda ns:[S/'t'/f'{n}.jpg' for n in ns if (S/'t'/f'{n}.jpg').exists()][:3]
for k,v in R.items():card(f'r-{k}',[f'{k} 나들이,','유모차·휠체어로 괜찮을까?'],f'AI가 추천한 {len(v)}곳의 길을 미리 확인하세요',th(v))
card('q-가족이-가기-좋은-명소',['가족이 가기 좋은 명소,','유모차·휠체어로 괜찮을까?'],'여섯 가지 AI의 추천과 관광공사 안내를 맞춰 봤습니다',th([p['n'].replace(' ','-') for p in P if p['ai']]))
card('walk',['계단이 나오기 전에','말로 알려 드립니다'],'주차장이나 정류장에서 내려 켜 주세요',th(['남산케이블카','제주민속촌','수원-화성']))
card('bump',['다니기만 하면','덜컹한 자리가 남습니다'],'유모차나 휠체어에 단 휴대폰이 턱과 돌길을 느낍니다',[H/'덜컹/그림.png'])
card('ai',['AI가 추천한 곳,','가는 길은 어떤가요?'],'AI 답 156편에서 계단과 유모차 이야기를 세어 봤습니다',th(['고수동굴','비자림','서울식물원']))
print(len(R)+4,'장')
