/* 현장 동행의 판단: 길 계산, 출발 전 결론, 걷는 동안 할 말. 화면과 떨어져 있어 만들기.py와 시험도 이것을 쓴다 */
const near=m=>m<8?0:m<30?Math.round(m/5)*5:Math.round(m/10)*10;

function route(D){const P=[],K=[];for(const m of D.m)for(let i=1;i<m.length;i+=2){const p=[m[i]/2,m[i+1]/2],l=P[P.length-1];if(l&&Math.hypot(l[0]-p[0],l[1]-p[1])<.3)continue;if(l)K.push(m[0]);P.push(p)}
  const raw=[0];for(let i=1;i<P.length;i++)raw.push(raw[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const L=D.i.len,f=L/raw[raw.length-1],C=raw.map(v=>v*f);
  const at=s=>{s=Math.max(0,Math.min(L,s));let i=1;while(i<C.length-1&&C[i]<s)i++;const t=(s-C[i-1])/(C[i]-C[i-1]||1);return[P[i-1][0]+(P[i][0]-P[i-1][0])*t,P[i-1][1]+(P[i][1]-P[i-1][1])*t]};
  /* 가장 가까운 길 위의 자리. 길이 겹치거나 꺾이는 곳에서 건너뛰지 않게 지난 자리 가까운 쪽을 조금 더 믿는다 */
  const snap=(x,y,last,lim=1e9)=>{let b=null;for(let i=1;i<P.length&&(i<2||C[i-1]<lim);i++){const[ax,ay]=P[i-1],dx=P[i][0]-ax,dy=P[i][1]-ay,t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),(lim-C[i-1])/(C[i]-C[i-1]||1))),d=Math.hypot(x-ax-dx*t,y-ay-dy*t),s=C[i-1]+(C[i]-C[i-1])*t,c=d+(last==null?0:Math.min(25,Math.max(0,Math.abs(s-last)-12)*.25));if(!b||c<b.c)b={c,d,s}}return b};
  const runs=(ok,k)=>{const o=[];K.forEach((c,i)=>{if(!ok(c))return;const l=o[o.length-1];if(l&&C[i]-l.b<1)l.b=C[i+1];else o.push({k,a:C[i],b:C[i+1]})});return o.filter(e=>e.b-e.a>=3||k==='t')};
  const ev=[...runs(c=>c==='t','t'),...runs(c=>/[PUQ]/.test(c),'car'),...runs(c=>/u/i.test(c),'u'),...(D.q||[]).filter(q=>parseFloat(q[0])*(q[0].endsWith('°')?1:.57)>4.8).map(q=>({k:'up',a:q[1],b:q[2],v:q[0]})),...(D.x||[]).filter(x=>x[0]==='턱').map(x=>{const s=snap(x[1]/2,x[2]/2).s;return{k:'kb',a:s,b:s,n:1}}).sort((a,b)=>a.a-b.a)].sort((a,b)=>a.a-b.a);
  const far=(x,y,l)=>{let b=1e9;for(let i=2;i<l.length;i+=2){const ax=l[i-2]/2,ay=l[i-1]/2,dx=l[i]/2-ax,dy=l[i+1]/2-ay,t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy||1)));b=Math.min(b,Math.hypot(x-ax-dx*t,y-ay-dy*t))}return b};
  /* 길에 들어 있지 않은 둘레 계단. 길에서 15m 안이면 지날 때 말한다 */
  const onT=l=>ev.some(e=>{if(e.k!=='t')return 0;for(let i=0;i<l.length;i+=2){const n=snap(l[i]/2,l[i+1]/2);if(n.d>2||n.s<e.a-3||n.s>e.b+3)return 0}return 1}),side=(D.s||[]).filter(l=>!onT(l));
  {let c=null;for(let s=0;s<=L;s+=1){const p=at(s),h=Math.min(1e9,...side.map(l=>far(...p,l)));if(h<=10){if(!c)ev.push(c={k:'st',a:s,b:s+.5,m:1e9});c.b=s+.5;if(h<c.m){c.m=h;const l=side.reduce((a,b)=>far(...p,b)<far(...p,a)?b:a);c.si=side.indexOf(l)}}else if(c&&s-c.b>12)c=null}ev.sort((a,b)=>a.a-b.a)}
  /* 길옆 계단이 어느 쪽인지(가는 쪽 기준 왼쪽 1, 오른쪽 -1). 서 있는 자리에서 다 지날 때까지 내내 같은 쪽일 때만 말하고, 길이 꺾여 바뀌거나 양쪽에 있으면 0 */
  const lat=(l,s)=>{const p=at(s),a=at(s-3),b=at(s+3),h=Math.hypot(b[0]-a[0],b[1]-a[1])||1;let B=1e9,v=0;for(let i=2;i<l.length;i+=2){const ax=l[i-2]/2,ay=l[i-1]/2,dx=l[i]/2-ax,dy=l[i+1]/2-ay,t=Math.max(0,Math.min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/(dx*dx+dy*dy||1))),x=ax+dx*t-p[0],y=ay+dy*t-p[1],d=Math.hypot(x,y);if(d<B){B=d;v=((b[0]-a[0])*y-(b[1]-a[1])*x)/h}}return[v,B]};
  const lr=(e,s,dir=1,slack=0)=>{/* 도는 중에 잠깐 나오는 쪽은 버린다 */const v=lr1(e,s,dir,slack),n=s+3*dir;return v&&(dir>0?n<=e.b:n>=e.a)&&lr1(e,n,dir,slack)!==v?0:v},lr1=(e,s,dir,slack)=>{const q=dir<0?Math.min(L,Math.max(e.a,s+slack)):Math.max(0,Math.min(e.b,s-slack)),[lo,hi]=dir<0?[e.a,q]:[q,e.b],T=[];for(let x=lo;x<=hi+.1;x+=1)T.push(Math.min(x,hi));T.push(hi);const near=side.filter(l=>T.some(x=>x>=e.a-1&&x<=e.b+1&&far(...at(x),l)<=10));let L1=0,R1=0;for(const x of T)for(const l of near){/* 거의 정면에 있는 것은 어느 쪽도 아니다 */const[v,B]=lat(l,x);if(Math.abs(v)<Math.max(1.5,B*.4))continue;v>0?L1=1:R1=1}return L1&&!R1?1:R1&&!L1?-1:0};
  ev.forEach(e=>{if(e.k==='st')e.sd=lr(e,e.a-12)});chain(ev);
  const near2=(l,p)=>far(...p,l),stair=(x,y)=>Math.min(1e9,...(D.s||[]).map(l=>far(x,y,l)));
  const turns=[];{let c=null;for(let s=6;s<L-6;s+=1){const a=at(Math.max(0,s-9)),p=at(s),b=at(Math.min(L,s+9)),d=Math.atan2(Math.sin(Math.atan2(b[1]-p[1],b[0]-p[0])-Math.atan2(p[1]-a[1],p[0]-a[0])),Math.cos(Math.atan2(b[1]-p[1],b[0]-p[0])-Math.atan2(p[1]-a[1],p[0]-a[0])));if(Math.abs(d)>.6){if(c&&s-c.z<=2&&Math.sign(d)===Math.sign(c.d)){c.z=s;if(Math.abs(d)>Math.abs(c.d)){c.d=d;c.a=s}}else turns.push(c={a:s,z:s,d})}}}
  const kind=s=>{let i=1;while(i<C.length-1&&C[i]<=s)i++;return K[i-1]};
  /* 위성으로 잰 높이 차이. 5m 이상이고 길이의 5%를 넘으면 가파를 수 있다고 본다 */
  const up=D.i.up||0,hill=Math.abs(up)>=5&&Math.abs(up)/L>=.05?up:0;
  const ring=side.filter(l=>far(...at(L),l)<=40);
  return{ring,up,hill,P,K,C,L,at,snap,ev,kind,side,stair,turns,near:near2,lr}}
