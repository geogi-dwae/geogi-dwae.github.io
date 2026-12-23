/* 길 그림과 밀기. 관광공사 기록에 적힌 데까지만 길을 그리고, 전화로 들은 답은 다른 색으로 그린다. */
(()=>{
const ROOT=document.currentScript.src.replace(/app\.js.*$/,'');
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
let D=JSON.parse($('#data').textContent);const HEROES=D.heroes;if(HEROES)D=HEROES[0];const W=360,B=118,START=30;
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const store={get(k){try{return localStorage.getItem(k)}catch(e){return null}},set(k,v){try{v?localStorage.setItem(k,v):localStorage.removeItem(k);return true}catch(e){return false}}};

const SAY={all:'계단 없이 갈 수 있대요',half:'일부만 갈 수 있대요',stairs:'계단이 있대요',entry:'입구까지 갈 수 있대요',step:'턱이나 계단이 있대요',clear:'막힌 곳이 없대요',blocked:'막힌 길이 있대요',fine:'비 온 뒤에도 다닐 만하대요',bad:'비 온 뒤에는 어렵대요',detour:'피해 가는 길이 있대요',nodetour:'피해 가는 길은 없대요'};
/* 한 가지를 들어도 남는 모르는 것 */
const TAG={all:'계단 없음, 바닥은 모름',half:'일부만, 끝은 모름',stairs:'계단, 위치 모름',entry:'입구까지 됨',step:'턱이나 계단, 위치 모름',clear:'막힌 곳 없음',blocked:'막힘, 위치 모름',fine:'비 와도 다닐 만함',bad:'비 오면 어려움',detour:'피하는 길',nodetour:'피하는 길 없음'},BAD=['half','stairs','step','blocked','bad','nodetour'];
const LEFT={all:'바닥과 경사가 어떤지',half:'어디까지 갈 수 있는지',stairs:'계단을 피해 가는 길이 있는지',entry:'입구를 지나 안쪽 길이 어떤지',step:'턱이나 계단을 피해 들어가는 길, 그리고 안쪽 길',clear:'떠나는 날에도 그대로인지',blocked:'어느 길이 막혔는지, 돌아갈 수 있는지',fine:'떠나는 날에도 그대로인지',bad:'덜 힘든 다른 길이 있는지',detour:'그 길의 바닥과 경사가 어떤지',nodetour:'그 앞까지 둘러볼 만한지'};

/* 저장이 막힌 브라우저에서도 이 화면을 보는 동안은 답을 기억한다 */
const mem={},get=k=>k in mem?mem[k]:store.get(k),put=(k,v)=>{mem[k]=v;return store.set(k,v)};
/* 주소: #s 또는 #w, 받은 답은 #s.답.연월일 */
const hash=location.hash.slice(1).split('.');
let who=/^[sw]$/.test(hash[0])?hash[0]:store.get('g-who')==='w'?'w':'s';
const NAME={s:'유모차',w:'휠체어'},mine=(id=D.id,w=who)=>`g-m-${id}-${w}`,got=(id=D.id,w=who)=>`g-r-${id}-${w}`,M=()=>D[who],G=()=>D[who].g;
/* 받는 사람의 시계가 한국보다 늦어도 한국의 오늘까지는 받는다 */
const ymd=d=>`${d.getFullYear()}${String(d.getMonth()+1).padStart(2,'0')}${String(d.getDate()).padStart(2,'0')}`,today=()=>[ymd(new Date()),new Date(Date.now()+324e5).toISOString().slice(0,10).replace(/-/g,'')].sort()[1];
const read=(v,keys)=>{const m=/^([a-z]+)\.(\d{4})(\d\d)(\d\d)$/.exec(v||'');if(!m||!SAY[m[1]]||keys&&!keys.includes(m[1]))return null;const d=new Date(+m[2],m[3]-1,+m[4]);return d.getMonth()===m[3]-1&&d.getDate()===+m[4]&&m[2]+m[3]+m[4]<=today()&&+m[2]>2025?{fx:m[1],day:m[2]+m[3]+m[4],label:SAY[m[1]]}:null};
const day=d=>`${d.slice(0,4)}년 ${+d.slice(4,6)}월 ${+d.slice(6)}일`;
let ans=null,link=read(hash.slice(1).join('.'),M().a);if(link)put(got(),link.fx+'.'+link.day);
let other=null,saved=true;
function load(){const m=read(get(mine()),M().a),r=read(get(got()),M().a);if(r)r.from=true;
  ans=link&&r?r:m||r;other=ans&&ans.from&&m&&m.fx!==ans.fx?m:null}
load();

/* 땅 높이. null이면 적힌 것도 들은 것도 없다. g.f(일부 구간에 있다고 적힌 계단·경사)는 꼭 지나는 길인지 모르므로 길 위가 아니라 옆에 그린다 */
const fx=()=>ans?ans.fx:'',SIDE=284;
/* g.q: 입구부터 오르막이라고 적힌 길 */
const RISE=.3,top=()=>G().q?(G().c-150)*RISE:0;
function official(x){const g=G();if(g.c!==undefined)return x>=g.c?null:g.q?Math.max(0,x-150)*RISE:0;if(g.z&&x>=g.z)return null;
  if(g.r&&x>=g.r[0]&&x<g.r[1])return Math.min(1,(g.r[1]-x)/9)*(2.6*Math.sin((x-g.r[0])/4.6)+1.6*Math.sin((x-g.r[0])/2.9));
  if(g.m&&x>=g.m)return x<g.m+9?5:10;return 0}
function phoned(x){switch(fx()){case'all':return top();case'detour':return G().c===undefined||x>=SIDE-16?0:null;/* 기록이 끊긴 데부터 돌아가는 길이 이어진다 */case'entry':return x<158?0:null;case'half':return x<G().c+50?top():null}return null}
const ground=x=>{if(fx()==='detour'&&x>=SIDE-16)return 0;const g=official(x);return g===null?phoned(x):g};
let mode='r',MD=null;/* r: 기록 길, m: 실제 지도 */
function end(){if(mode==='m')return 324;const g=G();switch(fx()){case'all':case'detour':return 324;case'entry':return 134;case'half':return g.c+28;case'bad':return g.r[0]-22;case'blocked':case'nodetour':return Math.min(SIDE,g.z||SIDE)-22}return g.e}
function trace(f,from,to,sharp){let d='',last=null;for(let x=from;x<=to;x++){const g=f(x);if(g===null){last=null;continue}const y=B-g;d+=last===null?`M${x} ${y.toFixed(1)}`:sharp&&y!==last?`H${x}V${y}`:`L${x} ${y.toFixed(1)}`;last=y}return d}

const wheel=(x,r,o)=>`<g class="wh" data-x="${x}" data-r="${r}"><circle r="${r}" fill="${o?'none':'#0a5c42'}" stroke="#fff" stroke-width="${o?3:2.6}"/><path d="M${-r+1.5} 0H${r-1.5}${o?`M0 ${-r+1.5}V${r-1.5}`:''}" stroke="#fff" stroke-width="1.1"/></g>`;
const RIDE={
s:'<path d="M-13-24h27a14 14 0 0 1-14 14h-2a11 11 0 0 1-11-11zM-13-24a14 14 0 0 1 14-14v14z" fill="#fff"/><path d="M-13-24l-9-10h-6M-8-11l-5 5M7-11l6 5" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'+wheel(-13,5)+wheel(13,5),
w:'<path d="M-17-39h6l3 19H8l6 14h6" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M-9-29H6v8" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'+wheel(-6,12,1)+wheel(14,3.6)};

/* 답을 들어도 남는 이름표 */
const NONE=/미조사|기록 없음|없음’/,DIRT=/흙길|돌길/,keep=t=>{const g=G(),f=fx();return!f||(g.c===undefined?!(DIRT.test(t)&&/^(fine|bad)$/.test(f)):!!g.s&&!NONE.test(t))};
/* 길 옆에 띄우는 것: t 계단, u 경사, b 막음 */
function loose(){const g=G(),f=fx(),o=[];if(g.f)o.push({t:g.f,x:300,bad:f==='nodetour'});if(f==='stairs')o.push({t:'t',x:g.c+80>300?290:g.c+80,bad:1});if(f==='step')o.push({t:'t',x:118,bad:1});if(f==='blocked')o.push({t:'b',x:300,bad:1});return o}
let drag=null;const svg=$('#road'),stage=$('.stage'),res=$('.res');let far=0,x=START,target=START,raf=0,done=false,held=false,touched=false;
function draw(){const g=G(),f=fx(),Y='#ffd338',H=BAD.includes(f)?'#ffb59a':'#8ff0cb',line=(fn,a,b,col,sharp,x='')=>{const d=trace(fn,a,b,sharp);return d?`<path d="${d}" fill="none" stroke="${col}" stroke-width="5" stroke-linejoin="round" ${x}/>`:''},dots=(a,col,y=0)=>`<path d="M${a} ${B-y}H${W}" stroke="${col}" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round"/>`,tag=(t,tx,col,y=B+21)=>`<text x="${tx}" y="${y}" font-size="13" font-weight="800" fill="${col}">${t}</text>`;let s='';
  s+=line(official,0,W,'#fff',!!g.m);
  if(g.r)s+=line(official,g.r[0],Math.min(g.r[1],W),f==='fine'||f==='bad'?H:'#d9a566');if(g.m)s+=line(official,g.m-3,g.m+16,Y,1);
  /* 어디 있는지 모르는 것은 길에 붙이지 않고 위에 따로 그린다 */
  loose().forEach(o=>{const a=o.x-8,y=o.bad&&!g.f?B-22:B-50;s+=`<path d="${o.t==='t'?`M${a} ${y}h15v-8h15v-8h15v-8h16`:o.t==='u'?`M${a} ${y}l61-24`:`M${a+6} ${y}v-24m40 24v-24M${a} ${y-18}h52M${a} ${y-9}h52`}" fill="none" stroke="${o.bad?H:Y}" stroke-width="${o.t==='b'?4:5}" stroke-linejoin="round"/>`});
  if(g.z&&f!=='detour')s+=dots(g.z+8,'#cfe6dc');
  if(f==='detour')s+=`<path d="M${Math.min(SIDE-14,g.z||W)} ${B}H${W}" stroke="${H}" stroke-width="5" stroke-dasharray="13 6"/>`;
  else if(g.c!==undefined){const q={entry:158,half:g.c+50}[f]??g.c;if(f!=='all')s+=dots(q+9,'#cfe6dc',top());
    if(f)s+=line(phoned,g.c,W,H,1,f==='all'||f==='half'?'stroke-dasharray="13 6"':'')}
  s=`<g class="ahead"><path d="M0 ${B}H${W}" stroke="#a9e3ee" stroke-width="5" opacity=".7"/><text x="205" y="${B-16}" font-size="13" font-weight="800" fill="#c9f1fa" text-anchor="middle">AI 추천만 보고 떠올린 길</text></g><clipPath id="seen"><rect y="0" height="200" width="${W}"/></clipPath><g clip-path="url(#seen)">`+s;
  /* 전화 답은 길 위, 기록은 길 아래에 적어 서로 지우지 않는다 */
  if(f){const t='전화: '+TAG[f],a=g.c!==undefined?(f==='entry'?20:g.c+4):/^(fine|bad)$/.test(f)?g.r[0]:f==='blocked'?110:f==='clear'?20:120;s+=tag(t,Math.min(a,354-t.length*9),H,58)}
  (g.l||[]).forEach(([t,x])=>{if(keep(t))s+=tag(t,x,g.c===undefined?Y:'#fff')});
  s+='</g>';[['출발',14,'start'],['입구',150,'middle'],['안쪽 길',286,'middle']].forEach(([t,tx,a])=>s+=`<text x="${tx}" y="${B+40}" font-size="13.5" fill="#dcefe7" text-anchor="${a}">${t}</text>`);
  svg.innerHTML=s+`<path class="tick" d="M150 ${B+7}v14" stroke="#dcefe7" stroke-width="1.4"/><g id="ride">${RIDE[who]}</g>`;place();if(V)scene()}
function place(){const w=$$('#ride .wh'),[a,b]=w.map(e=>+e.dataset.x),[ra,rb]=w.map(e=>+e.dataset.r+1.3),y=v=>B-2.5-(ground(v)??0),y1=y(x+a),y2=y(x+b);
  $('#ride').setAttribute('transform',`translate(${x.toFixed(1)} ${(y1-(y2-y1)*a/(b-a)).toFixed(1)}) rotate(${(Math.atan2(y2-y1,b-a)*180/Math.PI).toFixed(1)})`);
  w.forEach((e,i)=>e.setAttribute('transform',`translate(${e.dataset.x} ${-(i?rb:ra)}) rotate(${(x*57/(i?rb:ra))%360})`));
  /* 바퀴가 지나간 만큼만 길이 드러난다 */
  far=done?W:Math.max(far,x+20);$('#seen rect').setAttribute('width',far);$('.ahead').style.display=done?'none':'';$('.ahead path').setAttribute('d',`M${Math.min(far,W)} ${B}H${W}`);$('.ahead text').style.display=far>95?'none':'';
  if(!done){svg.setAttribute('aria-valuetext',where());if(touched&&!plan&&(held||target>x+1))hint('지금: '+where())}
  svg.setAttribute('aria-valuenow',Math.round((x-START)/Math.max(1,end()-START)*100))}
/* 지금 어디쯤인지. 화면 아래 안내와 화면 읽기 프로그램이 함께 쓴다 */
function where(){if(mode==='m'&&MD&&V&&V.map){const u=V.map.STOP*(x-START)/294;return x<=START+2?'출발':`${Math.round(u/V.map.len*MD.i.len/10)*10}m쯤, ${(k=>({p:'포장된 ',u:'비포장 ',q:'바닥 모르는 ',t:'계단 앞'})[k.toLowerCase()]+(k==='t'?'':k===k.toLowerCase()?'길':'찻길'))(V.map.at(u).k)}${(q=>q?', 경사 '+q[0]:'')((MD.q||[]).find(q=>{const m=u/V.map.len*MD.i.len;return m>=q[1]&&m<=q[2]}))}`}const l=land(x),k=l&&l.k;if(x<=START+2)return'출발';if(x<128)return k==='dirt'?'입구로 가는 흙길':'입구로 가는 길';if(x<172)return'입구';return k==='dirt'?'안쪽 흙길':k==='good'||k==='bad'?'전화로 들은 길':'안쪽 길'}
const hint=t=>{const h=$('#hint');if(h.textContent!==t)h.textContent=t};
/* 평지는 손가락을 바로 따라오고, 흙길과 오르막은 앞으로 밀 때 무겁다 */
const heavy=()=>{const g=G();return mode==='r'&&fx()!=='detour'&&((g.r&&fx()!=='fine'&&x>g.r[0]-16&&x<g.r[1])||(g.m&&x>g.m-18&&x<g.m+14))};
let was=0,roll0=0,stroll=false;/* 단추로 밀 때만 천천히 걷는다 */function step(now){const k=was&&now?Math.min(3,(now-was)/16.7):1;was=now||0;raf=0;const goal=Math.max(START,Math.min(target,end())),d=goal-x,h=d>0&&heavy(),v=k*(mode==='m'?(held?9:.72):held?(h?1.6:40):!stroll?(h?1.8:3):Math.min(h?1.2:1.7,Math.max(.7,(end()-START)/135))*Math.min(1,.22+(x-Math.min(roll0,x))/16)*Math.min(1,.2+Math.abs(d)/16));
  x+=Math.sign(d)*Math.min(Math.abs(d),v);
  if(held&&h&&navigator.vibrate&&Math.round(x)%7===0)try{navigator.vibrate(10)}catch(e){}
  place();if(x>=end()-.5&&target>=end()-.5)finish();
  if(Math.abs(goal-x)>.2)raf=requestAnimationFrame(step);else was=0}
const kick=()=>{if(!raf)raf=requestAnimationFrame(step)};
function reveal(){if(!res.classList.contains('pre'))return;res.classList.remove('pre');$('#live').textContent=$$('.res h2 span').find(e=>!e.hidden).textContent}
/* 지금 그림에 있는 색만 설명한다 */
const mapsay=few=>{if(!MD)return'';const i=MD.i,s=i.sf;if(!i.free)return'지도에 그려진 길로는 계단을 지나야 합니다. '+(i.el?`가까이에 ${i.el==='승강기'?'승강기':`승강기(${i.el})`} 표시가 있으니 이어지는지 물어보세요`:'승강기가 있는지 물어보세요');
  const o=[],all=(n,t)=>n>i.len-10?`전부\u00a0${t}`:`${t}\u00a0${n}m`,up=Math.abs(i.up||0),steep=up>=5&&up/i.len>=.05,rise=`${i.up>0?'오르막':'내리막'}\u00a0${up}m쯤`;
  /* 급한 것부터 적는다. 그림 아래 안내(few)에는 앞의 둘만, 나머지는 ‘지도에서 잰 길’에 */
  if(i.stp)o.push(`가파른\u00a0곳\u00a0${i.stp}m\u2060(최고\u00a0${i.inc[0][0]})`);else if(i.inc.length)o.push(`경사\u00a0${i.inc[0][0]}\u2060(${i.inc[0][1]}m)`);
  if(steep)o.push(rise+'(가파를\u00a0수\u00a0있음)');if(i.kb)o.push(`턱\u2060(연석)\u00a0${i.kb}곳`);if(s.car>=10)o.push(all(s.car,'찻길'));if(MD.off>=15)o.push(`마지막\u00a0${MD.off}m는 지도에\u00a0길\u00a0없음`);if(s.u>=10)o.push(all(s.u,'비포장'));if(s.q>=10)o.push(all(s.q,'바닥\u00a0모름'));if(up>=5&&!steep)o.push(rise);if(few)o.splice(2);
  return`${i.st?'계단을 돌아가는 길':'지도에 계단 표시가 없는 길'} ${i.len}m`+(o.length?`. ${o.join(', ')}`:'')};
function legend(){if(plan)return plansay();if(mode==='m')return mapsay(1);const g=G();if(G().c===0&&!ans)return'길 기록이 없습니다. 못 간다는 뜻은 아닙니다';const h=$('#road g[clip-path]').innerHTML,o=[];if(h.includes('stroke="#fff" stroke-width="5"'))o.push('흰 길은 기록');if(g.r&&!/^(fine|bad)$/.test(fx()))o.push('갈색은 '+(g.l[0][0].includes('돌길')?'돌길·흙길':'흙길'));if(g.m)o.push('노란 길은 조심');if(g.f&&fx()!=='nodetour')o.push(g.f==='t'?'노란 계단은 일부 구간':'노란 경사는 일부 구간');if(ans)o.push(`${BAD.includes(ans.fx)?'주황은':'연두는'} 전화로 들은 답`);if(h.includes('dasharray="1 9"'))o.push('점선은 모르는 길');return o.join(', ')}
function finish(){if(done)return;done=true;stage.classList.toggle('fin',mode==='r');place();svg.setAttribute('aria-valuetext',mode==='m'?mapsay():svg.dataset.h);reveal();if(mode==='m')$('#live').textContent=mapsay();$('#push').classList.add('done');$('#push').textContent=calm?'처음으로':'다시 밀기';$('#hint').textContent=legend();callable(1);
  if(mode==='m')return;const bump=!ans&&(G().c!==undefined||G().z)||BAD.includes(fx());if(V){if(bump)V.shake=.35}else if(!calm&&svg.animate&&(!ans&&(G().c!==undefined||G().z)||BAD.includes(fx())))svg.animate([{transform:'none'},{transform:'translateX(-5px)'},{transform:'translateX(2px)'},{transform:'none'}],{duration:240})}
/* 끝까지 갔다가 되돌리면 단추와 안내도 처음으로 */
/* 도착하면 다음 할 일(전화)을 노란 단추로 */
const sent=()=>!!ans&&!ans.from;function callable(on){const b=$('#toask');if(b){b.hidden=!on;b.textContent=sent()?'답 보내기':'전화로 묻기';stage.classList.toggle('ask-on',!!on)}}
function undo(){if(!done)return;done=false;callable(0);stage.classList.remove('fin');$('#push').classList.remove('done');$('#push').textContent='밀어 보기';$('#hint').textContent='오른쪽으로 밀어 보세요'}
function rest(){roll0=0;callable(0);if(V&&V.map)V.map.set=0;if(V&&!(V.intro>0))V.cp=V.ct=null;drag=null;held=false;x=START;target=START;done=false;stage.classList.remove('fin');far=0;$('#push').classList.remove('done');$('#push').textContent='밀어 보기';$('#hint').textContent='오른쪽으로 밀어 보세요';place()}
let wish=false;const folded=()=>mode==='m'&&(!V||!V.map);/* 지도를 받는 중에는 밀지 않고, 다 펴지면 이어서 민다 */
function roll(from,late){if(folded()){wish=true;return}clearTimeout(nudge);clearTimeout(auto);undo();touched=true;if(from!=null)x=from;roll0=x;stroll=true;done=false;far=from===START?0:far;target=end();if(calm){x=target;place();finish()}else if(late)nudge=setTimeout(kick,late);else kick()}

/* 전화 답이 있어도 기록의 조심할 점은 함께 보여 준다 */
const warn=()=>!!ans&&G().c===undefined&&!!G().l;
function texts(){
  $$('[data-w]').forEach(e=>{if(e.closest('.who'))e.setAttribute('aria-pressed',e.dataset.w===who);else e.hidden=e.dataset.w!==who});
  const h=ans?`${ans.from?'보낸 사람이 들은 답':'내가 들은 답'}: ${ans.label}`:M().h;$$('.res h2 span').forEach(e=>{e.hidden=e.dataset.w!==who;if(e.dataset.w===who)e.textContent=h});svg.setAttribute('aria-label',`${D.n}, ${NAME[who]} 밀기`);svg.dataset.h=h;
  if(!res.classList.contains('pre'))$('#live').textContent=h;$('#told').hidden=!ans;$('#told').classList.toggle('no',!!ans&&BAD.includes(ans.fx));$('#unknown dd').innerHTML='<span></span>';$('#unknown dd span').textContent=ans?LEFT[ans.fx]+(M().k?', '+M().k:''):M().u;$('#rec').hidden=!warn();$('#rec').textContent='관광공사 기록: '+M().h;$('#drop').hidden=!(ans&&ans.from);if(ans)$('#told dd span').textContent=`${ans.label}. ${day(ans.day)}에 적음, ${NAME[who]}${ans.from?'. 보낸 사람이 적은 답이며 공식 기록이 아닙니다':''}${other?`. 내가 적어 둔 답은 ‘${other.label}’입니다`:''}`;
  $$('.heard [data-i]').forEach(b=>{b.setAttribute('aria-pressed',!!ans&&!ans.from&&b.dataset.i===ans.fx);b.classList.toggle('no',BAD.includes(b.dataset.i))});const k=$('#kept');if(k)k.textContent=saved?'답은 이 기기에만 저장됩니다. 보내기를 누르면 고른 답이 링크에 담깁니다.':'이 브라우저에는 저장되지 않습니다. 보내기로 링크를 남겨 두세요.';
  $$('.list a,#more,.back,.logo,.seekl').forEach(a=>a.href=a.getAttribute('href').split('#')[0]+'#'+who)}
const sync=()=>{try{history.replaceState(null,'','#'+who+(ans&&ans.from?`.${ans.fx}.${ans.day}`:''))}catch(e){}};
function setWho(w){who=w;store.set('g-who',w);link=null;load();texts();rest();draw();list();sync();clearTimeout(nudge);clearTimeout(auto);if(ans||!res.classList.contains('pre'))roll(START);else{touched=false;wait()}if(plan)$('#hint').textContent=plansay()}
$$('.who button').forEach(b=>b.onclick=()=>setWho(b.dataset.w));
{const b=$('#toask');if(b)b.onclick=()=>sent()?$('#share').onclick(b):$('.ask').scrollIntoView({block:'start',behavior:calm?'auto':'smooth'})}
$('#push').onclick=()=>calm&&done?rest():roll(START);
/* 실제 지도: 누를 때 받아 온다 */
const js=u=>new Promise((y,n)=>{const e=document.createElement('script');e.src=ROOT+u;e.onload=y;e.onerror=n;document.head.append(e)}),modes=$$('.mode button');let mapjs=null,turn=0;
/* 입체를 쓰지 않을 때(동작 줄이기, 오래된 기기)의 실제 지도: 멈춘 그림 한 장 */
let plan=null;const plansay=()=>mapsay(1)+'. 그림에서 '+[keys(MD),MD.m.some(m=>m[0]==='t')?'노란 길은 이 길의 계단':'',MD.s.length?'주황 점선은 둘레의 다른 계단':'',MD.off>=15?'흰 점선은 지도에 없는 길':''].filter(Boolean).join(', ');const keys=d=>[[/^p$/i,'흰색은 포장'],[/^u$/i,'갈색은 비포장'],[/^q$/i,'회색은 바닥 모름'],[/^[PUQ]$/,'주황 테두리는 찻길']].filter(([k])=>d.m.some(m=>k.test(m[0]))).map(k=>k[1]).join(', ');const unplan=()=>{if(!stage.classList.contains('d3'))turn++;/* 받는 중이던 지도도 무른다 */if(!plan)return;plan.remove();plan=null;stage.classList.remove('planned','onmap');mark();$('#hint').textContent=done?legend():'오른쪽으로 밀어 보세요'};
const openplan=async s=>{const me=++turn;try{const d=await fetch(ROOT+'m/'+encodeURIComponent(s)+'.json').then(r=>{if(!r.ok)throw 0;return r.json()});if(me!==turn||stage.classList.contains('d3'))return;if(plan)plan.remove();MD=d;
  const R=d.R*2,P=(a,i,z)=>{let o='';for(let k=i;k<a.length;k+=2)o+=(k>i?'L':'M')+a[k]+' '+-a[k+1];return o+(z?'Z':'')},p=(D,x)=>`<path d="${D}" ${x}/>`,all=d.m.flatMap(m=>m.slice(1)),x0=all[0],y0=-all[1],C={p:'#fff',u:'#c98d4e',q:'#aebac0',t:'#ffc21f'},T=(t,x,y,b,f)=>{const w=t.length*R*.068+R*.06,X=Math.max(-R*.98,Math.min(R*.98-w,x-w/2));return`<rect x="${X}" y="${y-R*.13}" width="${w}" height="${R*.115}" rx="${R*.02}" fill="${b}"/><text x="${X+w/2}" y="${y-R*.045}" text-anchor="middle" font-size="${R*.077}" font-weight="800" fill="${f}">${t.replace(/[<&]/g,'')}</text>`};
  const e=document.createElement('div');e.id='plan';e.innerHTML=`<svg viewBox="${-R} ${-R} ${2*R} ${2*R}" role="img" aria-label="${D.n} 지도"><clipPath id="pc"><circle r="${R}"/></clipPath><g clip-path="url(#pc)"><circle r="${R}" fill="#cfe3b4"/>`+d.f.map(a=>p(P(a,1,1),`fill="${{g:'#bcd99b',t:'#a5c98a',s:'#f0dfb4'}[a[0]]}"`)).join('')+d.w.map(a=>p(P(a,0,1),'fill="#8fcbe0"')).join('')+d.r.map(a=>p(P(a,2),`fill="none" stroke-linejoin="round" stroke="${a[0]==='w'?'#8fcbe0':'#fbf8ef'}" stroke-width="${Math.max(5,a[1]*2)}"`)).join('')+d.b.map(a=>p(P(a,1,1),'fill="#e2cda9" stroke="#c9b189"')).join('')+d.s.map(a=>p(P(a,0),`fill="none" stroke="#e58a00" stroke-width="${R*.03}" stroke-dasharray="6 4"`)).join('')+d.m.map(a=>p(P(a,1),`fill="none" stroke-linejoin="round" stroke="${a[0]!==a[0].toLowerCase()?'#e0562b':'#14506a'}" stroke-width="${R*.055}"`)).join('')+d.m.map(a=>p(P(a,1),`fill="none" stroke-linejoin="round" stroke="${C[a[0].toLowerCase()]}" stroke-width="${R*.034}"`)).join('')+`<circle cx="${x0}" cy="${y0}" r="${R*.04}" fill="#14506a"/><circle cx="${d.p[0]}" cy="${-d.p[1]}" r="${R*.05}" fill="#ffd338" stroke="#14201c" stroke-width="${R*.012}"/></g>`+(d.off>=15?p(`M${all[all.length-2]} ${-all[all.length-1]}L${d.p[0]} ${-d.p[1]}`,`fill="none" stroke="#fff" stroke-width="${R*.022}" stroke-linecap="round" stroke-dasharray="1 ${R*.04}"`):'')+(m=>m?T('계단',m[1],-m[2]-R*.03,'#ffc21f','#14201c'):'')(d.m.find(m=>m[0]==='t'))+T('출발: '+d.k,x0,y0+R*(y0>-d.p[1]?.2:-.05),'#14506a','#fff')+T(d.g||D.n,d.p[0],-d.p[1]+R*(y0>-d.p[1]?-.05:.2),'#fff','#14201c')+(d.x||[]).slice(0,1).map(a=>T(a[0],a[1],-a[2]-R*.03,'#ffc21f','#14201c')).join('')+'</svg>';
  svg.after(e);plan=e;stage.classList.add('planned','onmap');mark();$('#hint').textContent=plansay();$('#live').textContent=mapsay()}catch(e){if(me===turn)$('#hint').textContent='지도를 펴지 못했습니다'}};
const mark=()=>{modes.forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===(plan?'m':mode)));stage.classList.toggle('onmap',mode==='m'||!!plan);$('.mode').classList.toggle('none',!D.m)};
function fold(){if(V&&V.map){V.map.end();V.map=null}}
function record(){mode='r';turn++;wish=false;fold();mark();if(V){V.cp=V.ct=null;V.resize()}}
async function world(s){const me=++turn;$('#hint').textContent='지도를 펴는 중';try{const[d]=await Promise.all([fetch(ROOT+'m/'+encodeURIComponent(s)+'.json').then(r=>{if(!r.ok)throw 0;return r.json()}),mapjs||(mapjs=js('map.js'))]);if(me!==turn||!V)return;fold();MD=d;V.map=Map3D(V,d,{place:D.n,ride:who,kit:V.kit,small:innerWidth<700||V.dpr<1.5});V.r.compile(V.map.scene,V.cam);if(!done)$('#hint').textContent='오른쪽으로 밀어 보세요. '+keys(d)+(ans?'. 전화 답은 ‘관광공사 기록’ 그림에 있습니다':'');if(wish){wish=false;roll(START)}}catch(e){if(!window.Map3D)mapjs=null;if(me===turn){record();rest();$('#hint').textContent='지도를 펴지 못했습니다'}}}
modes.forEach(b=>b.onclick=()=>{if(!stage.classList.contains('d3')){if(b.dataset.m==='m'){if(!plan)openplan(D.m)}else unplan();return}if(b.dataset.m===mode)return;clearTimeout(nudge);clearTimeout(auto);if(b.dataset.m==='r'){record();rest();return}mode='m';mark();touched=true;rest();world(D.m)});

