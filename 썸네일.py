"""목록에 넣는 장소 그림 58장 → 자료/썸네일/*.jpg. 실행: python 썸네일.py  (만들기.py를 한 번 돌리고 8852 서버가 켜져 있어야 한다)"""
import json,base64,os,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
H=Path(__file__).parent;P=json.load(open(H/'자료/places.json',encoding='utf8'));U=os.environ.get('TEST_URL') or 'http://localhost:8852/';O=H/'자료/썸네일';O.mkdir(exist_ok=True)
JS='''names=>{const T=THREE,r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(368,276);r.outputEncoding=T.sRGBEncoding;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.08;r.setClearColor(0xbfe3e8);
return names.map(n=>{const s=new T.Scene(),c=new T.PerspectiveCamera(30,4/3,.1,60);s.add(new T.HemisphereLight(0xe4f4ff,0xc9a878,.95));const d=new T.DirectionalLight(0xffe9c4,1.75);d.position.set(-5,9,5);d.castShadow=true;d.shadow.mapSize.set(1024,1024);Object.assign(d.shadow.camera,{left:-5,right:5,top:5,bottom:-5});d.shadow.normalBias=.03;s.add(d);
const m=new T.MeshStandardMaterial({color:new T.Color(0xa9cf86).convertSRGBToLinear()}),g=new T.Mesh(new T.CircleGeometry(40,40),m);g.rotation.x=-Math.PI/2;g.position.y=-.06;g.receiveShadow=true;s.add(g);s.fog=new T.Fog(new T.Color(0xbfe3e8).convertSRGBToLinear(),12,30);
const o=road3d.kit.place(n);s.add(road3d.kit.isle(3.25,0x86bd6c),o);for(let i=0;i<30;i++)for(const f of o.userData.anim)f(1+i*.05,.05);c.position.set(3.1,3.5,8.6);c.lookAt(0,1.05,-.25);r.render(s,c);return r.domElement.toDataURL('image/jpeg',.82)})}'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);g=b.new_page();g.goto(U+'p/'+urllib.parse.quote('서울숲')+'/');g.wait_for_selector('.on');n=[q['n'] for q in P];k=0
    for i in range(0,len(n),10):
        for a,d in zip(n[i:i+10],g.evaluate(JS,n[i:i+10])):v=base64.b64decode(d.split(',')[1]);(O/(a.replace(' ','-')+'.jpg')).write_bytes(v);k+=len(v)
    b.close()
print(len(n),'장',k//1024,'KB')
