/* 화면과 소리의 왼쪽·오른쪽을 1m마다 지도 좌표와 대 본다. 틀리거나, '길 옆'이라고만 말하는 자리가 너무 많으면 종료코드 1 */
const M=__dirname+'/../docs/walk/m',fs=require('fs'),L=require('./logic.js'),대조=require('./좌표대조.js');let n=0,no=0,yes=0,bad=[];
for(const f of fs.readdirSync(M).filter(f=>f.endsWith('.json'))){const D=JSON.parse(fs.readFileSync(M+'/'+f)),W=L.route(D),C=대조(D,W);global.PL={n:f};
  for(const who_ of 'sw'){global.who=who_;for(const dir of[1,-1])for(let s=0;s<=W.L;s+=1){const m=L.tell(W,D,W.ev,s,0,5,dir,1e9,false),t=[m.big,m.sub,m.next,m.say,m.by&&m.by.say].filter(Boolean).join(' | ');if(/쪽에도? ?계단/.test(t)){n++;const x=C(s,dir,t);if(x)bad.push(`${f} ${who_} ${dir} ${s}m ${x}: ${t.slice(0,60)}`)}
    if(m.e&&m.e.k==='st')/길 옆/.test(m.big)?no++:yes++}}}
const r=no/(no+yes);console.log('좌우를 말한 자리',n,'틀림',bad.length,`길 옆 계단 카드 중 쪽을 못 밝힌 비율 ${(r*100).toFixed(0)}%`);bad.filter((_,i)=>i%Math.ceil(bad.length/20)===0).forEach(x=>console.log(x));process.exitCode=bad.length||r>.45||n<800?1:0;
