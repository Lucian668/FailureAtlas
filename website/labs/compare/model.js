'use strict';
const Compare = (()=>{
  const methods=['euler','midpoint','rk4','implicit'],grid=64;
  function point(i,n){
    if(!Number.isInteger(i)||!Number.isInteger(n)||i<1||i>64||n<1||n>64)throw Error('i,n in [1,64]');
    const d=2*n,ratios=[[d-i,d],[2*d*d-2*i*d+i*i,2*d*d],[24*d**4-24*i*d**3+12*i*i*d*d-4*i**3*d+i**4,24*d**4],[d,d+i]],truth=Math.exp(-i/2);
    return Object.fromEntries(methods.map((m,j)=>{const [a,b]=ratios[j],q=a/b,value=q**n;return [m,{stable:Math.abs(a)<b,error:Math.abs(value-truth),q,value,rhs:n*[1,2,4,0][j],solves:m==='implicit'?n:0}]}));
  }
  function compare(a='euler',b='rk4',tolerance=.01,solveCost=4){
    if(!methods.includes(a)||!methods.includes(b)||a===b||!Number.isFinite(tolerance)||tolerance<=0||tolerance>1||!Number.isInteger(solveCost)||solveCost<1||solveCost>16)throw Error('Invalid benchmark parameters');
    const counts={both:0,onlyA:0,onlyB:0,neither:0},summary=Object.fromEntries(methods.map(m=>[m,{stable:0,reliable:0,cost:0}])),cells=[];
    for(let i=1;i<=grid;i++)for(let n=1;n<=grid;n++){
      const p=point(i,n),good=Object.fromEntries(methods.map(m=>[m,p[m].stable&&p[m].error<=tolerance]));
      const key=good[a]?(good[b]?'both':'onlyA'):(good[b]?'onlyB':'neither');counts[key]++;cells.push(key);
      for(const m of methods){const r=p[m],s=summary[m];s.stable+=Number(r.stable);s.reliable+=Number(good[m]);s.cost+=r.rhs+solveCost*r.solves;}
    }
    const frontier=methods.filter(m=>!methods.some(k=>summary[k].reliable>=summary[m].reliable&&summary[k].cost<=summary[m].cost&&(summary[k].reliable>summary[m].reliable||summary[k].cost<summary[m].cost)));
    return {schema:'fa-compare-1',a,b,tolerance,solveCost,grid,counts,summary,cells,frontier};
  }
  return {methods,grid,point,compare};
})();
if(typeof module!=='undefined')module.exports=Compare;