const toXY=(D,la,lo)=>[(lo-D.o[1])*D.o[2],(la-D.o[0])*110950],toLL=(D,x,y)=>[D.o[0]+y/110950,D.o[1]+x/D.o[2]];
/* 출발 전 결론 하나. 목록의 이름표도 여기서 나온다 */
function verdict(D,W,w){const n=k=>W.ev.filter(e=>e.k===k),len=k=>n(k).reduce((a,e)=>a+e.b-e.a,0),t=n('t').length,up=n('up').length,kb=n('kb').length,st=n('st').length,car=len('car'),u=len('u'),/* 휠체어는 턱과 기울기를 혼자 넘기 어려울 수 있어 전화를 앞에 둔다. 4.8°(1/12)는 경사로에 흔히 쓰는 기준 */V=(c,k,big,tag)=>{const call=w==='w'&&/^(t|up|hill|kb)$/.test(k);return{c,k,big,tag:call&&k!=='t'?tag.replace('일 수 있음','')+', 먼저 전화':tag,car,call}};
  return t?w==='w'?V('stop','t','지도에 계단이 있어, 계단 앞까지만 안내합니다','중간에 계단'):V('stop','t',`계단을 ${t}번 지나야 합니다`,'계단 있음'):up?V('warn','up',`가파른 곳이 ${up}곳 있습니다`,`가파른 곳 ${up}곳`):W.hill?V('warn','hill',`${W.hill>0?'오르막':'내리막'}길일 수 있습니다`,W.hill>0?'오르막일 수 있음':'내리막일 수 있음'):kb?V('warn','kb',`턱이 ${kb}곳 있습니다`,`턱 ${kb}곳`):D.i.free&&D.i.st&&car>=W.L/2?V('warn','car','계단을 피해 찻길로 돌아가는 길입니다','대부분 찻길'):st&&D.i.free&&D.i.st?V('na','st','계단을 피해 돌아가는 길입니다','계단을 피해 감'):st?V('warn','st','길 옆에 계단이 있습니다','길 옆에 계단'):car>=W.L/2?V('warn','car','찻길을 따라가는 길입니다','대부분 찻길'):car>=10?V('warn','car',`찻길을 ${near(car)}m쯤 지납니다`,`찻길 ${near(car)}m`):u>=10?V('warn','u',`포장 안 된 길이 ${near(u)}m쯤 있습니다`,'포장 안 된 길'):V('na','map','지도에는 계단이 없는 길입니다','지도에 계단 없음')}
