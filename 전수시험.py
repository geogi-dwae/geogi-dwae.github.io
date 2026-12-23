"""장소 58쪽 전부 시험. 실행: python 전수시험.py 너비 조각/전체 [chromium|webkit]"""
import sys,json,re,os,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
W=int(sys.argv[1]);i,n=map(int,sys.argv[2].split('/'));eng=sys.argv[3] if len(sys.argv)>3 else 'chromium'
P=json.load(open(Path(__file__).parent/'자료/places.json',encoding='utf8'))[i::n]
U=os.environ.get("TEST_URL") or "http://localhost:8852/"
# 기록이 끝나는 자리는 자료에서 따로 계산해 화면의 값과 견준다
CUT=dict(none=158,part=236,door=0,nodata=0)
def stop(g,f=''):
    if f in('all','clear','detour'):return 324
    if f=='entry':return 134
    if f=='half':return g['c']+28
    if f in('stairs','step'):return g['e']
    if f=='blocked':return 262
    if f=='bad':return g['r'][0]-22
    if f=='nodetour':return min(284,g.get('z') or 284)-22  # 기록이 끊긴 데를 넘지 않는다
    return g['e']
BAD=('half','stairs','step','blocked','bad','nodetour')
CLASH={('한림공원',7):'수유실 기록이 서로 다름',('동궁과 월지',6):'유모차 대여는 지도에만 표시'}
bad=[];ok=0
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
with sync_playwright() as p:
    b=getattr(p,eng).launch();c=b.new_context(viewport={'width':W,'height':800},reduced_motion='reduce');g=c.new_page();g.set_default_timeout(15000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)))
    X="()=>+document.querySelector('#ride').getAttribute('transform').match(/translate\\(([\\d.]+)/)[1]"
    H=lambda:g.locator('.res h2').inner_text()
    for q in P:
        N=q['n'];u=U+'p/'+urllib.parse.quote(N.replace(' ','-'))+'/';st=q['st']
        g.goto(u);g.evaluate("localStorage.clear()");D=json.loads(g.locator('#data').text_content());h0=''
        for w in 'sw':
            g.goto('about:blank');g.goto(u+'#'+w);S=D[w]['g'];k0=(q['w'][0] if w=='w' and 'w' in q else q['road']);t(S.get('c')==CUT.get(k0),f'{N}{w} 끊기는 자리');g.click('#push');g.wait_for_timeout(20);t(g.evaluate("+document.querySelector('#seen rect').getAttribute('width')")==360,N+' 민 뒤에도 가려짐');h0=H();t(len(h0)>5 and '답:' not in h0,N+' 제목')
            t(abs(g.evaluate(X)-stop(S))<1.5,f"{N} {w} 멈춘 자리 {g.evaluate(X)}")
            t(not g.locator('.pre').count(),N+' 결과가 가려져 있음')
            R=g.locator('.res').inner_text();t(('휠체어 대여' if w=='s' else '유모차 대여') not in R,N+w+' 다른 쪽 글이 섞임');t('undefined' not in g.locator('body').inner_text(),N+' undefined')
            want=[(6,'유모차 대여'),(7,'수유실')] if w=='s' else [(4,'장애인 주차'),(3,'장애인 화장실'),(5,'휠체어 대여')]
            ch=g.locator('.chips li:visible').all_inner_texts();tb=g.locator('.fac li:visible').all_inner_texts()
            if not q['c']:t(not ch and not tb,N+' 자료가 없는데 시설이 보임')
            else:
                for k,nm in want:
                    v=st[k];t((CLASH.get((N,k)) or f"{nm} {dict(y='있음',x='없음',n='기록 없음')[v]}") in ch,f"{N}{w} 시설표시 {nm} {ch}");row=[r for r in tb if r.startswith(nm)];t(len(row)==1 and dict(y='있음',x='‘없음’으로',n='기록 없음')[v] in row[0],f"{N}{w} 표 {nm} {row}")
                e=[r for r in ch if r.startswith('엘리베이터')];t(not e or e[0]=='엘리베이터 '+dict(y='있음',x='없음',n='기록 없음')[st[2]],f"{N} 엘리베이터 {e}");t(not(st[2]=='y' and not e),N+' 엘리베이터 빠짐')
                for k,nm in((0,'입구까지 가는 길'),(1,'출입문')):t(any(r.startswith(nm) and (st[k]=='y' and '없음' not in r.replace('턱 없음','').replace('턱 정보 없음','') or st[k]!='y' and dict(x='‘없음’으로',n='기록 없음')[st[k]] in r) for r in tb),f"{N} 표 {nm}")
            m=g.locator('details:visible summary')
            if m.count():m.first.click()
            qs=' '.join(g.locator('.ask [data-q]:visible').all_inner_texts());t(('휠체어' if w=='s' else '유모차') not in qs,f"{N}{w} 질문에 다른 쪽 {qs}")
            if q['c']:
                for k,word in ((6,'유모차를 빌릴'),(7,'수유실이나')) if w=='s' else ((5,'휠체어를 빌릴'),(3,'화장실이 있나요'),(4,'주차 자리가')):t((word in qs)==(st[k]=='n'),f"{N}{w} 질문 {word}")
            o=g.evaluate("document.documentElement.scrollWidth-innerWidth");t(o<=0,f"{N} 넘침 {o}")
            o=g.evaluate("[...document.querySelectorAll('button,.main,h1,h2,h3,.chips li,.ev dt')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.slice(0,20))");t(not o,f"{N} 잘림 {o}")
            o=g.evaluate("[...document.querySelectorAll('button,.main,.list a,.logo,summary,.back')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent.slice(0,20))");t(not o,f"{N} 작은 단추 {o}")
        S=D['w']['g'];A=D['w']['a'];B=lambda k:g.locator(f'.heard [data-i="{k}"]:visible');t(g.locator('.heard [data-i]:visible').count()==len(A),N+' 답 단추 수')
        for f in A:
            l=B(f).inner_text();B(f).click();g.wait_for_timeout(20)
            t(abs(g.evaluate(X)-stop(S,f))<1.5,f"{N} 들은 답 {f} {g.evaluate(X)}");t(H()=='내가 들은 답: '+l,N+' 제목 '+H());t(l in g.locator('#told').inner_text() and len(g.locator('#unknown').inner_text())>8,N+' 들은 답과 남은 모름');t(g.locator('#road text',has_text='전화:').count()==1,N+' 그림 표시');t(B(f).get_attribute('aria-pressed')=='true',N+' 눌린 단추')
            t(('#ffb59a' in g.inner_html('#road'))==(f in BAD),f'{N} {f} 나쁜 답 색')
            o=g.evaluate("(()=>{const T=[...document.querySelectorAll('#road text')].map(e=>[e.textContent,e.getBBox()]);return T.filter(([t,b],i)=>T.some(([u,c],j)=>j>i&&b.x<c.x+c.width&&c.x<b.x+b.width&&b.y+4<c.y+c.height&&c.y+4<b.y+b.height)).map(x=>x[0])})()");t(not o,f'{N} {f} 그림 글자 겹침 {o}')
            o=g.evaluate("[...document.querySelectorAll('#road text')].filter(e=>{const b=e.getBBox();return b.x<0||b.x+b.width>360.5}).map(e=>e.textContent)");t(not o,f'{N} 그림 글자 잘림 {o}');t(not re.search('NaN|undefined',g.inner_html('#road')),f'{N} 그림에 빈 값')
        g.click('.who [data-w=s]');t('답:' not in H(),N+' 휠체어 답이 유모차에 섞임');g.click('.who [data-w=w]');t(H()=='내가 들은 답: '+l,N+' 답이 안 남음')
        l0=B(A[0]).inner_text();g.goto('about:blank');g.goto(u+f'#w.{A[0]}.20261220');T=g.locator('#told').inner_text();t(H()=='보낸 사람이 들은 답: '+l0 and '보낸 사람' in T and '12월 20일' in T and '내가 적어 둔' in T,N+' 받은 링크 '+T)
        g.click('#drop');t('보낸 사람' not in H() and '보낸 사람' not in g.locator('body').inner_text(),N+' 받은 답 지우기');g.evaluate('localStorage.clear()');g.goto('about:blank');g.goto(u+f'#w.{A[0]}.20261220');B(A[0]).click();t(H()=='내가 들은 답: '+l0,N+' 새로 누르면 내 답')
        for z in ('zzz.20261220',A[0]+'.20269999',A[0]+'.20990101','0.1220'):
            g.evaluate("localStorage.clear()");g.goto('about:blank');g.goto(u+'#s.'+z);g.click('#push');t('답:' not in H(),N+' 잘못된 링크 '+z)
        k=D['s']['a'][0];B(k).click();t('내가 들은 답' in H(),N+' 유모차 답');B(k).click();t('답:' not in H(),N+' 되돌리기')
        t(all(a.endswith('#s') for a in g.evaluate("[...document.querySelectorAll('.back,.logo,.list a')].map(a=>a.getAttribute('href'))")),N+' 링크에 유모차·휠체어 표시')
    b.close()
print(eng,W,sys.argv[2],'통과',ok,'실패',len(bad));print('\n'.join(bad[:25]))
