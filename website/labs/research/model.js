'use strict';
// Approved templates only. Proposal strings are data, never executable code.
const ResearchAtlas=(()=>{
 const B=typeof module==='undefined'?BoundaryAtlas:require('../../boundaries/model.js');
 const H=typeof module==='undefined'?HighDim:require('./highdim.js');
 const C=typeof module==='undefined'?FailureCounterexamples:require('../counterexamples/model.js');
 const M=typeof module==='undefined'?Compare:require('../compare/model.js');
 const schema='fa-research-proposal-1', defaults={
  'highdim-budget':{settings:{model:'sphere',dimension:4,depth:5},values:[65,257,1025,4097]},
  'boundary-budget':{settings:{model:'euler',depth:8},values:[65,257,1025,4097]},
  'counterexample-budget':{settings:{claim:'degree-connected',max_n:6,mode:'minimum'},values:[100,1000,4000,10000]},
  'comparison-tolerance':{settings:{a:'euler',b:'rk4',solve_cost:4},values:[1000,10000,50000,100000]}};
 const int=(x,l,h)=>Number.isInteger(x)&&x>=l&&x<=h;
 const keys=(x,k)=>x!==null&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).sort().join('|')===k.slice().sort().join('|')&&Object.keys(x).length===k.length&&k.every(v=>Object.hasOwn(x,v));
 const clone=x=>JSON.parse(JSON.stringify(x));
 function proposal(t){if(!Object.hasOwn(defaults,t))throw Error('Unknown template');return {schema,template:t,...clone(defaults[t])};}
 function validate(p){
  if(!keys(p,['schema','template','settings','values'])||p.schema!==schema||typeof p.template!=='string'||!Object.hasOwn(defaults,p.template))throw Error('Invalid proposal');
  const {template:t,settings:s,values:v}=p;
  if(!keys(s,Object.keys(defaults[t].settings))||!Array.isArray(v)||v.length<2||v.length>5||!v.every((x,i)=>int(x,1,1000000)&&(i===0||v[i-1]<x)))throw Error('Invalid settings or sweep');
  const ok=t==='highdim-budget'?['sphere','plane'].includes(s.model)&&int(s.dimension,2,8)&&int(s.depth,1,6)&&v.at(-1)<=4097:t==='boundary-budget'?['euler','disk'].includes(s.model)&&int(s.depth,0,10)&&v.at(-1)<=4097:t==='counterexample-budget'?['degree-connected','even-hamiltonian','zero-product'].includes(s.claim)&&int(s.max_n,1,s.claim==='zero-product'?2:6)&&['minimum','shrink'].includes(s.mode)&&v.at(-1)<=10000:M.methods.includes(s.a)&&M.methods.includes(s.b)&&s.a!==s.b&&int(s.solve_cost,1,16);
  if(!ok)throw Error('Settings outside approved range');return p;
 }
 const check=(id,passed)=>({id,passed:!!passed}), nd=xs=>xs.every((x,i)=>i===0||xs[i-1]<=x);
 function run(p){p=clone(validate(p));const {template:t,settings:s,values:v}=p;let runs,checks,scope;
  if(t==='highdim-budget'){
   runs=v.map(value=>({value,...H.explore(s.model,s.dimension,s.depth,value)}));
   checks=[check('budget',runs.every(r=>r.evaluations<=r.value)),check('partition',runs.every(r=>Object.values(r.areas).reduce((a,b)=>a+b,0)===r.denominator)),check('nested-certification',['reliable','failure'].every(k=>nd(runs.map(r=>r.areas[k]))))];scope='exact-dyadic-highdim-polynomials';
  }else if(t==='boundary-budget'){
   runs=v.map(value=>{const r=B.explore(s.model,s.depth,value);return {value,evaluations:r.evaluations,denominator:r.n**2,areas:r.areas}});
   checks=[check('budget',runs.every(r=>r.evaluations<=r.value)),check('partition',runs.every(r=>Object.values(r.areas).reduce((a,b)=>a+b,0)===r.denominator)),check('nested-certification',['reliable','failure'].every(k=>nd(runs.map(r=>r.areas[k]))))];scope='exact-registered-models';
  }else if(t==='counterexample-budget'){
   runs=v.map(value=>({value,evidence:C.search(s.claim,s.max_n,value,s.mode)}));
   checks=[check('budget',runs.every(r=>r.evidence.searched+r.evidence.shrink_trials<=r.value)),check('witness',runs.every(r=>!r.evidence.witness||C.evaluate(s.claim,r.evidence.witness).counterexample)),check('persistent-discovery',nd(runs.map(r=>Number(!!r.evidence.witness)))),check('minimum-consistency',s.mode!=='minimum'||new Set(runs.filter(r=>r.evidence.witness).map(r=>JSON.stringify(r.evidence.witness))).size<=1)];scope='finite-registered-objects';
  }else{
   runs=v.map(value=>{const r=M.compare(s.a,s.b,value/1000000,s.solve_cost);return {value,counts:r.counts,summary:r.summary,frontier:r.frontier}});
   checks=[check('partition',runs.every(r=>Object.values(r.counts).reduce((a,b)=>a+b,0)===M.grid**2)),check('nested-coverage',M.methods.every(m=>nd(runs.map(r=>r.summary[m].reliable)))),check('fixed-cost-stability',M.methods.every(m=>new Set(runs.map(r=>JSON.stringify([r.summary[m].cost,r.summary[m].stable]))).size===1))];scope='sampled-scalar-ode-grid';
  }
  return {schema:'fa-research-report-1',proposal:p,scope,runs,checks,status:checks.every(c=>c.passed)?'awaiting-human-review':'check-failed'};
 }
 return {proposal,validate,run};
})();
if(typeof module!=='undefined')module.exports=ResearchAtlas;