const RANK={t:0,pin:1,kb:2,st:3,up:4,u:5,car:6},NAME={t:'계단',st:'길 옆 계단',car:'찻길',u:'포장 안 된 길',up:'가파른 길',kb:'턱'};
const steep=e=>deg(e.v)>=8?'많이 가파른 길':'가파른 길',LR=v=>v>0?'왼쪽':'오른쪽',name=e=>e.k==='st'&&e.sd?`길 옆 ${LR(e.sd)}에 계단`:e.k==='pin'?`지난번에 저장한 ${e.v}`:e.k==='up'?steep(e):NAME[e.k],deg=v=>parseFloat(v)*(v.endsWith('°')?1:.57),rk=e=>RANK[e.k]-(e.k==='up'?Math.min(.9,deg(e.v)/50):0);
const run=m=>`${Math.max(5,near(m))}m쯤 이어집니다.`,EL=D=>D.i.el?(D.i.el==='승강기'?'도착하는 곳에서 200m 안에 승강기가 있습니다.':`도착하는 곳에서 200m 안에 승강기 ‘${D.i.el}’가 있습니다.`)+' 이 길과 이어지는지 전화로 물어보세요.':'';
function why(e,s,D){const left=e.b-Math.max(s,e.a);return e.k==='t'?(who==='w'?'휠체어로는 지나갈 수 없습니다. ':(s>=e.a?'지금 계단입니다. ':'')+'아이를 안고 유모차를 들어야 합니다. ')+(s>=e.a?'한 칸씩 천천히 지나세요.':D.i.el?`${D.i.el==='승강기'?'가까운 승강기로':`승강기 ‘${D.i.el}’로`} 피할 수 있는지 전화로 물어보세요.`:'피해 가는 길은 찾지 못했습니다.'):e.k==='st'?`${e.m<3?'계단이 길 바로 옆에 있습니다.':`계단은 길에서 ${Math.round(e.m)}m쯤 떨어져 있습니다.`} ${e.sd?LR(e.sd)+'으로':'옆으로'} 벗어나지 않게 조심하세요.`:e.k==='car'?`${run(left)} 인도가 있는지 알 수 없으니 차를 조심하세요.`:e.k==='u'?`${run(left)} 흙이나 자갈일 수 있습니다.${who==='w'?' 밀기 힘들 수 있습니다.':''}`:e.k==='up'?`${who==='w'?'혼자서는 힘들 수 있습니다. ':''}기울기 약 ${e.v}, ${run(left)}`:e.k==='kb'?who==='w'?'턱 앞에서 멈춰 높이를 확인하세요. 높이는 알 수 없습니다.':'턱 높이는 알 수 없습니다. 앞바퀴를 들어야 할 수 있습니다.':`${e.day}에 저장하신 곳입니다.`}
/* 돌아올 때는 길을 뒤집어 같은 말을 쓴다 */
/* 15m 안에 턱이 이어지면 첫 턱에서 몇 곳인지, 다음 턱이 얼마나 앞인지 함께 말한다 */
const chain=ev=>{ev.forEach(e=>{if(e.k!=='kb')return;const n=ev.filter(o=>o.k==='kb'&&o.a-e.a>1&&o.a-e.a<=15);e.more=n.length?[n.length,Math.round(n[0].a-e.a)]:0});return ev},CNT=['','한','두','세','네','다섯'];
const flip=(W,ev)=>({W:{L:W.L,turns:W.turns.map(t=>({a:W.L-t.a,d:-t.d})).sort((a,b)=>a.a-b.a),kind:s=>W.kind(W.L-s),hill:-W.hill,ring:[]},ev:chain(ev.map(e=>({...e,sd:-e.sd||0,a:W.L-e.b,b:W.L-e.a,id:e.id||e.k+e.a})).sort((a,b)=>a.a-b.a))});
/* 지금 할 말 하나. s: 길 위의 자리(m), d: 길에서 떨어진 거리, acc: 위치가 어긋날 수 있는 거리, dir: 1 가는 길, -1 돌아오는 길, 0 아직 모름, side: 가장 가까운 계단까지(m) */
function say1(W,D,ev,s,d,acc,dir=1,side=1e9,both=!dir){const goal=D.g||PL.n,gap=D.off>=15,by=side<=Math.max(15,acc+5);
  if(acc>30)return{c:'off',k:'find',big:'위치가 정확하지 않습니다',sub:acc>200?"휴대폰 설정에서 이 브라우저의 '정확한 위치'를 켜 보세요. 지금은 앞길을 안내할 수 없습니다.":`${near(acc)}m까지 어긋날 수 있어 앞길 안내를 잠시 멈춥니다. 건물에서 조금 떨어져 보세요.`,next:''};
  if(d>300)return{c:'off',k:'pin',far:1,big:'아직 멀리 있습니다',sub:`출발하는 곳까지 ${d<1000?near(d)+'m':(d/1000).toFixed(d<10000?1:0)+'km'}쯤 남았습니다. ${D.k}에 도착하면 안내를 시작합니다.`,next:''};
  if(d>Math.max(15,acc+8))return by?{c:'warn',k:'t',id:'side',say:'가까이에 계단이 있습니다. 앞을 살펴 주세요.',off:1,far:s<15,big:'가까이에 계단이 있습니다',sub:`안내하던 길에서 ${near(d)}m쯤 벗어났습니다. 어느 쪽 계단인지 앞을 살펴 주세요.`,next:''}:{c:'off',k:'ask',far:s<15,big:'길에서 벗어났습니다',sub:`안내하던 길에서 ${near(d)}m쯤 떨어져 있습니다. 지나온 길로 돌아가시면 이어서 안내합니다. 이곳은 정보가 없어 안내하지 못합니다.`,next:''};
  if(dir<0){const f=flip(W,ev);W=f.W;ev=f.ev;s=W.L-s}
  const blur=acc>15,ahead=(e,m=e.a-s)=>blur?'근처':both?`${Math.max(5,near(m))}m 안에`:near(m)?near(m)+'m 앞':'바로 앞',id=e=>e.id||e.k+e.a;
  const lead=e=>e.k==='kb'?4+Math.max(0,Math.min(4,acc-7)):4,left=W.L-s,stop=dir&&left<=Math.max(15,Math.min(22,acc)),on=ev.filter(e=>e.a<=s+lead(e)&&e.b>=s-(e.a===e.b||e.k==='t'?4:0)).sort((a,b)=>rk(a)-rk(b));let ah=ev.filter(e=>e.a>s+lead(e));
  /* 어느 쪽으로 가는지 모를 때는 뒤쪽 가까운 것도 함께 본다 */
  if(both)ah=[...ah,...ev.filter(e=>e.b<s-(e.a===e.b||e.k==='t'?4:0)&&s-e.b<=30&&(both===2?e.k==='t':e.k!=='car')).map(e=>({...e,a:2*s-e.b,b:2*s-e.a,id:id(e),back:1}))];ah.sort((a,b)=>a.a-b.a||rk(a)-rk(b));
  const cur=on[0],car=e=>(on.some(o=>o.k==='car')&&e.k!=='car'?'지금 계신 곳은 찻길입니다. ':'')+(e.k==='up'&&e!==cur&&on.some(o=>o.k==='up')?'지금도 가파른 길입니다. ':''),last=(e=>e?`아직 ${name(e)}입니다. `:'')(on.find(e=>e.k!=='st'))+([...on,...ah].some(e=>e.k==='st')?'길 옆에 계단이 있습니다. ':dir>0&&W.ring.length?'도착하는 곳 둘레에 계단이 있습니다. ':''),tn=W.turns.find(t=>t.a>s+2),bend=t=>`${blur?'근처에서':ahead(t)+'에서'} 길이 ${LR(t.d)}으로 꺾입니다`,endn=tn?bend(tn):'';
  /* 계단에서 끝나는 길은 마지막 6m에서 도착을 알린다 */
  const top=cur&&cur.k==='t'&&dir>0&&!both&&left<=6&&cur.b>=W.L-1;
  if(stop&&(!(cur&&cur.k==='t')||top)){if(dir<0)return{c:cur?'warn':'ok',end:1,k:'flag',id:'back',big:'출발점 근처입니다',sub:`${last}${D.k}까지 ${Math.max(5,near(left))}m쯤 남았습니다.`,hot:last,next:endn};return gap?{c:'warn',end:1,gap:1,k:'flag',id:'end',hot:last,big:'여기까지 안내합니다',sub:`${last}${goal}까지 남은 ${near(D.off)}m는 지도에 길이 없습니다. 계단이 있는지 전화로 물어보세요.`,next:endn}:{c:cur?'warn':'ok',end:1,k:'flag',id:'end',hot:top?'':last,big:'도착점 근처입니다',sub:`${top?'계단이 끝나는 곳입니다. ':last}${`${goal}까지 ${Math.max(5,Math.round((left+D.off)/5)*5)}m쯤 남았습니다. `}문턱과 안쪽 길은 직원에게 물어보세요.`,next:endn}}
  /* 길 옆 계단 바로 뒤에 길을 막는 계단이 있으면 막는 계단을 먼저 말한다 */const mate=who==='w'&&ah.some(e=>e.k==='st'&&e.a-s<=30),soon=ah.filter(e=>e.a-s<=(mate&&e.k==='t'?36:30)).sort((a,b)=>rk(a)-rk(b)||a.a-b.a)[0],tail=ah.find(e=>e!==soon&&!e.back&&(!soon||e.a>=soon.a)),there=e=>`근처${e.k==='st'&&e.sd?'':'에'} ${name(e)}`,nx=e=>blur?there(e)+'도 있습니다':`그다음 ${ahead(e)}${e.k==='pin'?',':''} ${name(e)}${e.k==='up'?`(약 ${e.v})`:''}`,next=tn&&!both&&(cur||soon)&&tn.a-s<=30&&(!tail||tail.a-s>30)?bend(tn):tail&&tail.a-s<=150?nx(tail):gap&&dir>=0?`마지막 ${near(D.off)}m는 지도에 길이 없습니다`:W.hill&&!both?`${W.hill>0?'오르막':'내리막'}길일 수 있습니다`:'',bad=e=>e.k==='t'?'stop':'warn',only=e=>e.k==='t'&&who==='w'?!dir?'움직이기 전에 앞을 살펴 주세요':both===1?'계단 쪽으로 가는 중이면 멈추세요':'계단 앞에서 멈춰 전화하거나 돌아가세요':'';
  if(soon&&soon.back&&both===2&&(!cur||rk(soon)<rk(cur)))return{c:'warn',k:'t',id:'bk'+id(soon),say:'뒤쪽에 계단이 있습니다.',big:'뒤쪽에 계단이 있습니다',sub:'계단에서 멀어지는 중이면 그대로 가셔도 됩니다. '+car(soon),next:''};
  if(soon&&(!cur||rk(soon)<rk(cur)))return{c:bad(soon),k:soon.k,at:soon.a,e:soon,id:id(soon),big:blur?there(soon):`${ahead(soon)}${soon.k==='pin'?',':''} ${name(soon)}`,sub:soon.k==='t'?why(soon,s,D)+(car(soon)?' '+car(soon).trim():''):car(soon)+why(soon,s,D),next:only(soon)||next};
  if(cur)return{c:bad(cur),k:cur.k,id:id(cur),e:cur,on:1,big:blur?there(cur):cur.k==='kb'?cur.a>s+3?'바로 앞에 턱이 있습니다':'여기에 턱이 있습니다':cur.k==='pin'?`여기 ${name(cur)}`:cur.k==='t'&&s<cur.a-1&&dir?'바로 앞 계단':cur.k==='st'?cur.sd?`${LR(cur.sd)}에 계단이 있습니다`:'길 옆에 계단이 있습니다':`${cur.k==='t'?'여기가':'지금'} ${name(cur)}입니다`,sub:(cur.k==='t'?'':car(cur))+why(cur,s,D),next:only(cur)||(soon?nx(soon):next)};
  const k=W.kind(s).toLowerCase(),/* 같은 카드에서 계단이 없다면서 옆 계단을 말하지 않게 나눈다 */no=ev.some(e=>e.k==='t')?'':ev.some(e=>e.k==='st')||W.ring.length?'계단은 길 옆에만 있습니다.':'지도에는 계단이 없습니다.',floor=[k==='p'?'포장된 길입니다.':'',no,k==='p'?'':'바닥 상태는 알 수 없으니 살펴 가세요.'].filter(Boolean).join(' '),c=k==='p'&&!W.hill?'ok':'na';
  /* 방향을 막 뒤집은 뒤: 돌아가는 줄은 알지만 앞뒤를 함께 본다 */
  if(both===2)return{c,k:'go',id:'back'+dir,big:dir<0?'돌아가는 길입니다':'가는 길입니다',sub:floor,next};
  if(both)return{c,k:'ask',id:'go'+k,big:who==='w'?'조금만 움직여 보세요':'조금 걸어 보세요',sub:'방향을 확인하고 알려 드립니다. '+floor,next};
  if(tn&&tn.a-s<=40)return{c,k:tn.d>0?'L':'R',say:1,id:'turn'+Math.round(tn.a),big:`${blur?'근처에서':ahead(tn)} ${LR(tn.d)}으로`,sub:floor,next};
  const to=Math.min(tn?tn.a:1e9,ah[0]?ah[0].a:1e9,W.L)-s;return{c,k:'go',id:'go'+k,big:blur?'이 길을 따라가세요':`이 길로 쭉 ${Math.max(10,near(to))}m`,sub:floor,next}}
