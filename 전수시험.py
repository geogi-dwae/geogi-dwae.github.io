"""장소 58쪽 전부 시험. 실행: python 전수시험.py 너비 조각/전체 [chromium|webkit]"""
import sys,json,re,os,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
import 시험준비
W=int(sys.argv[1]);i,n=map(int,sys.argv[2].split('/'));eng=sys.argv[3] if len(sys.argv)>3 else 'chromium'
P=json.load(open(Path(__file__).parent/'자료/places.json',encoding='utf8'))[i::n]
U=os.environ.get("TEST_URL") or "http://localhost:8852/"
# 기록이 끝나는 자리는 자료에서 따로 계산해 화면의 값과 견준다
CUT=dict(none=158,part=236,door=0,nodata=0)
def stop(g,f=''):
    f=dict(ride='entry',noride='hard').get(f,f)
    if f in('all','clear','detour'):return 324
    if f=='entry':return 134
    c=g.get('c');c=158 if c==0 else c
    if f=='half':return c+28
    if f=='step':return g['e']
    if f=='hard':return 44 if g.get('boat') else 84
    if f=='stairs' or f=='nodetour' and c is not None:return c-24
    if f=='blocked':return 262
    if f=='bad':return g['r'][0]-22
    if f=='nodetour':return min(284,g.get('z') or 284)-22  # 기록이 끊긴 데를 넘지 않는다
    return g['e']
HILL='알파카월드 경기도어린이박물관 용인농촌테마파크 대전오월드'.split()  # 입구까지 오르막일 수 있어 그것부터 묻는 곳
BAD=('noride','hard','half','stairs','step','blocked','bad','nodetour')
CLASH={('한림공원',7):'수유실 안내가 서로 다름',('동궁과 월지',6):'유모차 대여는 지도에만 나옴'}
def care(q):  # 지도에서 따로 읽은 입구 앞 조심할 것
    f=Path(__file__).parent/'자료/지도/화면'/(q['n'].replace(' ','-')+'.json')
    if not f.exists():return False
    i=json.load(open(f,encoding='utf8'))['i'];return bool(i['kb'] or i['stp'] or not i['free'])
