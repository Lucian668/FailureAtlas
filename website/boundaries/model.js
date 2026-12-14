'use strict';
const BoundaryAtlas=(()=>{
  const models=['euler','disk'];
  function bounds(model,n,x,y,w){
    if(model==='euler')return [(n+8*x)*(n+8*y)-16*n*n,(n+8*(x+w))*(n+8*(y+w))-16*n*n];
    if(model==='disk'){
      const square=(a,b)=>[a<=0&&b>=0?0:Math.min(a*a,b*b),Math.max(a*a,b*b)];
      const [a,b]=square(2*x-n,2*(x+w)-n),[c,d]=square(2*y-n,2*(y+w)-n);
      return [4*(a+c)-n*n,4*(b+d)-n*n];
    }
    throw Error('Unknown model');
  }
  function explore(model='euler',depth=8,budget=1025){
    if(!models.includes(model)||!Number.isInteger(depth)||depth<0||depth>10||!Number.isInteger(budget)||budget<1||budget>200001)throw Error('Use a known model, depth 0..10, budget 1..200001');
    const n=2**depth,queue=[[0,0,n,0]],leaves=[],areas={reliable:0,failure:0,unknown:0};
    let evaluations=1;
    for(let i=0;i<queue.length;i++){
      const [x,y,w,d]=queue[i],[lo,hi]=bounds(model,n,x,y,w),state=hi<0?'reliable':lo>0?'failure':'unknown';
      if(state==='unknown'&&d<depth&&evaluations+4<=budget){
        const h=w/2;for(const dy of [0,h])for(const dx of [0,h])queue.push([x+dx,y+dy,h,d+1]);evaluations+=4;continue;
      }
      const reason=state==='unknown'?(d===depth?'depth':'budget'):'certified';
      leaves.push({x,y,w,depth:d,lo,hi,state,reason});areas[state]+=w*w;
    }
    return {model,depth,budget,n,evaluations,areas,leaves};
  }
  return {bounds,explore};
})();
if(typeof module!=='undefined')module.exports=BoundaryAtlas;
