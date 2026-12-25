"""계단, 턱, 가파른 길, 찻길이 확인된 곳에서 전화 답을 어떻게 섞어 눌러도 그 경고가 결론에서 사라지지 않는지 본다. 규칙은 화면 코드와 따로 여기에 다시 썼다: python 위험시험.py 0/1"""
import os,sys,json,re,itertools
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright
S=Path(__file__).resolve().parent/'docs/p';i,n=map(int,sys.argv[1].split('/'));U=(os.environ.get('TEST_URL') or 'http://127.0.0.1:8852/%EA%B1%B0%EA%B8%B0%EB%8F%BC_v3/docs/')+'p/';BAD={'noride','hard','half','stairs','step','blocked','bad','nodetour'};EX=['bump','steep','mud','st','lift']
ok=0;bad=[]
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport=dict(width=390,height=844),reduced_motion='reduce');g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
    for f in sorted(S.glob('*/index.html'))[i::n]:
        d=json.loads(re.search(r'id="data">(.*?)</script>',f.read_text(encoding='utf8'),re.S)[1])
        for w in 'sw':
            h=d[w]['hz']
            if not h:continue
            for fx in ['care',*d[w]['a']]:
                for x in ([],*[[e] for e in EX],['bump','mud'],['bump','steep'],['st','way']):
                    if fx=='care' and not x:continue
                    g.goto('about:blank');g.goto(U+quote(f.parent.name)+f'/#{w}.{fx}.20261226'+('.'+'-'.join(x) if x else ''))
                    B=g.locator('.badge:visible');t=B.inner_text();k=B.get_attribute('data-k');H=g.locator('.verdict h2').inner_text().replace('\n',' ');st=g.locator('.steps').inner_text().replace('\n',' ')
                    # in 안쪽 계단(누리집), st 가는 길 계단(지도), 나머지는 입구 앞의 턱·비탈·오르막·찻길과 숲 흙길
                    if h['k']=='in':good=fx in BAD or fx in('all','detour') and k in'bh' or k=='h' and h['h'] in H and '계단' in t and '계단' in st
                    elif h['k']=='st':good=k in'bh' and '계단' in t and '계단' in H and '계단' in st and (k=='h' or fx in('all','entry','detour') and 'lift' not in x)
                    else:good=(h['h'] in H or 'steep' in x and '가파른' in H) and h['s'] in st and (k in'bh' or h['k']=='dirt' and fx=='fine') and (h['s'][-2:] in t or '턱' in t or '비탈' in t or '오르막' in t or '가파른' in t)
                    good=good and '들은 답' in H and '못 씀도' not in t and H.count('피해 가는 길이 있대요')<2
                    if good:ok+=1
                    else:bad.append((d['n'],w,fx,x,k,t,H,st))
    b.close()
print('위험 조합 통과',ok,'실패',len(bad),er[:3]);print(*bad[:12],sep='\n')