/* 입체 길. 못 쓰는 기기, 느린 기기, 동작 줄이기에서는 위의 평면 그림이 그대로 나온다 */
let V=null,later=false;const ready=()=>{if(later){later=false;if(!touched)wait()}},flat=()=>{if(mode==='m')record();if(V)V.dispose();V=null;stage.classList.remove('d3','on');const c=$('canvas',stage);if(c)c.remove();ready()};
function land(x){const g=G(),f=fx();if(f==='detour'&&x>=SIDE-16)return{y:0,k:'good'};
  const o=official(x);if(o===null){const p=phoned(x);return p===null?null:{y:p/50,k:f==='half'?'bad':'good'}}
  if(g.r&&x>=g.r[0]&&x<g.r[1])return{y:0,k:f==='fine'?'good':f==='bad'?'bad':'dirt'};
  if(g.q&&x>=150)return{y:o/50,k:'road',tilt:Math.atan(RISE*.4)};
  return{y:o/50,k:g.m&&x>=g.m&&x<g.m+16?'warn':'road'}}
function scene(){const g=G(),f=fx(),L=[];(g.l||[]).forEach(([t])=>{if(!keep(t))return;const none=NONE.test(t),k=none?'none':DIRT.test(t)?'dirt':g.s||/도로/.test(t)?'road':'warn';
    L.push(none?{t:t.startsWith('시설')?t:'여기부터 '+(t.endsWith('기록 없음')?'기록 없음':'미조사'),k,x:Math.max(g.c,62)+16,h:.75,s:.5}:k==='dirt'?{t,k,x:g.r[0]+(g.r[1]-g.r[0])*.6,s:-1.35,h:.75}:k==='road'?{t,k,x:200,s:-1.35,h:.75}:g.f?{t,k,x:300,s:1.9,h:2.1}:{t,k,x:(g.m||250)+18,s:1.25,h:.8})});
  if(f){const x=g.c!==undefined?(f==='entry'?110:f==='all'?g.c+70:f==='half'?g.c+30:loose()[0].x):f==='blocked'?300:f==='clear'?200:/^(fine|bad)$/.test(f)?g.r[0]+20:SIDE+6;L.push({t:'전화: '+TAG[f],k:BAD.includes(f)?'bad':'good',x,s:/^(st|bl)/.test(f)?1.5:-.7,h:/^(st|bl)/.test(f)?2.1:1.75})}
  if(mode==='m')world(D.m);V.x=x;V.build({place:D.n,ride:who,land,labels:L,open:g.o,loose:loose().map(o=>({...o,side:o.bad&&!g.f||g.z&&f!=='detour'?1.8:2.35}))});V.k=done?1:0}