/* 가는 쪽 판단. 한 번 튄 위치에 속지 않게 최근 7개의 가운데값만 쓴다. 되돌아온 듯하면(6m) 먼저 앞뒤를 함께 말하고, 확실하면(15m) 뒤집는다. 뒤집은 뒤 30m도 앞뒤를 함께 말한다 */
function heading(){const Q=[];let ref=null,since=null,start=null;const o={dir:0,both:true,/* 되돌아온 것이 확실해진 뒤 앞뒤를 함께 말하는 동안은 2 */add(s,acc,sure){Q.push(s);if(Q.length>7)Q.shift();if(sure||!o.dir&&Q.length===1&&s<20){o.dir=1;o.both=false}const m=[...Q].sort((a,b)=>a-b)[Q.length>>1],g=Math.max(15,acc*1.5);if(ref==null)ref=start=m;
  if(!o.dir){if(Math.abs(m-start)>g){o.dir=m>start?1:-1;ref=since=m}o.both=true;return}
  const back=(ref-m)*o.dir;if(back>=g){o.dir=-o.dir;ref=since=m}else if(back<0)ref=m;o.sus=back>=6&&back<g;if(since!=null&&Math.abs(m-since)>30)since=null;o.both=o.sus?1:since!=null?2:false}};return o}
