"""장소마다 한 장, 첫 화면 한 장 공유 그림(1200x630, 입체 길). 만들기.py를 돌리고 서버를 켠 뒤 실행: python 공유그림.py [조각/전체]"""
import json,sys,os,io,urllib.parse
from pathlib import Path
from PIL import Image,PngImagePlugin
from playwright.sync_api import sync_playwright
H=Path(__file__).resolve().parent;S=H/'docs';(S/'og').mkdir(exist_ok=True);U=os.environ.get("TEST_URL") or "http://localhost:8852/"
P=json.load(open(H/'자료/places.json',encoding='utf8'));i,n=map(int,(sys.argv[1] if len(sys.argv)>1 else '0/1').split('/'))
CSS=""".ctl,.tryit,.cap,#keep,.mybox,.hero,.find~details{display:none!important}.stage,.stage.d3{display:block!important;--side:0px!important;border:0!important}.d3 canvas{width:100%!important}.sign.long h1{font-size:60px!important;white-space:normal!important}main{max-width:none!important;padding:0!important}.top,.seek,.pick,.seen,.prep,.why,.regs,.verdict,.lead,.mode,.osm,.tabs,.res,.bar,.chips,.ai,.find,.found,.src3,footer,.back,.egh,#see,#key,h1:not(.sign h1),.jump{display:none!important}
.stage{border-radius:0!important;z-index:99!important;position:fixed!important;inset:0;margin:0!important;padding:0!important}.stage.d3 .sign{position:absolute!important;clip-path:none!important;width:600px!important;height:auto!important;left:60px;top:104px;display:block!important;overflow:visible!important}.sign h1,.sign h2{font-size:68px!important;line-height:1.15!important}.sign span{display:none}.stage{background:linear-gradient(#a9dbe4,#dcf0e6 58%,#f7ecd2)}
#road{position:absolute!important;left:600px;top:50px;width:600px!important;height:560px!important;margin:0!important}#t1{font:800 30px P;margin:0 0 14px}#t2{font:500 36px/1.4 P;margin:16px 0 0;max-width:460px;white-space:pre-line;word-break:keep-all;text-wrap:balance}
#t3{width:336px;margin:26px 0 0;zoom:1.5}#t3 span{display:block!important}#t3 .ln{height:34px}"""
def memo(t):  # 그림에 쓴 글을 파일 안에도 적어 둔다. 공유그림시험.py가 화면의 결론과 맞춰 본다
    i=PngImagePlugin.PngInfo();i.add_itxt('words',t);return i
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1200,'height':630})
    for q in P[i::n]+([None] if i==0 else []):
        s=q['n'].replace(' ','-') if q else '첫화면';g.goto('about:blank');g.goto(U+('p/'+urllib.parse.quote(s)+'/' if q else '')+'#s');g.wait_for_selector('.on');g.add_style_tag(content=CSS)
        g.evaluate("""([home,both])=>{const h=document.querySelector('.sign h1,.sign h2'),t=document.querySelector('.verdict h2 span:not([hidden])').textContent,a=document.createElement('p'),b=document.createElement('p');a.id='t1';b.id='t2';a.textContent=home?'나들이 길동무':'나들이 길동무, '+(both?'유모차 기준, ':'')+JSON.parse(document.querySelector('#data').textContent).sn;b.textContent=home?'계단과 흙길,\\n가기 전에 알려 드립니다':t;if(home)h.textContent='유모차로 가도\\n괜찮을까?',h.style.whiteSpace='pre-line',document.querySelector('.stage .sign').style.top='44px';h.before(a);h.after(b);{/* 길 한 줄: 장소 쪽의 띠를 그대로 옮긴다 */const l=document.querySelector('.way:not([hidden]) .ln');if(l&&!home){const c=document.createElement('div');c.id='t3';c.className='way';c.append(l.cloneNode(true));b.after(c)}}road3d.big=1.5;road3d.resize();road3d.trees.forEach(o=>{if(o.position.x<0)o.visible=false});road3d.trees=[]/* 글자 뒤의 나무는 뺀다 */}""",[not q,bool(q and 'w' in q)])
        if q:g.evaluate("[...document.querySelectorAll('.steps button')].pop().click()");g.wait_for_function("/처음부터/.test(document.querySelector('#push').textContent)");g.wait_for_timeout(1700)
        else:g.wait_for_timeout(4500)  # 처음 카메라 움직임이 끝난 뒤
        Image.open(io.BytesIO(g.screenshot())).convert('RGB').save(S/'og'/f'{s}.png',optimize=True,pnginfo=memo(g.evaluate("[document.querySelector('#t1').textContent,document.querySelector('#t2').textContent].join('|')")))
    b.close()
print(len(P[i::n]),'장')
