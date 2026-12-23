/* 기록이 있는 만큼만 땅이 있는 입체 길. three.js r128만 쓴다(그림 파일 없음).
   길 좌표는 평면판과 같다: x 0~360, 150이 입구. 세계에서는 x/20 만큼 앞으로 간다. */
(()=>{
const T=THREE,S=20,Z=x=>-x/S,COL={road:0xf4efe2,side:0xc9b796,dirt:0xb98a55,dirtSide:0x8a6239,warn:0xffc21f,warnSide:0xc98f00,good:0x7fe3bd,goodSide:0x3fa884,bad:0xff9d78,badSide:0xc8603c,grass:0x7fb069,leaf:0x4f8f57,leaf2:0x6fa85f,wood:0x7a5236,ink:0x1d2b26,white:0xffffff,roof:0x3b4650,wall:0xf3e9d8,red:0xd9523f,water:0x6cc3d6,stone:0x9aa3a0};
const lin=m=>{m.color.convertSRGBToLinear();if(m.emissive)m.emissive.convertSRGBToLinear();return m};
const mats={},mat=(c,o={})=>mats[c+JSON.stringify(o)]||(mats[c+JSON.stringify(o)]=lin(new T.MeshStandardMaterial({color:c,roughness:.85,metalness:0,flatShading:true,...o})));
const mesh=(g,m,x=0,y=0,z=0,cast=true)=>{const o=new T.Mesh(g,typeof m==='number'?mat(m):m);o.position.set(x,y,z);o.castShadow=cast;o.receiveShadow=true;return o};
const box=(w,h,d,c,x,y,z)=>mesh(new T.BoxGeometry(w,h,d),c,x,y,z),cyl=(a,b,h,c,x,y,z,n=10)=>mesh(new T.CylinderGeometry(a,b,h,n),c,x,y,z);
const group=(...a)=>{const g=new T.Group();a.forEach(o=>o&&g.add(o));return g};
const rnd=s=>{let v=s;return()=>(v=(v*16807+11)%2147483647)/2147483647};

/* 모서리를 둥글린 판 */
function slab(w,h,d,top,side){const r=.09,s=new T.Shape(),a=w/2,b=d/2;s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);s.lineTo(a,b-r);s.quadraticCurveTo(a,b,a-r,b);s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b);
  const g=new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:true,bevelSize:.03,bevelThickness:.03,bevelSegments:2,curveSegments:4});g.rotateX(-Math.PI/2);g.translate(0,-h-.03,0);const o=new T.Mesh(g,[mat(top),mat(side)]);o.castShadow=o.receiveShadow=true;return o}

/* 흙길: 단차와 틈이 없이 이어진 흙 면. 바퀴 자국 두 줄, 가장자리의 풀과 잔돌 */
function earth(L,[top,side],q){const g=new T.Group(),z=L+.004,b=new T.Mesh(new T.BoxGeometry(2.16,.32,z),mat(side)),t=new T.Mesh(new T.BoxGeometry(2.16,.05,z),mat(top));b.position.y=-.21;t.position.y=-.025;g.add(b,t);
  for(const s of[-1,1]){const r=new T.Mesh(new T.BoxGeometry(.2,.004,z),mat(RUT[top]||top));r.position.set(s*.33,.001,0);g.add(r);for(let i=0;i<2;i++){const k=.04+q()*.05,o=q()>.45?new T.Mesh(new T.ConeGeometry(k*.8,k*2.6,4),mat(COL.leaf2)):new T.Mesh(new T.IcosahedronGeometry(k,0),mat(COL.stone));o.position.set(s*(.82+q()*.2),k*.3,(q()-.5)*L);o.castShadow=true;g.add(o)}}
  g.children.forEach(o=>o.receiveShadow=true);b.castShadow=true;return g}
