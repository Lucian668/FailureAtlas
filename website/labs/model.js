'use strict';
// Deterministic, dependency-free numerical kernels; also importable in Node.
const FailureLabs = (() => {
  const roots = [[1,0],[-.5,Math.sqrt(3)/2],[-.5,-Math.sqrt(3)/2]];
  function newton(x,y,limit=60,tol=1e-7) {
    for(let k=0;k<=limit;k++) {
      for(let j=0;j<3;j++) if(Math.hypot(x-roots[j][0],y-roots[j][1])<=tol) return {root:j,steps:k};
      if(k===limit || !Number.isFinite(x+y)) break;
      // z_next = (2z + 1/z^2)/3, evaluated with real arithmetic.
      const a=x*x-y*y,b=2*x*y,d=a*a+b*b;
      if(!Number.isFinite(d)||d<1e-28) break;
      x=(2*x+a/d)/3; y=(2*y-b/d)/3;
    }
    return {root:-1,steps:limit};
  }
  function logistic(r,x0,burn=300,count=120) {
    if(!Number.isFinite(r)||r<0||r>4||!Number.isFinite(x0)||x0<0||x0>1||!Number.isInteger(burn)||burn<0||!Number.isInteger(count)||count<1) throw Error('Invalid logistic parameters');
    let x=x0,sum=0,zero=false; const samples=[];
    for(let i=0;i<burn;i++) x=r*x*(1-x);
    for(let i=0;i<count;i++) {const d=Math.abs(r*(1-2*x)); if(d===0) zero=true; else sum+=Math.log(d); x=r*x*(1-x); samples.push(x);}
    return {samples,lyapunov:zero?-Infinity:sum/count};
  }
  function coins(denominations,max=1000) {
    if(!Number.isInteger(max)||max<1||max>10000||!denominations.length||denominations.length>50||!denominations.every(c=>Number.isSafeInteger(c)&&c>0)||!denominations.includes(1)) throw Error('Use 1–50 positive integer denominations including 1; bound 1–10000.');
    const cs=[...new Set(denominations)].sort((a,b)=>b-a),dp=[0],prev=[0];
    for(let n=1;n<=max;n++) {
      dp[n]=Infinity;
      for(const c of cs) if(c<=n&&dp[n-c]+1<dp[n]) {dp[n]=dp[n-c]+1;prev[n]=c;}
      let rem=n,g=0; const greedy=[];
      for(const c of cs){const q=Math.floor(rem/c);rem-=q*c;g+=q;if(q)greedy.push([c,q]);}
      if(g>dp[n]) {const optimal={};for(let v=n;v>0;v-=prev[v])optimal[prev[v]]=(optimal[prev[v]]||0)+1;return {amount:n,checked:n,greedy,optimal:Object.entries(optimal).map(([c,q])=>[Number(c),q]),greedyCount:g,optimalCount:dp[n]};}
    }
    return {amount:null,checked:max};
  }
  return {newton,logistic,coins};
})();
if(typeof module!=='undefined') module.exports=FailureLabs;