/* 진짜 걸을 때의 자리와 방향. 길을 1m 칸으로 나누고 '이 칸에서 이 방향, 이 빠르기'일 가능성을 위치가 올 때마다 고친다.
   빠르기(서 있음부터 전동휠체어까지)는 잘 안 바뀌고 갑자기 돌아서는 일은 드물다고 본다. 그래서 자리가 뒤처지지 않고, 길이 접힌 곳에서 옆 줄로 건너뛰지 않고, 서 있을 때 방향이 뒤집히지 않는다 */
/* cap: 휠체어가 넘을 수 없는 첫 계단. 길이 접혀 계단이 걸어온 길 옆에 있어도 계단 위로 옮겨 붙지 않게 한다 */
function track(W,cap=1e9){const n=Math.ceil(W.L)+1,X=[...Array(n)].map((_,i)=>W.at(i)),SP=[0,.5,1,1.5,2.1],m=SP.length;let p=null,t0=0,ref=null,since=null,start=null,wait=null,far=0,was=null,hold=null,held=0,ed=0;const sum=a=>a.reduce((q,v)=>q+v,0);
  const o={dir:0,both:true,sus:false,s:null,add(x,y,acc,now){const sg=Math.max(3,acc*.6),dt=p?Math.max(.05,Math.min(60,(now-t0)/1000)):1,fine=acc<=7,w=p?Math.min(1,(fine?.25:.12)*dt):.6;/* 위치가 좋을 때는 더 빨리 믿는다 */
    /* 걸어서 갈 수 없는 만큼 떨어진 점: 한두 번은 무시하고, 세 번 이어지거나 끊겼다 온 것이면 거기서 새로 시작한다. 방향은 그대로 믿되 8m 걸어 확인될 때까지 앞뒤를 함께 말한다 */
    if(p){if(Math.hypot(was[0]-x,was[1]-y)>Math.max(18,2*acc)+(dt<=6?2.2*dt:0)){if(++far<3&&dt<=6){o.sus=true;o.both=1;return}p=null;ref=start=since=null;wait=-1}far=0}
    t0=now;was=p?[(was[0]+x)/2,(was[1]+y)/2]:[x,y];
    const E=X.map((q,i)=>i>cap+1?0:Math.exp(-w*Math.min(25,((q[0]-x)**2+(q[1]-y)**2)/2/sg/sg)));
    /* p[k]: k가 m보다 작으면 가는 쪽, 아니면 오는 쪽 */
    if(!p){if(!o.dir&&W.snap(x,y).s<20)o.dir=1;const f=o.dir>0?.95:o.dir<0?.05:.5;p=[...Array(2*m)].map((_,k)=>E.map(e=>e*(k<m?f:1-f)/m))}
    else{const ch=1-Math.exp(-.07*dt),fl=1-Math.exp(-.003*dt),mix=[0,m].map(b=>X.map((_,i)=>{let q=0;for(let k=0;k<m;k++)q+=p[b+k][i];return q/m}));
      p=p.map((a,k)=>{const h=k<m?0:1,g=h?-1:1,mv=SP[k%m]*dt,lo=Math.floor(mv),fr=mv-lo,r=new Array(n).fill(0),own=mix[h],oth=mix[1-h];for(let i=0;i<n;i++){const v=(a[i]*(1-ch)+own[i]*ch)*(1-fl)+oth[i]*fl;if(!v)continue;const c=j=>Math.max(0,Math.min(n-1,i+g*j));r[c(lo)]+=v*(1-fr);r[c(lo+1)]+=v*fr}return r.map((v,i)=>v*E[i])})}
    const T=sum(p.map(sum))||1;p=p.map(a=>a.map(v=>v/T));
    const back=sum(p.slice(m).map(sum)),still=sum(p[0])+sum(p[m]),c=X.map((_,i)=>{let q=0;for(let k=0;k<2*m;k++)q+=p[k][i];return q});let k=0,z=-1;for(let i=0,S=0;i<n+6;i++){S+=(c[i]||0)-(c[i-13]||0);if(S>z){z=S;k=i-6}}let M=0,q=0;for(let i=Math.max(0,k-6);i<=Math.min(n-1,k+6);i++){M+=c[i]*i;q+=c[i]}
    const s=Math.min(W.L,M/q);/* 서 있는 동안은 받은 위치를 평균 내어 거리가 떨리지 않게 한다. 멈췄다 움직이거나 아주 빠를 때처럼 받은 위치가 몇 초째 한쪽으로 벗어나 있으면 그쪽을 따른다 */
    {const z=W.snap(x,y,s,cap).s,near=Math.abs(z-s)<=22;if(still>.6){if(hold==null){hold=s;held=3}held+=dt;if(near)hold+=(z-hold)*Math.min(1,dt/Math.min(held,40))}else hold=null;const b=hold==null?s:hold,e=z-b;ed=near?ed+(e-ed)*(1-Math.exp(-dt/3)):ed*.7;const out=Math.abs(ed)>(hold!=null?Math.max(6,acc*.85):Math.max(4,acc*.45));o.s=Math.max(0,Math.min(W.L,out?b+ed:b))}
    o.still=still;o.back=back;if(ref==null)ref=start=s;
    if(wait===-1){ref=start=s;wait=o.dir?s:null;since=null}
    /* 서 있는 동안의 떨림은 뒤로 간 것으로 세지 않는다 */
    if(still>.5)ref+=(s-ref)*Math.min(1,.1*dt);
    const d=!o.dir?(back<.05&&s-start>8?1:back>.95&&start-s>8?-1:0):(o.dir>0?back:1-back)>(fine?.85:.95)&&(ref-s)*o.dir>=6?-o.dir:o.dir;
    if(o.dir&&d!==o.dir){since=ref=s;wait=null}else if((s-ref)*d>0)ref=s;o.dir=d;
    if(wait!=null&&(s-wait)*d>=8)wait=null;if(since!=null&&Math.abs(s-since)>30)since=null;
    o.sus=!!d&&((ref-s)*d>=6||(d>0?back:1-back)>.7||wait!=null);o.both=!d||o.sus?true:since!=null?2:false;if(o.sus)o.both=1}};return o}