/* 전화로 이은 길: 이음매가 없는 한 장 */
function band(L,[,side],h){const top=0x62c495;const g=new T.Group(),z=L+.004,b=new T.Mesh(new T.BoxGeometry(2.2,h,z),mat(side)),t=new T.Mesh(new T.BoxGeometry(2.2,.06,z),mat(top));b.position.y=-h/2-.05;t.position.y=-.03;b.castShadow=true;b.receiveShadow=t.receiveShadow=true;g.add(b,t);for(const s of[-1,1]){const e=new T.Mesh(new T.BoxGeometry(.12,.05,z),mat(0x1f7a58));e.position.set(s*1.05,0,0);g.add(e)}return g}
const RUT={[0xb98a55]:0xa67846};
const K=Places3D(T);
function label(t,{bg='#fff',fg='#14201b',size=46}={}){const c=document.createElement('canvas'),x=c.getContext('2d'),f=`800 ${size}px P,Pretendard,sans-serif`;x.font=f;const lines=t.split('\n'),w=Math.max(...lines.map(l=>x.measureText(l).width))+44,h=lines.length*size*1.26+30;c.width=w;c.height=h;x.font=f;x.fillStyle=bg;x.beginPath();const r=16;x.moveTo(r,0);x.arcTo(w,0,w,h,r);x.arcTo(w,h,0,h,r);x.arcTo(0,h,0,0,r);x.arcTo(0,0,w,0,r);x.fill();x.fillStyle=fg;x.textBaseline='middle';lines.forEach((l,i)=>x.fillText(l,22,15+size*1.26*(i+.54)));
  const m=new T.CanvasTexture(c);m.minFilter=T.LinearFilter;m.encoding=T.sRGBEncoding;const s=new T.Sprite(new T.SpriteMaterial({map:m,transparent:true,depthTest:false,toneMapped:false}));s.scale.set(w/132,h/132,1);s.renderOrder=9;s.name=t;return s}

