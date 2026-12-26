"""도착해서 걷기: 걷기/ 와 지도 자료 → docs/walk/. 만들기.py가 부른다. 따로 실행해도 된다: python 걷기만들기.py  (필요: node)"""
import json,os,shutil,subprocess
import 길띠
from pathlib import Path
H=Path(__file__).resolve().parent;S=Path(os.environ.get('OUT') or H/'docs');A=H/'걷기';B=S/'walk'
PATCH=(('band(RUN,.45,','M.b1=band(RUN,.33,'),('const way=band(RUN,','M.b2=band(RUN,'),('PX=o.small?1024:1536','PX=2048'),('M.STOP=STOPD;','M.STOP=STOPD;M.hz=hz;'),('new T.Mesh(G,mat(0x5a6873,{side:T.DoubleSide}))','new T.Mesh(G,seeThru(mat(0x5a6873,{side:T.DoubleSide})))'),('c?mat(0xffffff,{vertexColors:true,side:T.DoubleSide}):','c?seeThru(mat(0xffffff,{vertexColors:true,side:T.DoubleSide})):'),('mat(0xffffff,{vertexColors:true}),S.length','seeThru(mat(0xffffff,{vertexColors:true})),S.length'))
SEE='''/* 카메라와 사람, 카메라와 앞길 사이에 든 건물과 나무는 그 자리만 비운다(걷는 동안만) */
const SEE={c:{value:null},p:{value:null},q:{value:null},r:{value:0}},seeThru=m=>{m.onBeforeCompile=s=>{Object.assign(s.uniforms,{seeC:SEE.c,seeP:SEE.p,seeQ:SEE.q,seeR:SEE.r});s.vertexShader='varying vec3 vSee;\\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\nvec4 sw=vec4(transformed,1.);\\n#ifdef USE_INSTANCING\\nsw=instanceMatrix*sw;\\n#endif\\nvSee=(modelMatrix*sw).xyz;');s.fragmentShader='varying vec3 vSee;uniform vec3 seeC,seeP,seeQ;uniform float seeR;float seeK(vec3 p,float r){vec3 d=p-seeC,w=vSee-seeC;float u=dot(w,d)/dot(d,d);return u>0.&&u<.97?length(w-d*u)/(r*max(u,.35)):9.;}\\n'+s.fragmentShader.replace('void main() {','void main() {\\nif(seeR>0.){float k=min(seeK(seeP,seeR),seeK(seeQ,seeR*.8));/* 구멍을 내지 않고 잔점으로 비쳐 보이게 한다 */vec2 g=mod(floor(gl_FragCoord.xy),4.);float a=mod(g.x*2.+g.y*3.,4.),b=(a*4.+mod(g.x+g.y*2.,4.)+.5)/16.;if(b>mix(.16,1.01,smoothstep(.6,1.25,k)))discard;}')};m.customProgramCacheKey=()=>'see';return m};
'''
def main():
    (B/'m').mkdir(parents=True,exist_ok=True);O=json.load(open(H/'자료/지도/기준점.json',encoding='utf8'));P={p['n'].replace(' ','-'):p for p in json.load(open(H/'자료/places.json',encoding='utf8'))};L=[]
    for k,o in O.items():  # o: 그림의 가운데가 실제로 어디인지(위도, 경도, 1도에 몇 m)
        d=json.load(open(H/'자료/지도/화면'/(k+'.json'),encoding='utf8'));d.pop('a',None);d['o']=o;p=P[k]
        (B/'m'/(k+'.json')).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
        L.append(dict(s=k,n=p['n'],r=p['r'],t=p['tel'],k=d['k'],l=d['i']['len'],o=1 if d['off']>=15 else 0,la=round(o[0],5),lo=round(o[1],5)))
    # 목록 이름표는 출발 전 화면과 같은 판단(logic.js)에서 만든다
    J=r"const{route,verdict}=require(process.argv[1]),fs=require('fs');let o={};for(const f of fs.readdirSync(process.argv[2])){const D=JSON.parse(fs.readFileSync(process.argv[2]+'/'+f,'utf8')),W=route(D);o[f.slice(0,-5)]=Object.fromEntries(['s','w'].map(w=>{const v=verdict(D,W,w);const some=v.k==='car'&&v.car<W.L/2||v.k==='st',half=v.k==='car'&&!some&&v.car<W.L*.6;return[w,[some?'na':v.c,half?'절반이 찻길':v.tag]]}));o[f.slice(0,-5)].x={ev:W.ev,ring:W.ring.length,seg:W.K.map((k,i)=>[k,W.C[i],W.C[i+1]]),hill:W.hill,off:D.off}}console.log(JSON.stringify(o))"
    tag=json.loads(subprocess.run(['node','-e',J,str(A/'logic.js'),str(B/'m')],check=True,capture_output=True).stdout.decode('utf8'))
    X={k:v.pop('x') for k,v in tag.items()}
    for p in L:p['w']=tag[p['s']];p['b']=길띠.outer(p|X[p['s']])
    (B/'list.js').write_text('const PLACES='+json.dumps(L,ensure_ascii=False,separators=(',',':'))+';\nconst NOWAY='+json.dumps([n for n in (p['n'] for k,p in P.items() if k not in O)],ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    for f in('index.html','walk.css','walk.js','logic.js','nav3d.js','flat.js'):shutil.copy(A/f,B/f)
    # 입체 지도는 장소 쪽의 map.js를 쓴다. 길 띠를 갈아 끼우고, 사람을 가리는 건물과 나무를 비울 수 있게 바꾼다
    m=(H/'map.js').read_text(encoding='utf8')
    for a,b in PATCH:assert m.count(a)==1,a;m=m.replace(a,b)
    (B/'map.js').write_text(SEE+m,encoding='utf8');return [p|X[p['s']] for p in L]
if __name__=='__main__':print(len(main()),'곳')
