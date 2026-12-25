"""입체를 못 그리는 기기에 보여 줄 장소 그림 58장 → 자료/멈춘그림/*.jpg. 실행: python 멈춘그림.py  (만들기.py를 한 번 돌리고 8852 서버가 켜져 있어야 한다)
화면의 입체 길을 그대로 찍되, 움직이는 사람과 이름표는 뺀다(아래 평면 길이 알려 준다)."""
import base64,json,os,sys,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright
H=Path(__file__).parent;P=[q['n'] for q in json.load(open(H/'자료/places.json',encoding='utf8'))];U=os.environ.get('TEST_URL') or 'http://localhost:8852/';O=H/'자료/멈춘그림';O.mkdir(exist_ok=True)
JS='''()=>{const V=road3d,T=THREE,r=V.r,c=new T.PerspectiveCamera(27,2.1,.1,120);V.ride.visible=false;V.world.traverse(o=>{if(o.isSprite)o.visible=false});V.fogs.forEach(f=>f.visible=true);
const p=V.goal.position;V.tiles.forEach(o=>{if(o.userData.fade)o.visible=false});V.trees.concat(V.side.map?[]:[]).forEach(o=>{if(o.position.z>p.z+6)o.visible=false});c.position.set(4.6,4.3,p.z+20);c.lookAt(0,1.7,p.z+1.5);r.setPixelRatio(1);r.setSize(1008,480,false);r.setClearColor(0xbfe3e8,1);V.scene.fog.near=26;V.scene.fog.far=80;V.sun.position.set(p.x-5,9,p.z+9);V.sun.target.position.copy(p);V.sun.target.updateMatrixWorld();r.shadowMap.needsUpdate=true;r.render(V.scene,c);return r.domElement.toDataURL('image/jpeg',.8)}'''
def one(k):
    s=0
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);g=b.new_page(viewport=dict(width=900,height=800))
        for n in T[k::3]:
            g.goto(U+'p/'+urllib.parse.quote(n.replace(' ','-'))+'/');g.wait_for_selector('.stage.on');v=base64.b64decode(g.evaluate(JS).split(',')[1]);(O/(n.replace(' ','-')+'.jpg')).write_bytes(v);s+=len(v)
        b.close()
    return s
T=sys.argv[1:] or P
if __name__=='__main__':
    with ThreadPoolExecutor(3) as e:print(len(T),'장',sum(e.map(one,range(3)))//1024,'KB')