function lift(){if(calm||!window.WebGLRenderingContext)return;stage.classList.add('d3');
  const slow=setTimeout(flat,12000);
  js('three.min.js').then(()=>js('places.js')).then(()=>js('scene.js')).then(()=>document.fonts?Promise.race([document.fonts.load('800 40px P','길'),new Promise(r=>setTimeout(r,2500))]):0).then(()=>{if(!stage.classList.contains('d3'))return;clearTimeout(slow);V=new Road3D(stage,svg);window.road3d=V;V.r.domElement.addEventListener('webglcontextlost',flat);scene();V.r.compile(V.scene,V.cam);V.reach(x,0,true);V.frame(.016,0);stage.classList.add('on');ready();
    let last=0,seen=true,n=[],sum=0,age=0,slowly=0,cut=0,still=0,px=x;if(window.IntersectionObserver)new IntersectionObserver(e=>{seen=e[e.length-1].isIntersecting}).observe(stage);
    const loop=now=>{if(!V)return;requestAnimationFrame(loop);const dt=(now-last)/1000;if(!seen||document.hidden){last=now;n=[];sum=0;return}
      still=x!==px||!done?0:still+dt;px=x;if(still>12&&dt<.03)return;last=now;
      /* 처음 1.5초(준비하는 때)는 재지 않는다. 2초 내리 느리면 그림자와 해상도를 먼저 줄이고, 그래도 느리면 평면으로 */
      age+=Math.min(dt,.2);if(age>1.5&&still<6&&dt<1){sum+=dt;n.push(dt);if(sum>1){const a=n.sort((a,b)=>a-b)[n.length>>1];n=[];sum=0;slowly=a>.036?slowly+1:0;if(slowly>1){if(!cut){cut=1;slowly=0;V.dpr=1;V.sun.castShadow=false;if(V.map)V.map.light.castShadow=false;V.resize()}else if(a>.07)return flat()}}}
      const d5=Math.min(dt,.05);if(mode==='m'&&V.map){V.map.show(x,done,d5,now/1000);return}V.x=x;V.end=done?1:0;V.reach(x,done?1:0);V.frame(d5,now/1000)};requestAnimationFrame(loop)}).catch(()=>{clearTimeout(slow);flat()})}

