/* 시험용. 말한 왼쪽·오른쪽이 지도 좌표와 맞는지 따로 잰다. logic.js의 좌우 계산(lr, sd)은 쓰지 않는다 */
function 좌표대조(D,W){const pts=(D.s||[]).map(l=>{const o=[];for(let i=2;i<l.length;i+=2){const a=[l[i-2]/2,l[i-1]/2],b=[l[i]/2,l[i+1]/2],k=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])));for(let j=0;j<=k;j++)o.push([a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k])}return o}).filter(P=>P.filter(c=>{for(let q=0;q<=W.L;q+=1){const p=W.at(q);if(Math.hypot(c[0]-p[0],c[1]-p[1])<2)return 1}}).length<P.length*.7);/* 길에 든 계단은 뺀다 */
  const see=(q,dir,c)=>{const p=W.at(q),a=W.at(q-3*dir),e=W.at(q+3*dir),h=Math.hypot(e[0]-a[0],e[1]-a[1])||1;return[Math.hypot(c[0]-p[0],c[1]-p[1]),((e[0]-a[0])*(c[1]-p[1])-(e[1]-a[1])*(c[0]-p[0]))/h]};
  /* s에서 dir 쪽으로 걸으며 t라고 말했다. 틀렸으면 까닭을 돌려준다 */
  return(s,dir,t,slack=0)=>{for(const[re,sg]of[[/왼쪽에도? ?계단|왼쪽으로 벗어나면/,1],[/오른쪽에도? ?계단|오른쪽으로 벗어나면/,-1]]){if(!re.test(t))continue;
    /* 앞으로 갈 길에서 10m 안에 드는 계단 하나는, 가장 가까워지는 자리에서 그쪽이어야 한다 */
    if(!pts.some(P=>{let b=[1e9];for(let q=Math.max(0,Math.min(W.L,s-slack*dir));q>=0&&q<=W.L&&Math.abs(q-s)<=150;q+=dir)for(const c of P){const v=see(q,dir,c);if(v[0]<b[0]-1e-6)b=v}return b[0]<=11&&b[1]*sg>-1.5}))return'앞에 그런 계단이 없음';
    /* 10m 안에 있는 계단은 지금 몸에서 봐도 그쪽이어야 한다 */
    const now=pts.map(P=>P.map(c=>see(s,dir,c)).sort((x,y)=>x[0]-y[0])[0]).filter(x=>x[0]<=10&&Math.abs(x[1])>1.5+slack/3);if(now.length&&now.every(x=>x[1]*sg<0))return'지금은 반대쪽'}return''}}
if(typeof module==='object')module.exports=좌표대조;
