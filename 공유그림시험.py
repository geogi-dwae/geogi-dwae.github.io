"""공유 그림에 쓴 글이 지금 화면의 결론과 같은지 본다. 다르면 공유그림.py를 다시 돌린다: python 공유그림시험.py"""
import json,re
from pathlib import Path
from PIL import Image
S=Path(__file__).resolve().parent/'docs';ok=0;bad=[]
for f in sorted((S/'p').glob('*/index.html')):
    d=json.loads(re.search(r'id="data">(.*?)</script>',f.read_text(encoding='utf8'),re.S)[1]);g=S/'og'/f'{f.parent.name}.png'
    a,_,b=(Image.open(g).info.get('words','') if g.exists() else '').partition('|');flat=lambda t:re.sub(r'\s+',' ',t).strip()
    if flat(b)==flat(re.sub('<[^>]+>','',d['s']['h'])) and a.endswith(d['sn']):ok+=1
    else:bad.append((f.parent.name,b,d['s']['h']))
print('공유 그림 통과',ok,'실패',len(bad));print(*bad,sep='\n')