/* ---------- 장면 ---------- */
const LAND={road:[COL.road,COL.side],dirt:[COL.dirt,COL.dirtSide],warn:[COL.warn,COL.warnSide],good:[COL.good,COL.goodSide],bad:[COL.bad,COL.badSide]};
const TAGS={ghost:{bg:'#c9f1fa'},dirt:{bg:'#7a4f25',fg:'#fff'},warn:{bg:'#ffc21f'},none:{bg:'#14201b',fg:'#fff'},good:{bg:'#7fe3bd'},bad:{bg:'#ff9d78'},road:{bg:'#fff'}};
const PAD=56;
window.Road3D=class{
constructor(el,focus){this.el=el;this.focus=focus;const r=this.r=new T.WebGLRenderer({antialias:true,alpha:true});r.outputEncoding=T.sRGBEncoding;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.08;r.domElement.setAttribute('aria-hidden','true');el.prepend(r.domElement);
  this.kit=K;this.scene=new T.Scene();this.cam=new T.PerspectiveCamera(38,1,.1,120);this.scene.fog=new T.Fog(new T.Color(0xcfe9e6).convertSRGBToLinear(),17,60);
  this.scene.add(new T.HemisphereLight(0xe4f4ff,0xc9a878,.95));const s=this.sun=new T.DirectionalLight(0xffe9c4,1.75);s.castShadow=true;s.shadow.mapSize.set(1024,1024);Object.assign(s.shadow.camera,{left:-7,right:7,top:8,bottom:-8,near:1,far:34});s.shadow.bias=-.0012;s.shadow.normalBias=.03;this.scene.add(s,s.target);
  this.world=new T.Group();this.scene.add(this.world);this.x=30;this.dpr=Math.min(devicePixelRatio||1,2);this.resize();if(window.ResizeObserver)(this.ro=new ResizeObserver(()=>this.resize())).observe(el);else addEventListener('resize',()=>this.resize())}
/* 글자 아래 빈 자리(focus)의 가운데가 화면의 중심이 되게 맞춘다 */
resize(){const c=this.r.domElement,w=c.clientWidth,h=c.clientHeight;if(!w||!h)return;const a=c.getBoundingClientRect(),b=this.focus.getBoundingClientRect(),fh=Math.max(120,b.height);this.foot=Math.max(0,a.bottom-b.bottom);this.r.setPixelRatio(this.dpr);this.r.setSize(w,h,false);const m=this.cam;m.fov=2*Math.atan(Math.tan(19*Math.PI/180)*h/fh)*180/Math.PI;m.aspect=w/h;this.near=Math.min(w,b.width)/fh;this.lx=Math.max(0,b.left-a.left);m.setViewOffset(w,h,w/2-(b.left-a.left+b.width/2),h/2-(b.top-a.top+fh/2),w,h);m.updateProjectionMatrix();/* 크기가 바뀌면 그림이 지워지므로 바로 다시 그린다 */if(this.drawn)this.r.render(this.map?this.map.scene:this.scene,m)}
free(o){o.traverse(m=>{if(m.geometry&&!m.isSprite)m.geometry.dispose();if(m.isSprite){m.material.map.dispose();m.material.dispose()}else if(m.userData.own)m.material.dispose()})}
dispose(){if(this.ro)this.ro.disconnect();this.free(this.world);this.r.dispose();this.r.forceContextLoss()}
put(o,x,extra){o.userData={x,y:o.position.y,hx:o.position.x,hz:o.position.z,...extra};this.world.add(o);this.tiles.push(o);return o}
/* d: {place, ride, land(x)->{y,k,tilt}|null, labels:[{x,t,k,s,h}], block, loose} */
build(d){this.free(this.world);(this.ghost||[]).forEach(o=>o.material.dispose());this.world.clear();this.tiles=[];this.dots=[];this.d=d;const W=this.world,same=(a,b)=>!a===!b&&(!a||a.k===b.k&&(a.tilt?b.tilt:a.y===b.y));
  const pad=K.pad();pad.position.set(0,-.02,Z(24));W.add(pad);
  for(let x=PAD,n;x<360;x=n){const g=d.land(x+.5);n=x+1;while(n<360&&n-x<12&&same(g,d.land(n+.5)))n++;if(!g)continue;const L=(n-x)/S,q=rnd(x+77);q();const mid=d.land((x+n)/2)||g,dirt=g.k==='dirt';
    const o=dirt?earth(L,LAND[g.k],q):g.k==='good'&&!g.tilt?band(L,LAND.good,.3+Math.max(0,mid.y)):slab(2.2,.34+(g.tilt?0:Math.max(0,mid.y)),Math.max(.08,L-.035),...LAND[g.k]);o.position.set(0,mid.y,Z((x+n)/2));if(g.tilt)o.rotation.x=g.tilt;
    this.put(o,x,{road:1})}
  for(let x=80;x<270;x+=40){const q=rnd(x*3+5);q();if(!d.land(x))continue;for(const s of[-1,1]){const v=q();if(v>.75||s>0&&x>190)continue;const is=K.islet(v,x+s+9);is.position.set(s*(1.95+v*.8),-.12-v*.35,Z(x)+v*.3);this.put(is,x-6,{sway:x})}}
  if(d.land(149)){const g=d.open?group(box(.1,1.1,.1,COL.wood,-1.35,.55,0),box(.62,.34,.08,0xfff3d6,-1.35,1.02,.04)):group(box(.14,1.75,.14,COL.wood,-1.2,.87,0),box(.14,1.75,.14,COL.wood,1.2,.87,0),box(2.9,.13,.22,COL.wood,0,1.72,0));/* 지나가기 전에 제자리에서 옅어진다 */g.traverse(m=>{if(m.material){m.material=m.material.clone();m.material.transparent=true;m.userData.own=1}});g.position.set(0,d.land(149).y,Z(150));this.put(g,128,{until:138,fade:1});const l=label('입구',{size:38});l.position.set(-1.35,2.1,Z(150));this.put(l,128,{tag:1,until:138})}
  /* 어디 있는지 모르는 계단, 경사, 막힌 곳은 길에 붙이지 않고 옆에 띄운다 */
  for(const e of d.loose||[]){const g=new T.Group(),c=LAND[e.bad?'bad':'warn'];if(e.t==='b')g.add(...[-.6,.6].map(x=>box(.1,.95,.1,COL.white,x,.47,0)),...[.4,.75].map(y=>box(1.5,.18,.07,COL.bad,0,y,.05)));else if(e.t==='u'){const o=slab(1.25,.2,1.8,...c);o.rotation.x=.42;o.position.set(0,.35,-.7);g.add(o)}else for(let i=0;i<4;i++){const o=slab(1.25,.2+i*.18,.42,...c);o.position.set(0,i*.18,-i*.42);g.add(o)}g.position.set(e.side,.75,Z(e.x));g.rotation.y=-.45;this.put(g,e.x-50,{bob:1})}
  const edge=d.land(358);let cut=PAD;for(let x=PAD;x<360;x++)if(d.land(x+.5))cut=x+1;const gx=edge?360:Math.max(285,Math.min(360,cut+150));this.gx=gx;/* 기록이 일찍 끝나면 섬을 당겨 크게 보이게 한다 */
  const P=this.placeObj=K.place(d.place),I=this.goal=group(K.isle(3.25,/해변|해수욕장|성산|도담|쏠비치/.test(d.place)?0x6fc0d2:0x86bd6c),P);I.position.set(0,edge?edge.y+.03:.7,Z(gx)-(edge?3.1:4.1));I.userData={base:I.position.y,float:!edge};W.add(I);
  /* 모르는 길은 비워 두고 점으로만 잇는다 */
  if(!edge){const c=cut,E=gx+12;const last=(d.land(c-.5)||{y:0}).y,n=Math.max(3,Math.round((E-c)/15));for(let i=1;i<n;i++){const k=i/n,o=mesh(new T.SphereGeometry(.07,10,8),mat(COL.white,{transparent:true,opacity:.95,emissive:0x8fa9a4}),0,last+(.6-last)*k+.05,Z(c+(E-c)*k),false);this.put(o,Math.min(c+(E-c)*k,300),{dot:i});this.dots.push(o)}}
  /* AI 추천만 보면 이어져 있을 것 같은 길. 바퀴가 다가가면 걷히고 기록이 있는 길만 남는다 */
  this.ghost=[];const gy=I.position.y,ge=edge?350:gx+11,gm=()=>lin(new T.MeshStandardMaterial({color:0xa8e4f2,transparent:true,opacity:.5,roughness:.6,emissive:0x9fd4dc,emissiveIntensity:.35,depthWrite:false}));for(let x=PAD;x+7<ge;x+=14){const o=new T.Mesh(new T.BoxGeometry(1.9,.05,14/S-.06),gm()),k=(x+7-PAD)/(ge-PAD);o.position.set(0,gy*k*k,Z(x+7));o.userData={x,y:o.position.y,v:1};W.add(o);this.ghost.push(o)}
  {const s=label('AI 추천만 보고 떠올린 길',{size:40,...TAGS.ghost});s.position.set(.7,gy*.3+.55,Z(160));this.put(s,0,{tag:1,ghost:1})}
  for(const l of d.labels||[]){const s=label(l.t,TAGS[l.k]);s.position.set(l.s||0,(d.land(l.x)||{y:0}).y+(l.h||1),Z(l.x));this.put(s,l.x-26,{tag:1})}
  this.ride=K.ride(d.ride);W.add(this.ride);this.stage();if(this.was!==d.place){this.was=d.place;this.intro=this.cp?1.3:1.9}this.lastY=0;this.px=null;this.reach(this.x,0,true)}
/* 하늘과 먼지. 구름은 천천히 흐르고, 새는 장소 위를 돈다 */
stage(){const W=this.world,q=rnd(this.d.place.length*31+7);q();this.sky=[];for(let i=0;i<7;i++){const c=K.cloud(.55+q()*.65,i+2),s=i%2?1:-1;c.position.set(s*(5.5+q()*6),-1.6+q()*5.2,-2-i*4.4);c.userData={x:c.position.x,s:.12+q()*.14,p:q()*6};W.add(c);this.sky.push(c)}
  for(let i=0;i<4;i++){const o=K.islet(.45+q()*.5,i*7+3),s=i%2?1:-1;o.position.set(s*(6.5+q()*3),-2.4+q()*2,-5-i*5);o.userData={x:o.position.x,y:o.position.y,far:1,p:q()*6};W.add(o);this.sky.push(o)}
  this.birds=[0,1,2].map(i=>{const g=new T.Group(),w=[1,-1].map(s=>{const m=new T.Mesh(new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute([0,0,-.07,s*.46,.09,.03,0,0,.15],3)),this.wing||(this.wing=new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide})));g.add(m);return m});g.userData={w,i};W.add(g);return g});
  this.puffs=Array.from({length:16},()=>{const m=mesh(new T.IcosahedronGeometry(.07,0),mat(0xe9d9ba),0,0,0,false);m.visible=false;m.userData={v:0};W.add(m);return m});this.pn=0}