/* 마우스나 손가락으로 만진 뒤에는 자판용 테두리를 보이지 않는다 */
addEventListener('pointerdown',()=>stage.classList.add('hand'),true);addEventListener('keydown',()=>stage.classList.remove('hand'),true);
/* 손가락: 옆으로 5px 넘게 움직였을 때만 밀기로 본다 */
stage.addEventListener('pointerdown',e=>{if(e.target.closest('button,a')||plan||folded())return;if(x<=START)clearTimeout(nudge);drag={id:e.pointerId,x:e.clientX,y:e.clientY,from:null}});
stage.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;const dx=e.clientX-drag.x;
  if(drag.from===null){if(Math.abs(dx)<5||Math.abs(dx)<Math.abs(e.clientY-drag.y))return;clearTimeout(nudge);clearTimeout(auto);touched=true;held=true;stroll=false;drag.from=x;try{stage.setPointerCapture(e.pointerId)}catch(_){}}
  if(dx<0)undo();target=Math.max(START,drag.from+dx*W/Math.min(520,svg.getBoundingClientRect().width));if(calm){x=Math.min(target,end());place();if(x>=end()-.5)finish()}else kick()});
['pointerup','pointercancel','lostpointercapture'].forEach(t=>stage.addEventListener(t,e=>{if(!drag||e.pointerId!==drag.id||t==='lostpointercapture'&&e.target!==stage)return;if(drag.from!==null&&!done){/* 끝을 넘겨 밀었으면 끝까지, 도중에 놓으면 잠깐 뒤 이어서 굴러간다 */if(target>=end())kick();else{target=Math.min(target,x);if(res.classList.contains('pre')){$('#hint').textContent='더 밀어 보세요';clearTimeout(auto);auto=setTimeout(()=>{if(!done&&!drag)roll()},1800)}}}drag=null;held=false}));
svg.addEventListener('keydown',e=>{if(e.key==='Home'||e.key==='End'){e.preventDefault();if(e.key==='End')roll();else{clearTimeout(nudge);clearTimeout(auto);undo();target=START;if(calm){x=START;place()}else kick()}return}const d={ArrowRight:30,ArrowUp:30,ArrowLeft:-30,ArrowDown:-30}[e.key];if(!d)return;e.preventDefault();if(folded())return;clearTimeout(nudge);clearTimeout(auto);touched=true;stroll=false;if(d<0)undo();target=Math.max(START,Math.min(end(),x+d));if(calm){x=target;place();if(x>=end()-.5)finish()}else kick()});

