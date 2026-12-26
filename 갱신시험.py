"""새 자료를 받다가 실패하면 화면에 알리고, 저장한 자료는 그대로 두는지. 인터넷에 연결하지 않는다. 실행: python 갱신시험.py"""
import datetime,json,os,re,subprocess,sys,tempfile
from pathlib import Path
import genrank_api as G
H=Path(__file__).resolve().parent;ok=0;bad=[]
def t(c,m):
    global ok
    if c:ok+=1
    else:bad.append(m)
before=G.DATA.read_bytes();had=G.STATUS.read_bytes() if G.STATUS.exists() else None
try:
    # 1. 여러 까닭으로 받지 못하게 하면 실패를 적는다. 답을 꾸며 넣고 인터넷에는 연결하지 않는다
    HEAD="import genrank_api as G,runpy,time,io,http.client,urllib.request as U,urllib.error as E\ntime.sleep=lambda s:0\ndef no(*a,**k):\n    "
    HOW={'연결 안 됨':"raise E.URLError('x')",'끊김':"raise http.client.RemoteDisconnected('x')",'받다 만 답':"raise http.client.IncompleteRead(b'')",'붐빔':"raise E.HTTPError('u',429,'x',{'Retry-After':'Wed, 21 Oct 2026 07:28:00 GMT'},io.BytesIO())",'키가 틀림':"raise E.HTTPError('u',401,'x',{},io.BytesIO())",'JSON이 아님':"return io.BytesIO(b'<html>')",'빈 측정 목록':"return io.BytesIO(b'{\"runs\":[]}')"}
    for k,v in HOW.items():
        G.STATUS.unlink(missing_ok=True)
        r=subprocess.run([sys.executable,'-c',HEAD+v+"\nU.urlopen=no\nrunpy.run_path('genrank_api.py',run_name='__main__')"],cwd=H,env=os.environ|{'GENRANK_API_KEY':'비밀열쇠','PYTHONUTF8':'1'},capture_output=True,text=True,encoding='utf8')
        s=G.status();t(r.returncode!=0 and s and not s['ok'] and s['why'],k+' 실패를 적음');t('비밀열쇠' not in json.dumps(s,ensure_ascii=False)+r.stdout+r.stderr,k+' 키가 새지 않음');t(G.DATA.read_bytes()==before,k+' 저장한 자료는 그대로')
    # 2. 새 측정이 나올 때가 지났으면 모든 쪽에 보이고, 아직이면(지금 자료가 가장 새 자료) 보이지 않는다
    W=datetime.date.fromisoformat(G.load()['week_start'])
    for n,see in((7,True),(5,False)):
        G.STATUS.write_text(json.dumps({'at':str(W+datetime.timedelta(n)),'ok':False,'why':'시험'}),encoding='utf8')
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable,'만들기.py'],cwd=H,env=os.environ|{'OUT':d,'PYTHONUTF8':'1'},check=True,capture_output=True)
            F=[f for g in('index.html','ai/index.html','p/*/index.html','r/*/index.html','q/*/index.html') for f in Path(d).glob(g)];t(len(F)>60,f'쪽 {len(F)}')
            for f in F:
                m=re.findall(r'<p class="old"([^>]*)>([^<]*)</p>',f.read_text(encoding='utf8'));t(m and all(('hidden' not in a and '새 추천 자료를 받지 못했습니다' in x) if see else 'hidden' in a for a,x in m),f'{n}일 {f.parent.name}')
finally:
    G.STATUS.write_bytes(had) if had is not None else G.STATUS.unlink(missing_ok=True)
print('갱신 통과',ok,'실패',len(bad));print('\n'.join(bad))