puff(x,y,z,vx,vy,vz,c,s=1,life=.8){const m=this.puffs[this.pn++%16];m.material=mat(c);m.position.set(x,y,z);m.userData={v:1,vx,vy,vz,s,life};m.visible=true}
/* 빨리 달릴수록 더 앞까지 길을 놓는다 */
reach(x,all,now){const see=34+Math.min(150,(this.sp||0)*.4);this.gone=all===1?999:x>34?x+34:0;for(const o of this.tiles||[]){const d=o.userData;d.on=d.ghost?!all&&x<PAD+14:d.dot?all===1:(all===1||d.x<x+see)&&!(d.until<x);if(d.v==null||now)d.v=d.on?1:0}}
height(x){if(x<PAD+4)return 0;const g=this.d.land(x);return g?g.y:null}
frame(dt,t){if(!this.d)return;const R=this.ride,u=R.userData,y=v=>{const h=this.height(v);return h==null?this.lastY||0:h};
  this.sp=(this.sp||0)*.8+(this.px==null||!dt?0:Math.max(0,this.x-this.px)/dt)*.2;
  for(const o of this.tiles){const d=o.userData,to=d.on?1:0;d.v+=Math.sign(to-d.v)*Math.min(Math.abs(to-d.v),dt*(d.tag||d.fade?4:3.2));/* 바퀴 밑은 늘 다 놓여 있다 */if(d.road&&d.x<this.x+12)d.v=1;if(Math.abs(to-d.v)<.002)d.v=to;const e=d.v;o.visible=e>.01;if(d.tag){o.material.opacity=e;o.position.y=d.y+.2*(1-e)}else if(d.fade)o.children.forEach(m=>m.material.opacity=e);else{const b=d.on&&e<1?1+Math.sin(e*Math.PI)*.16:1;o.position.y=d.y-(1-e)*(1-e)*2.2+(d.on&&e<1?Math.sin(e*Math.PI)*.12:0)+(d.bob?Math.sin(t*1.1)*.07:d.sway?Math.sin(t*.8+d.sway)*.05:0);o.scale.setScalar(d.dot?e*(.85+.35*Math.sin(t*2.6-d.dot*.7)):(.5+.5*e)*b)}}
  for(const o of this.ghost){const d=o.userData,to=d.x<this.gone?0:1;d.v+=(to-d.v)*Math.min(1,dt*5);o.visible=d.v>.02;o.material.opacity=.5*d.v;o.position.y=d.y-(1-d.v)*1.1;o.rotation.z=(1-d.v)*.5}
  const xa=this.x-u.front*S*.98,xb=this.x-u.back*S*.98,ya=y(xa),yb=y(xb);this.lastY=y(this.x);R.position.set(0,yb+(ya-yb)*(-u.back)/(u.front-u.back),Z(this.x));R.rotation.x=Math.atan2(ya-yb,u.back-u.front);
  const roll=(this.x-(this.px==null?this.x:this.px))/S;this.px=this.x;u.wheels.forEach(w=>w.k.rotation.z-=roll/w.r);const go=Math.abs(roll)>.001,rough=this.x>PAD&&(this.d.land(this.x)||{}).k==='dirt'&&go;
  this.gait=(this.gait||0)+roll*3.4;this.amp=(this.amp||0)+((go?1:0)-(this.amp||0))*Math.min(1,dt*8);const am=this.amp,ga=this.gait;
  if(u.legs)u.legs.forEach((l,i)=>l.rotation.x=Math.sin(ga+i*Math.PI)*.55*am);if(u.arms)u.arms.forEach(a=>a.rotation.x=Math.sin(ga*.8)*.42*am);
  u.up.position.y=Math.abs(Math.sin(ga))*.035*am+Math.sin(t*2)*.006;u.up.rotation.x=-.05*am;
  R.position.y+=rough?Math.abs(Math.sin(this.x*1.9))*.05:0;R.rotation.z=rough?Math.sin(this.x*1.7)*.05:R.rotation.z*.8;
  if(go&&(this.trail=(this.trail||0)+Math.abs(roll))>(rough?.14:.42)){this.trail=0;const s=this.pn%2?1:-1;this.puff(s*.3,R.position.y+.06,R.position.z+.35,s*.25,rough?.75:.35,.5,rough?0xd0a878:0xffffff,rough?1.25:.7,rough?.9:.55)}
  for(const m of this.puffs){const d=m.userData;if(!m.visible)continue;d.v-=dt/d.life;if(d.v<=0){m.visible=false;continue}m.position.x+=d.vx*dt;m.position.y+=d.vy*dt;m.position.z+=d.vz*dt;if(d.g)d.vy-=6*dt;m.scale.setScalar(d.s*(d.g?1:(1.7-d.v)*Math.min(1,d.v*2.4)));m.rotation.x+=dt*2}
  for(const c of this.sky){const d=c.userData;if(d.far)c.position.y=d.y+Math.sin(t*.5+d.p)*.12;else c.position.x=d.x+Math.sin(t*d.s*.5+d.p)*1.4}
  for(const b of this.birds){const i=b.userData.i,a=t*(.34+i*.04)+i*.55,G=this.goal.position;b.position.set(G.x+Math.cos(a)*(3+i*.35),G.y+3.6+i*.25+Math.sin(t+i)*.15,G.z+Math.sin(a)*(2+i*.3));b.rotation.y=-a;b.userData.w.forEach((w,k)=>w.rotation.z=(k?-1:1)*Math.sin(t*7+i)*.45)}
  if(this.goal.userData.float)this.goal.position.y=this.goal.userData.base+Math.sin(t*.9)*.1;for(const f of this.placeObj.userData.anim)f(t,dt);
  /* 길 끝에 닿는 순간: 끊긴 곳이면 부스러기가 떨어지고, 이어진 곳이면 꽃잎이 튄다 */
  if(this.end&&!this.ended){const cut=!this.d.land(Math.min(358,this.x+40));for(let i=0;i<12;i++){const a=i*.52;this.puff(cut?(i-6)*.15:Math.cos(a)*.4,R.position.y+(cut?0:.9),R.position.z-(cut?1.1:.2),cut?(i%3-1)*.4:Math.cos(a)*1.7,cut?.6:2.4+i%3*.5,cut?-.5-i%4*.25:Math.sin(a)*1.1-.8,cut?0xc9b796:[0xff8fab,0xffd166,0x7fe3bd,0xffffff][i%4],cut?1:.85,1.3);this.puffs[(this.pn+15)%16].userData.g=1}this.hop=cut?0:.5}
  this.ended=this.end;if(this.hop>0){this.hop-=dt;R.position.y+=Math.sin(Math.max(0,this.hop)/.5*Math.PI)*.14}
  if(this.shake>0){this.shake-=dt;R.position.z+=Math.sin(this.shake*60)*.2*Math.max(0,this.shake)}
  /* 카메라: 뒤에서 비스듬히. 멈추면 물러나 모르는 길과 그 너머를 함께 보여 준다 */
  const a=this.near||1,narrow=a<1.05?1.05/a:1,z=Z(this.x);this.k=(this.k||0)+((this.end||0)-(this.k||0))*Math.min(1,dt*2.2);const gap=Math.max(0,((this.gx||360)-92-this.x)/20)*this.k,q=this.k,cx=(2.5+q*.9+gap*.14)*Math.min(narrow,1.3),cy=(3+q*1.5+gap*.2)*Math.min(narrow,1.3)+R.position.y*.5,cz=z+(5.6+q*2.2+gap*.16+Math.max(0,1-(this.x-30)/60)*(1-q)*2.4)*narrow;
  const s=Math.max(0,1-(this.x-30)/60)*(1-q),past=q*Math.max(0,Math.min(1,(this.x-285)/35)),f=this.cp||(this.cp=new T.Vector3(cx,cy,cz)),l=Math.min(1,dt*4.5),tl=this.ct||(this.ct=new T.Vector3(0,.8,z-2.6));f.x+=(cx-f.x)*l;f.y+=(cy+past*1.1-f.y)*l;f.z+=(cz+past*4.6-f.z)*l;tl.x+=(.12+q*.1+s*1.05-tl.x)*l;tl.y+=(.75+s*.35+R.position.y*.5-tl.y)*l;tl.z+=(z-2.6-q*2.4-gap*.42+past*3.4-tl.z)*l;{const p=this.cam.position,o=this.end?Math.min(1,this.k||0):0;p.copy(f);p.x+=Math.sin(t*.32)*.55*o;const g=this.look||(this.look=new T.Vector3());g.copy(tl);
    /* 첫 장면: 장소를 한 바퀴 비추고 출발선으로 돌아온다. 밀기 시작하면 빨리 끝난다 */
    if(this.intro>0){this.intro-=dt*(this.x>34?3:1);const v=Math.max(0,Math.min(1,this.intro/1.45)),e=v*v*(3-2*v),G=this.goal.position,A=this.iv||(this.iv=new T.Vector3());A.set(G.x+4.6+v*1.4,G.y+3.9,G.z+8.4*narrow);p.lerp(A,e);A.set(G.x,G.y+.9,G.z);g.lerp(A,e)}
    this.cam.lookAt(g)}this.cam.updateMatrixWorld();this.tidy();
  this.sun.position.set(-5,9,z+4.5);this.sun.target.position.set(0,0,z-2.5);this.r.render(this.scene,this.cam);this.drawn=1}