$('#drop').onclick=()=>{link=null;put(got(),null);load();texts();rest();draw();sync();list();roll(START)};
function answer(i){unplan();if(mode==='m')record();const same=ans&&!ans.from&&ans.fx===i;link=null;put(got(),null);saved=put(mine(),same?null:i+'.'+ymd(new Date()));load();
  /* 화면이 그림까지 올라오고 새 길이 놓인 뒤에 출발한다 */
  undo();done=false;x=target=Math.min(x,Math.max(START,end()-24),Math.max(START,(G().c??230)-30));cancelAnimationFrame(raf);raf=0;reveal();texts();draw();if(V)V.cp=V.ct=null;sync();stage.scrollIntoView({block:'start',behavior:calm?'auto':'smooth'});far=W;roll(null,700)}
$$('.heard [data-i]').forEach(b=>b.onclick=()=>answer(b.dataset.i));
async function copy(t,b){let ok=false;try{await navigator.clipboard.writeText(t);ok=true}catch(e){const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.append(a);a.select();try{ok=document.execCommand('copy')}catch(_){}a.remove()}
  const o=b.dataset.t||(b.dataset.t=b.textContent);b.textContent=b.id==='toask'?(ok?'복사됨':'복사 안 됨'):ok?'복사했습니다':'복사하지 못했습니다';$('#live').textContent=b.textContent;setTimeout(()=>b.textContent=o,1800)}