const walkMin=m=>Math.max(1,Math.ceil(m/45));
/* 카드에 다른 경고가 떠 있어도 꺾이는 곳은 따로 알린다 */
function tell(W,D,ev,s,d,acc,dir=1,side=1e9,both=!dir){/* 방향이 확실하지 않거나 길에서 그 계단만큼 벗어나 있으면 왼쪽·오른쪽을 말하지 않는다 */ev=ev.map(e=>e.k==='st'?{...e,sd:!dir||both===true||both===1||d>Math.max(6,e.m)?0:W.lr(e,s,dir,acc>15?acc:0)}:e);const m=say1(W,D,ev,s,d,acc,dir,side,both);if(m.c!=='off'&&!m.off&&dir&&(!both||both===2)&&acc<=15){const F=dir<0?flip(W,[]).W:W,x=dir<0?W.L-s:s,stairs=who==='w'&&dir>0&&W.ev.find(e=>e.k==='t'&&e.b>s),of=t=>({id:Math.round(t.a)*dir,m:t.a-x,lr:LR(t.d)}),t=F.turns.find(t=>t.a>x+1),p=[...F.turns].reverse().find(t=>t.a<=x+1&&t.a>x-5);/* 휠체어가 못 지나는 계단 뒤의 꺾임은 말하지 않는다 */if(t&&t.a-x<=25&&!(stairs&&t.a>stairs.a-6))m.turn=of(t);if(p)m.past=of(p)}{const F=dir<0?flip(W,ev):{ev},x=dir<0?W.L-s:s,e=dir&&m.c!=='off'&&!m.off&&F.ev.find(e=>e.k==='st'&&e.a-14<=x&&e.b+1>=x);if(e&&!(m.e&&m.e.k==='st'))m.by={id:e.id||e.k+e.a,say:`${near(e.a-x)?near(e.a-x)+'m 앞, ':''}${e.sd?LR(e.sd):'길 옆'}에도 계단이 있습니다.`}}m.say=m.say||aloud(m,dir<0?W.L-s:s,dir,both,acc>15);return m}
/* 소리로 할 짧은 말. 자세한 것은 화면에 두고, 카드를 누르면 다 읽어 준다 */
function aloud(m,x,dir,both,blur){const e=m.e;if(m.c==='off')return m.big+'. '+m.sub.split('. ')[0].replace(/\.$/,'')+'.';if(m.end)return m.big+'. '+(m.hot||'')+(m.id==='back'?'':m.id==='end'&&m.gap?'계단이 있는지 전화로 물어보세요.':'문턱과 안쪽은 직원에게 물어보세요.');if(!e)return'';
  const d=near(e.a-x),on=e.a-x<=(e.k==='t'?1:4)||e.k==='kb'&&!!m.on,pre=blur?'근처':both?`${Math.max(5,d)}m 안`:d?`${d}m 앞`:'바로 앞',w=who==='w',len=e.b-Math.max(x,e.a),go=len>=20?` ${near(len)}m쯤 이어집니다.`:'';
  return e.k==='t'?w?on&&!blur?'멈추세요. 바로 계단입니다.':d&&!blur&&!both?`${pre}에 계단이 있습니다. 계단 앞에서 멈추세요.`:`멈추세요. ${pre}에 계단이 있습니다.`:(on&&!blur?'지금 계단입니다.':`${pre}에 계단이 있습니다.`)+' 유모차를 들어야 합니다.':
    e.k==='st'?`${on&&!blur?'':pre+', '}길 옆${e.sd?' '+LR(e.sd):''}에 계단이 있습니다.`:e.k==='kb'?e.more&&!(on&&!blur)?`${pre}${blur||both?'에':'부터'} 턱이 ${CNT[e.more[0]+1]||e.more[0]+1} 곳 ${blur||both?'있습니다':'이어집니다'}.${w?' 멈춰서 높이를 보세요.':''}`:`${on&&!blur?e.a-x>3?'바로 앞':'여기':pre}에 턱이 있습니다.${e.more?` ${e.more[1]}m 더 가면 하나 더 있습니다.`:''}${w?' 멈춰서 높이를 보세요.':''}`:e.k==='pin'?`${on?'여기':pre}, 지난번에 저장한 ${e.v}입니다.`:
    (on&&!blur?'지금 ':`${pre}부터 `)+(e.k==='up'?steep(e):NAME[e.k])+'입니다.'+(e.k==='up'&&w?' 혼자서는 힘들 수 있습니다.':go)}
if(typeof module==='object')module.exports={route,verdict,track,tell};else window.동행={heading,track,route,tell,verdict,toXY,toLL};

