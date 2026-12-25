"""휴대폰을 눕혔을 때 옆으로 밀리거나 작게 줄지 않는지. 실행: python 눕힘시험.py [chromium|webkit]"""
import os,sys,urllib.parse
from playwright.sync_api import sync_playwright
import 시험준비
Q=urllib.parse.quote;U=os.environ.get("TEST_URL","http://localhost:8852/");ok=0;bad=[]
with sync_playwright() as p:
    for eng in sys.argv[1:] or('chromium','webkit'):
        b=getattr(p,eng).launch()
        for w,h in((568,320),(667,375),(844,390),(932,430)):
            c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True);g=c.new_page()
            for u in('','p/'+Q('수원-화성')+'/','p/'+Q('비자림')+'/','r/'+Q('제주')+'/','q/'+Q('가족이-가기-좋은-명소')+'/','walk/?p='+Q('남산케이블카')):
                g.goto(U+u,wait_until='domcontentloaded')
                if u[:1]=='p':
                    try:g.wait_for_selector('.stage.on',timeout=9000)
                    except Exception:bad.append(f'{eng} {w} {u} 그림이 안 열림')
                g.wait_for_timeout(400);o=g.evaluate(f'[document.documentElement.scrollWidth-{w},innerWidth-{w}]')
                if max(o)<=0:ok+=1
                else:bad.append(f'{eng} {w}x{h} {urllib.parse.unquote(u)} 넘침 {o}')
            c.close()
        b.close()
print('눕힘 통과',ok,'실패',len(bad));print('\n'.join(bad))