const cq=$('#cq');if(cq)cq.onclick=()=>copy(D.n+'\n'+$$('.ask [data-q]').filter(l=>!l.hidden).map(l=>'- '+l.textContent).join('\n'),cq);
const sh=$('#share');if(sh)sh.onclick=async e=>{const b=e&&e.id?e:sh;const u=new URL(location.href);u.hash=who+(ans?`.${ans.fx}.${ans.day}`:'');const t=`${D.n}, ${NAME[who]}로 갈 수 있을까? ${ans?`${day(ans.day)} 전화로 들은 답: ${ans.label}${warn()?`. 관광공사 기록: ${M().h}`:''}`:`관광공사 기록: ${M().h}`}`;if(navigator.share){try{await navigator.share({title:D.n,text:t,url:u.href});return}catch(e){if(e.name==='AbortError')return}}copy(t+'\n'+u.href,b)};

/* 첫 화면: 대표 세 곳 바꿔 밀기 */
const chips=()=>{const c=$('.chips');if(c&&HEROES)c.innerHTML=D.chips};
$$('.tabs button').forEach((b,i)=>b.onclick=()=>{unplan();D=HEROES[i];link=null;load();$$('.tabs button').forEach(o=>o.setAttribute('aria-pressed',o===b));$('.sign h2').textContent=D.n;$('.sign span').textContent=D.r;stage.setAttribute('aria-label',D.n+' 길 그림');$('#said').innerHTML=D.said;$('#ai').textContent=D.ai;$('#note').innerHTML=D.note;$('#who2').textContent=D.who2;$('#more').href=D.url;chips();res.classList.add('pre');clearTimeout(nudge);clearTimeout(auto);$('#mapnote').innerHTML=D.mn;const nomap=mode==='m'&&!D.m;if(nomap)record();mark();texts();rest();draw();if(nomap)$('#hint').textContent='이곳은 지도 길을 확인하지 못해 관광공사 기록으로 보여 줍니다';if(ans)roll(START);else{touched=false;wait()}});

