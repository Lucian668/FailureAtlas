'use strict';
const HighDim=(()=>{
 function explore(model,dimension,depth,budget){
  if(!['sphere','plane'].includes(model)||![dimension,depth,budget].every(Number.isInteger)||dimension<2||dimension>8||depth<1||depth>6||budget<1||budget>4097)throw Error('Invalid high-dimensional settings');
  const n=2**depth,denominator=n**dimension,areas={reliable:0,failure:0,unknown:0},queue=[];let evaluations=0,head=0;
  function evaluate(lo,hi,volume){evaluations++;const bound=z=>model==='sphere'?4*z.reduce((s,x)=>s+x*x,0)-dimension*n*n:2*z.reduce((s,x)=>s+x,0)-dimension*n;const a=bound(lo),b=bound(hi);if(b<0)areas.reliable+=volume;else if(a>0)areas.failure+=volume;else{areas.unknown+=volume;if(hi.some((v,i)=>v-lo[i]>1))queue.push([lo,hi,volume]);}}
  evaluate(Array(dimension).fill(0),Array(dimension).fill(n),denominator);
  while(head<queue.length&&evaluations+2<=budget){const [lo,hi,volume]=queue[head++];let axis=0;for(let i=1;i<dimension;i++)if(hi[i]-lo[i]>hi[axis]-lo[axis])axis=i;const mid=(lo[axis]+hi[axis])/2,left=hi.slice(),right=lo.slice();left[axis]=right[axis]=mid;areas.unknown-=volume;evaluate(lo,left,volume/2);evaluate(right,hi,volume/2);}
  return {evaluations,denominator,areas};
 }
 // Exact two-dimensional section at x3=...=xd=t/32. This is not a projection or a d-volume estimate.
 function slice(model,dimension,t){
  if(!['sphere','plane'].includes(model)||!Number.isInteger(dimension)||dimension<2||dimension>8||!Number.isInteger(t)||t<0||t>32)throw Error('Invalid slice parameters');
  const n=32,denominator=model==='sphere'?n*n:n;
  const bound=(x,y)=>model==='sphere'?4*(x*x+y*y+(dimension-2)*t*t)-dimension*n*n:2*(x+y+(dimension-2)*t)-dimension*n;
  const counts={reliable:0,failure:0,unknown:0},cells=[];
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
   const lo=bound(x,y),hi=bound(x+1,y+1),status=hi<0?'reliable':lo>0?'failure':'unknown';counts[status]++;cells.push({x,y,lo,hi,status});
  }
  return {n,denominator,counts,cells};
 }
 return {explore,slice};
})();
if(typeof module!=='undefined')module.exports=HighDim;