deep(p){const e=this.cam.matrixWorldInverse.elements;return Math.max(.1,-(e[2]*p.x+e[6]*p.y+e[10]*p.z+e[14]))}
/* 이름표가 화면 밖으로 잘리거나 서로 겹치지 않게 옮긴다. ‘입구’는 지나가면 지운다 */
tidy(){const c=this.r.domElement,w=c.clientWidth,h=c.clientHeight,v=this.v||(this.v=new T.Vector3()),R=this.vr||(this.vr=new T.Vector3()),U=this.vu||(this.vu=new T.Vector3()),done=[],top=this.focus.getBoundingClientRect().top-c.getBoundingClientRect().top+4;R.setFromMatrixColumn(this.cam.matrixWorld,0);U.setFromMatrixColumn(this.cam.matrixWorld,1);
  /* 타는 것을 가리지 않게 그 자리도 비워 둔다 */
  {const p=this.ride.position;v.set(p.x,p.y+.85*(this.ride.scale.x),p.z).project(this.cam);const k=h/(2*Math.tan(this.cam.fov*Math.PI/360)*this.deep(p));done.push({x:(v.x+1)/2*w-.45*k*this.ride.scale.x,y:(1-v.y)/2*h-.98*k*this.ride.scale.x,w:.9*k*this.ride.scale.x,h:1.95*k*this.ride.scale.x})}
  /* 가로 화면에서 그림 위에 얹은 안내와 단추 자리 */
  {const a=c.getBoundingClientRect();for(const s of innerHeight<=480?['.bar','.mode','.osm']:['.osm']){const e=this.el.querySelector(s),b=e&&e.getBoundingClientRect();if(b&&b.width)done.push({x:b.left-a.left,y:b.top-a.top,w:b.width,h:b.height})}}
  const L=this.tiles.filter(o=>o.userData.tag&&o.visible);if(this.intro>.5&&!this.show)L.splice(0).forEach(o=>o.visible=false);/* 장소의 지붕과 탑도 가리지 않는다 */{const p=this.goal.position,q=this.goal.scale.x;v.set(p.x,p.y+1.35*q,p.z).project(this.cam);const k=h/(2*Math.tan(this.cam.fov*Math.PI/360)*this.deep(p));if(v.z<1)done.push({x:(v.x+1)/2*w-1.7*k*q,y:(1-v.y)/2*h-1.25*k*q,w:3.4*k*q,h:(this.goal.userData.float?2.95:2.35)*k*q})}L.sort((a,b)=>((r=>r(a)-r(b))(o=>o.name==='입구'?2:/출발$/.test(o.name)?1:0)));
  for(const o of L){o.position.x=o.userData.hx;o.position.z=o.userData.hz;v.copy(o.position).project(this.cam);const k=h/(2*Math.tan(this.cam.fov*Math.PI/360)*this.deep(o.position)),d=o.userData;d.r=d.r||o.scale.x/o.scale.y;d.p=(o.name==='입구'?25:30)*(this.big||1);o.scale.set(d.p*d.r/k,d.p/k,1);const W=o.scale.x*k,H=o.scale.y*k,gate=o.name==='입구';let x=(v.x+1)/2*w-W/2,y=(1-v.y)/2*h-H/2;const x0=x,y0=y;
    if(v.z>1||d.edge&&(x0<0||x0+W>w||y0<top||y0+H>h-this.foot)||gate&&(x<this.lx+4||x+W>w-4)){o.visible=false;continue}
    x=Math.max(this.lx+8,Math.min(w-8-W,x));y=Math.max(top,Math.min(h-H-this.foot-8,y));const hit=(x,y)=>done.find(q=>x<q.x+q.w+4&&q.x<x+W+4&&y<q.y+q.h+4&&q.y<y+H+4),out=y=>y<top-1||y+H>h-this.foot-3,X0=x,Y0=y;
    if(gate){if(hit(x,y)){o.visible=false;continue}}
    else if(!d.edge&&!d.ghost){let up=!d.dn;for(let i=0;i<8;i++){const q=hit(x,y);if(!q)break;if(up&&q.y-H-6<top)up=false;y=up?q.y-H-6:q.y+q.h+6}if(Math.abs(y-Y0)>64){x=X0;y=Y0}}
    /* 그래도 겹치거나 그림을 벗어나면 가장 가까운 빈자리를 찾는다. 길 위의 한 곳을 가리키는 이름표는 멀리 옮기지 않는다 */
    if(!gate&&(hit(x,y)||out(y))){let m=d.edge?70:1e9,f=null;for(let v=top;v+H<=h-this.foot-4;v+=6)for(let u=this.lx+8;u+W<=w-8;u+=10){const k=Math.hypot(u-X0,v-Y0);if(k<m&&!hit(u,v)){m=k;f=[u,v]}}if(f)[x,y]=f;else if(d.edge){o.visible=false;continue}else{x=X0;y=Y0}}
    if(!o.visible)continue;o.position.addScaledVector(R,(x-x0)/k).addScaledVector(U,(y0-y)/k);done.push({x,y,w:W,h:H})}}
label(t,o){return label(t,o)}
/* 시험용: 이름표가 화면에서 차지하는 자리 */
rects(){const c=this.r.domElement,w=c.clientWidth,h=c.clientHeight,v=new T.Vector3();return this.tiles.filter(o=>o.userData.tag&&o.visible).map(o=>{v.copy(o.position).project(this.cam);const d=this.deep(o.position),k=h/(2*Math.tan(this.cam.fov*Math.PI/360)*d),W=o.scale.x*k,H=o.scale.y*k;return{t:o.name,x:(v.x+1)/2*w-W/2,y:(1-v.y)/2*h-H/2,w:W,h:H}})}
};
})();