/* 목록 */
const jump=$('#jump');let list=()=>{};const ul=$('#list');if(ul){
  let grp='',all=false;const LONG={서울특별시:'서울',서울시:'서울',인천광역시:'인천',인천시:'인천',대전광역시:'대전',대전시:'대전',경기도:'경기',강원특별자치도:'강원',강원도:'강원',충청북도:'충북',충청남도:'충남',전라북도:'전북',전북특별자치도:'전북',전라남도:'전남',경상북도:'경북',경상남도:'경남',제주특별자치도:'제주',제주도:'제주',부산광역시:'부산',대구광역시:'대구',광주광역시:'광주',울산광역시:'울산',세종특별자치시:'세종'},WIDE={충청도:['충북','충남'],전라도:['전북','전남'],경상도:['경북','경남'],수도권:['서울','경기','인천']};
  const q=$('#q'),items=$$('li',ul),TOP=10,words=s=>{for(const k in LONG)s=s.replaceAll(k,LONG[k]+' ');for(const k in WIDE)s=s.replaceAll(k,k+' ');return s.toLowerCase().split(/\s+/).filter(Boolean)},hit=(l,w)=>w.every(k=>(WIDE[k]||WIDE[k+'도']||[k]).some(v=>l.dataset.k.includes(v)));
  const f=()=>{const w=words(q.value);let n=0,any=0,hid=0;$$('li',ul).forEach(l=>{const t=hit(l,w),m=t&&(!grp||l.dataset[who==='w'?'v':'s']===grp);any+=t;n+=m;l.hidden=!m||(!all&&!grp&&!w.length&&n>TOP&&!l.classList.contains('mine'));hid+=m&&l.hidden});
    const g=grp?$(`.rows [data-g=${grp}] span`).textContent:'';
    $('#cnt').textContent=n?(g?g+' ':'')+n+'곳':any?`‘${q.value.trim()}’에는 이 묶음에 든 곳이 없습니다. 다른 묶음에 ${any}곳이 있습니다.`:'찾는 이름이 없습니다. 여기에는 AI 답과 순위에 나온 58곳만 있습니다. 짧게 줄이거나 지역으로 찾아 보세요.';$('#every').hidden=!grp&&!w.length;$('#rest').hidden=!hid;$('#rest').textContent=`나머지 ${hid}곳 더 보기`;$('.find').classList.toggle('typing',!!w.length);try{sessionStorage.setItem('g-find',JSON.stringify([q.value,grp,all]))}catch(e){}};
  list=()=>{let n=0;const key=who==='w'?'v':'s';items.sort((a,b)=>a.dataset[key]<b.dataset[key]?-1:a.dataset[key]>b.dataset[key]?1:a.dataset.n-b.dataset.n);items.forEach(l=>{const a=read(get(mine(l.dataset.i)))||read(get(got(l.dataset.i))),e=$(`.st[data-w=${who}]`,l);e.dataset.o=e.dataset.o||e.textContent;e.textContent=a?`전화로 들은 답: ${a.label}${l.dataset[key]==='b'?`. 기록: ${e.dataset.o}`:''}`:e.dataset.o;l.classList.toggle('mine',!!a);l.classList.toggle('no',!!a&&BAD.includes(a.fx));n+=!!a});ul.append(...items.filter(l=>l.classList.contains('mine')),...items.filter(l=>!l.classList.contains('mine')));jump.textContent=n?`전화 답이 있는 ${n}곳 이어서 보기`:'';jump.hidden=!n;f()};
  const pick=g=>{grp=g;$$('.rows button').forEach(o=>o.setAttribute('aria-pressed',o.dataset.g===grp));f()},go=()=>$('.cnt').scrollIntoView({block:'start',behavior:calm?'auto':'smooth'});
  /* 첫 화면 맨 위의 찾기: 쓰는 대로 다섯 곳까지 바로 보여 준다 */
  const q0=$('#q0'),hits=$('#hits'),look=()=>{const w=words(q0.value).filter(k=>!/^(유모차|휠체어|아기|아이|가는|길|갈만한|곳|돼|되나요?|될까)(로|랑|와)?\??$/.test(k)),m=w.length?items.filter(l=>hit(l,w)):[];hits.textContent='';m.slice(0,5).forEach(l=>{const a=document.createElement('a'),b=document.createElement('b'),s=document.createElement('small'),e=document.createElement('li');a.href=$('a',l).getAttribute('href').split('#')[0]+'#'+who;b.textContent=$('b',l).textContent;s.textContent=$(`.st[data-w=${who}]`,l).textContent;a.append(b,s);e.append(a);hits.append(e)});
    if(w.length&&(!m.length||m.length>5)){const e=document.createElement('li'),b=document.createElement(m.length?'button':'p');b.textContent=m.length?`${m.length}곳 모두 보기`:'목록에 없는 곳입니다. AI 답과 순위에 나온 58곳만 있습니다.';if(m.length){b.type='button';b.onclick=()=>{q.value=q0.value;pick('');hits.hidden=true;go()}}e.append(b);
      if(!m.length)for(const[t,fn]of[['전화로 물어볼 질문 복사',b=>copy(`${q0.value.trim()}\n- 입구에서 안쪽까지 계단 없이 ${NAME[who]}로 갈 수 있나요?\n- ${who==='w'?'장애인 주차 자리와 화장실이 있나요?':'유모차를 빌릴 수 있나요? 수유실도 있나요?'}`,b)],['58곳 모두 보기',()=>{q.value='';all=true;pick('');hits.hidden=true;go()}]]){const b=document.createElement('button');b.type='button';b.textContent=t;b.onclick=()=>fn(b);e.append(b)}hits.append(e)}hits.hidden=!w.length};
  q0.oninput=q0.onfocus=look;$('#seek').onsubmit=e=>{e.preventDefault();look();const a=$('a',hits);if(a)location.href=a.href};$('#seek').onkeydown=e=>{if(e.key==='Escape')hits.hidden=true};document.addEventListener('pointerdown',e=>{if(!e.target.closest('#seek'))hits.hidden=true});
  q.oninput=f;$$('.rows button').forEach(b=>b.onclick=()=>{pick(grp===b.dataset.g?'':b.dataset.g);if(grp)go()});
  $('#rest').onclick=()=>{const first=$$('li',ul).find(l=>l.hidden);all=true;f();if(first)$('a',first).focus({preventScroll:true})};$('#every').onclick=()=>{q.value='';all=true;pick('');q.focus({preventScroll:true})};
  jump.onclick=()=>{const m=$('.mine',ul);(m||$('.find')).scrollIntoView({block:'start',behavior:calm?'auto':'smooth'});if(!m)q.focus({preventScroll:true})};
  try{const o=JSON.parse(sessionStorage.getItem('g-find'));if(o){q.value=o[0];all=o[2];if(o[1])grp=o[1];$$('.rows button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.g===grp))}}catch(e){}
  list();if(location.search==='?find')q0.focus();if(location.search==='?list')requestAnimationFrame(()=>$('.find').scrollIntoView())}

/* 잠깐 움찔해 밀 수 있음을 알리고 기다린다. 그대로 두거나 아래로 넘기면 결과를 보여 준다 */
let nudge,auto;function wait(){/* 동작 줄이기에서는 저절로 넘기지 않는다. 누르면 결과가 바로 나온다 */if(calm)return;/* 입체 길이 뜬 뒤부터 센다 */if(stage.classList.contains('d3')&&!stage.classList.contains('on')){later=true;return}nudge=setTimeout(()=>{if(touched||calm)return;target=Math.min(56,(START+end())/2);kick()},700);auto=setTimeout(()=>{if(!touched)roll()},HEROES?7000:4000)}
addEventListener('scroll',()=>{if(!done&&!held&&scrollY>120&&res.classList.contains('pre')){roll();reveal()}},{passive:true});
addEventListener('hashchange',()=>location.reload());addEventListener('pageshow',e=>{if(!e.persisted)return;const w=store.get('g-who')==='w'?'w':'s';if(w!==who)setWho(w);else{load();texts();draw();list();if(ans)roll(START)}});
mark();lift();chips();res.classList.add('pre');texts();draw();rest();if(ans)roll(START);else wait();
})();