bad=[];ok=0
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
with sync_playwright() as p:
    b=getattr(p,eng).launch();c=b.new_context(viewport={'width':W,'height':800},reduced_motion='reduce');g=c.new_page();g.set_default_timeout(15000);g.on('pageerror',lambda e:bad.append('오류 '+str(e)))
    X="()=>+document.querySelector('#ride').getAttribute('transform').match(/translate\\(([\\d.]+)/)[1]"
    def H():  # 확인된 위험을 덧붙인 말은 떼고 견준다. 그 말이 있어야 할 때 있는지는 위험시험.py가 조합 전부로 본다
        s=g.locator('.verdict h2').inner_text();Z=g.evaluate("(()=>{const d=JSON.parse(document.querySelector('#data').textContent),w=document.querySelector('.who [aria-pressed=true]').dataset.w;return d[w].hz})()") or {}
        for x in(Z.get('h'),Z.get('a'),'지도에 그려진 길에는 계단이 있으니 어느 길인지 물어보세요'):s=s.replace('. '+x,'') if x and '들은 답' in s else s
        return s
    for q in P:
        N=q['n'];u=U+'p/'+urllib.parse.quote(N.replace(' ','-'))+'/';st=q['st']
        g.goto(u);g.evaluate("localStorage.clear()");D=json.loads(g.locator('#data').text_content());h0=''
        for w in 'sw':
            g.goto('about:blank');g.goto(u+'#'+w);bk=g.locator('.badge:visible').get_attribute('data-k');go_=g.locator('#go');t((go_.inner_text()=='길찾기' and 'map.kakao.com' in go_.get_attribute('href')) if bk=='a' else (go_.get_attribute('href')=='tel:'+q['tel'] if q['tel'] else '번호' in go_.inner_text()),f'{N}{w} 다음 할 일 {go_.inner_text()}');t(g.locator('#next:visible').count()==(bk!='a') and (bk=='a' or g.locator('.q1:visible').inner_text().replace('\u00a0',' ').replace('\n',' ')==D[w]['q']),f'{N}{w} 물을 말');t(re.search('20\\d\\d년|안내 없음',g.locator('.when:visible').inner_text()),f'{N}{w} 기록 날짜');g.evaluate("document.querySelectorAll('.prep details').forEach(e=>e.open=true)");S=D[w]['g'];k0=(q['w'][0] if w=='w' and 'w' in q else q['road']);t(S.get('c')==(158 if N=='남산케이블카' else CUT.get(k0)),f'{N}{w} 끊기는 자리');g.click('#push');g.wait_for_timeout(20);g.evaluate("document.querySelectorAll('.facs').forEach(e=>e.open=true)");h0=H();t(len(h0)>5 and '답:' not in h0,N+' 제목')
            t(abs(g.evaluate(X)-stop(S))<1.5,f"{N} {w} 멈춘 자리 {g.evaluate(X)}")
            ST=D[w]['st'];B2=dict(ok='다닐 수 있음',mostly='조심할 곳 있음',dirt='조심할 곳 있음',slope='조심할 곳 있음',steps='조심할 곳 있음',part='안쪽은 전화 확인',none='안쪽은 전화 확인',door='입구부터 전화 확인',nodata='입구부터 전화 확인')[k0];B2='입구부터 전화 확인' if care(q) or k0 in('none','part') and (N in HILL or q.get('way')=='공간이 넓음') else B2;t(bool(D[w]['gate'])==(care(q) or N in HILL or N=='비자림'),f'{N}{w} 입구부터 묻기');B2=(lambda i:'가는 길에 계단' if not i['free'] else '가는 길에 턱' if i['kb'] else '가는 길에 가파른 곳')(json.load(open(__import__('pathlib').Path(__file__).parent/'자료/지도/화면'/(N.replace(' ','-')+'.json'),encoding='utf8'))['i']) if care(q) else '입구까지 대부분 찻길' if B2 in('안쪽은 전화 확인','다닐 수 있음') and (lambda f:f.exists() and (lambda i:i['free'] and i['sf']['car']>=i['len']/2)(json.loads(f.read_text(encoding='utf8'))['i']))(__import__('pathlib').Path(__file__).parent/'자료/지도/화면'/(N.replace(' ','-')+'.json')) else ('입구까지 '+(lambda y:y if y.endswith('경사로') else ('휠체어 가능' if w=='w' else '휠체어 길 있음') if y=='휠체어 접근 가능' else y)(q['way']) if q.get('way') not in(None,'있음') else '입구까지만 확인됨') if B2=='안쪽은 전화 확인' else B2;t(g.locator('.badge:visible').inner_text()=={'고수동굴':'안쪽에 계단 많음','성산일출봉':'정상 길에 계단'}.get(N) or g.locator('.badge:visible').inner_text()==B2,f'{N}{w} 결론 표시')
            t(g.locator('.steps button').count()==len(ST)>=2 and ST[0]['k']==({'고수동굴':'unk','성산일출봉':'warn'}[N] if q.get('url') else 'unk' if st[0]!='y' or (q.get('way') or '').startswith('흙') else 'warn' if care(q) or ST[0]['s'].endswith(('대부분 찻길','절반이 찻길')) or ST[0]['s'] in('오르막일 수 있음','배 타고 들어감') else 'unk' if ST[0]['s']=='앞은 넓고, 턱은 모름' else 'ok'),f'{N}{w} 단계');t((ST[1]['k']=='unk')==(k0 in('none','part','door','nodata') or (N,w)==('에코랜드 테마파크','w')),f'{N}{w} 안쪽 표시 {ST[1]}');t(('f' in S or 'm' in S or N=='세미원')==(len(ST)==3 or N=='고수동굴'),f'{N}{w} 조심할 곳 단계')
            for z_ in range(len(ST)):g.locator('.steps button').nth(z_).click();t(g.locator('#hint').text_content().replace('\u2060','')==ST[z_]['e'].replace('\u2060','') and not(ST[z_]['e'] and ST[z_]['e'] in h0),f'{N}{w} 단계 설명 {z_}')
            pk=re.sub(r'\s+',' ',' '.join(g.locator('.pack:visible li').all_inner_texts()))
            for k_,nm_ in ((6,'유모차 대여'),(7,'수유실')) if w=='s' else ((4,'장애인 주차'),(3,'장애인 화장실'),(5,'휠체어 대여')):t(not q['c'] or (N,k_) in CLASH or (f'{nm_} '+dict(y='있습니다',x='없다고',n='정보가 없습니다')[st[k_]]) in pk,f'{N}{w} 챙길 것 {nm_} {pk}')
            R=g.locator('.res').inner_text();t(('휠체어 대여' if w=='s' else '유모차 대여') not in R,N+w+' 다른 쪽 글이 섞임');t('undefined' not in g.locator('body').inner_text(),N+' undefined')
            want=[(6,'유모차 대여'),(7,'수유실')] if w=='s' else [(4,'장애인 주차'),(3,'장애인 화장실'),(5,'휠체어 대여')]
            ch=g.locator('.chips li:visible').all_inner_texts();tb=g.locator('.fac li:visible').all_inner_texts()
            if not q['c']:t(not ch and not tb,N+' 자료가 없는데 시설이 보임')
            else:
                for k,nm in want:
                    v=st[k];t(any(nm in c and c.endswith('있음') for c in ch)==(v=='y' and (N,k) not in CLASH),f"{N}{w} 시설표시 {nm} {ch}");row=[r for r in tb if r.startswith(nm)];t(len(row)==1 and dict(y='있음',x='‘없음’으로',n='정보 없음')[v] in row[0],f"{N}{w} 표 {nm} {row}")
                e=[r for r in ch if '엘리베이터' in r];t(not e or e[0].endswith('있음')==(st[2]=='y'),f"{N} 엘리베이터 {e}");t(not(st[2]=='y' and not e and N not in('전주한옥마을','세미원')),N+' 엘리베이터 빠짐')
                for k,nm in((0,'입구까지 가는 길'),(1,'출입문')):t(any(r.startswith(nm) and (N=='비자림' and k==0 and '입구 앞은 정보 없음, 숲 오솔길은 흙길' in r or st[k]=='y' and '없음' not in r.replace('턱 없음','').replace('턱 정보 없음','') or st[k]!='y' and dict(x='‘없음’으로',n='정보 없음')[st[k]] in r) for r in tb),f"{N} 표 {nm}")
            m=g.locator('.ask details:visible summary')
            t(not m.count() or m.first.evaluate('e=>e.parentNode.open'),N+' 함께 물을 것이 펼쳐짐')
            qs=' '.join(g.locator('.ask [data-q]:visible').all_inner_texts());t(('휠체어' if w=='s' else '유모차') not in qs,f"{N}{w} 질문에 다른 쪽 {qs}")
            if q['c']:
                for k,word in ((6,'유모차를 빌릴'),(7,'수유실이나 기저귀 가는 곳이 있나요')) if w=='s' else ((5,'휠체어를 빌릴'),(3,'화장실이 있나요'),(4,'주차 자리가')):t((word in qs)==(st[k]=='n'),f"{N}{w} 질문 {word}")
            o=g.evaluate("document.documentElement.scrollWidth-innerWidth");t(o<=0,f"{N} 넘침 {o}")
            o=g.evaluate("[...document.querySelectorAll('button,.main,h1,h2,h3,.chips li,.ev dt:not(.sr)')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.slice(0,20))");t(not o,f"{N} 잘림 {o}")
            o=g.evaluate("[...document.querySelectorAll('button,.main,.list a,.logo,summary,.back')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent.slice(0,20))");t(not o,f"{N} 작은 단추 {o}")
        S=D['w']['g'];A=D['w']['a'];B=lambda k:(g.evaluate("document.querySelectorAll('.prep details').forEach(e=>e.open=true)"),g.locator(f'.heard [data-i="{k}"]:visible'))[1];t(g.locator('.heard [data-i]:visible').count()==len(A)-(2 if N in('대전오월드','비자림') else 5 if care(q) or N in HILL else dict(door=5,nodata=5,none=2,part=2).get(k0,0)),N+' 답 단추 수')
        def say(f):  # 이어서 들은 답은 앞 답과 합쳐 보여야 한다
            l=g.locator(f'.heard [data-i="{f}"]').first.text_content();c=S.get('c');wh=D['wh'];t(len(wh)>2 and wh[-1] in '을를',N+' 피할 것')
            if f=='detour':return '계단이 있지만 '+('입구부터 ' if q.get('way')=='공간이 넓음' and not care(q) else '')+'피해 가는 길이 있대요' if c is not None else wh+' 피해 가는 길이 있대요'
            if f=='nodetour':return '계단이 있고, 피해 가는 길은 없대요' if c is not None else wh+' 피해 가는 길은 없대요'
            if f=='fine' and S.get('f'):return l+'. 바깥 길 경사는 따로 조심하세요'
            return '입구부터 안쪽까지 계단 없이 갈 수 있대요' if f=='all' and (c==0 or care(q) or N in HILL or q.get('way')=='공간이 넓음') else l
        def go(f):
            for up in((['entry'] if (S.get('c')==0 or care(q) or N in HILL) and f in('all','half','stairs','detour','nodetour') or N=='비자림' and f in('fine','bad') else [])+(['stairs'] if S.get('c') is not None and f in('detour','nodetour') else [])):
                if B(up).get_attribute('aria-pressed')!='true':B(up).click()
            l=say(f);B(f).click();return l
        for f in A:
            l=go(f);g.wait_for_timeout(20);t(g.locator('#next .q1:not([hidden]),.ask .big:not([hidden])').first.text_content() not in('',D['w']['u']) and '이어서' in g.locator('#askl').text_content(),N+' 이어서 물을 말');t(g.locator('#other:visible').count()==(f in BAD),N+' 다른 곳 단추');t(g.locator('.badge:visible').get_attribute('data-k')!='a' or f not in BAD+('entry',),f'{N} {f} 초록 표시')
            t(abs(g.evaluate(X)-stop(S,f))<1.5,f"{N} 들은 답 {f} {g.evaluate(X)}");t(H()=='내가 들은 답: '+l,N+' 제목 '+H());t(l in g.locator('#hint').inner_text() or any(x in g.locator('.steps').inner_text() for x in ('전화:','만 어려움','피해 갈 수 없음','가기 어려움','비 오면','비 와도','갈 수 있음','피하는 길','가는 길 있음')),N+' 단계에 들은 답');t(f not in('all','half','stairs','detour','nodetour') or not re.search('입구에서 안쪽까지 계단|안에서 .*못 가는',' '.join(g.locator('.ask li:visible').all_inner_texts())),f'{N} {f} 들은 것을 또 물음');t(g.locator('#p1.done').count()==1,N+' 준비 끝낸 표시');t(l in g.locator('#told').inner_text() and len(g.locator('#unknown').inner_text())>8,N+' 들은 답과 남은 모름');t(g.locator('#road text',has_text='전화:').count()==1,N+' 그림 표시');t(B(f).get_attribute('aria-pressed')=='true',N+' 눌린 단추')
            t(('#ffb59a' in g.inner_html('#road'))==(f in BAD),f'{N} {f} 나쁜 답 색')
            o=g.evaluate("(()=>{const T=[...document.querySelectorAll('#road text')].map(e=>[e.textContent,e.getBBox()]);return T.filter(([t,b],i)=>T.some(([u,c],j)=>j>i&&b.x<c.x+c.width&&c.x<b.x+b.width&&b.y+4<c.y+c.height&&c.y+4<b.y+b.height)).map(x=>x[0])})()");t(not o,f'{N} {f} 그림 글자 겹침 {o}')
            o=g.evaluate("[...document.querySelectorAll('#road text')].filter(e=>{const b=e.getBBox();return b.x<0||b.x+b.width>360.5}).map(e=>e.textContent)");t(not o,f'{N} 그림 글자 잘림 {o}');t(not re.search('NaN|undefined',g.inner_html('#road')),f'{N} 그림에 빈 값')
        g.click('.who [data-w=s]');t('답:' not in H(),N+' 휠체어 답이 유모차에 섞임');g.click('.who [data-w=w]');t(H()=='내가 들은 답: '+l,N+' 답이 안 남음')
        l0=say(A[0]);g.goto('about:blank');g.goto(u+f'#w.{A[0]}.20261220');T=g.locator('#told').inner_text();t(H()=='보낸 사람이 들은 답: '+l0 and '보낸 사람' in T and '12월 20일' in T and '내가 적어 둔' in T,N+' 받은 링크 '+T)
        g.click('#drop');t('보낸 사람' not in H() and '보낸 사람' not in g.locator('body').inner_text(),N+' 받은 답 지우기');g.evaluate('localStorage.clear()');g.goto('about:blank');g.goto(u+f'#w.{A[0]}.20261220');B(A[0]).click();t(H()=='내가 들은 답: '+l0,N+' 새로 누르면 내 답')
        for z in ('zzz.20261220',A[0]+'.20269999',A[0]+'.20990101','0.1220'):
            g.evaluate("localStorage.clear()");g.goto('about:blank');g.goto(u+'#s.'+z);t('답:' not in H(),N+' 잘못된 링크 '+z)
        k=D['s']['a'][0];B(k).click();t('내가 들은 답' in H(),N+' 유모차 답');B(k).click();t('답:' not in H(),N+' 되돌리기')
        t(all(a.endswith('#s') for a in g.evaluate("[...document.querySelectorAll('.back,.logo,.list a')].map(a=>a.getAttribute('href'))")),N+' 링크에 유모차·휠체어 표시')
    b.close()
print(eng,W,sys.argv[2],'통과',ok,'실패',len(bad));print('\n'.join(bad[:25]))
