'use strict';
// Exact, finite reference predicates. All integers are safely representable.
const FailureCounterexamples=(()=>{
 const ids={'degree-connected':'FA-GRA-0001','even-hamiltonian':'FA-GRA-0002','zero-product':'FA-MAT-0001'};
 const validClaim=c=>Object.hasOwn(ids,c),isInt=Number.isInteger;
 function evaluate(claim,obj){
   if(!validClaim(claim)||!obj||!isInt(obj.n)||obj.n<1||obj.n>(claim==='zero-product'?2:6))throw Error('Invalid object');
   const n=obj.n;let premise,conclusion,facts;
   if(claim==='zero-product'){
     const {a,b}=obj;if(![a,b].every(v=>Array.isArray(v)&&v.length===n*n&&v.every(x=>isInt(x)&&x>=-1&&x<=1)))throw Error('Invalid matrix');
     const mul=(a,b)=>Array.from({length:n*n},(_,j)=>Array.from({length:n},(_,k)=>a[Math.floor(j/n)*n+k]*b[k*n+j%n]).reduce((s,v)=>s+v,0));
     facts={ab:mul(a,b),ba:mul(b,a)};premise=facts.ab.every(v=>v===0);conclusion=facts.ba.every(v=>v===0);
   }else{
     const e=obj.edges;if(!Array.isArray(e)||e.some(v=>!Array.isArray(v)||v.length!==2||!v.every(isInt)||v[0]<0||v[0]>=v[1]||v[1]>=n)||new Set(e.map(v=>v.join(','))).size!==e.length)throw Error('Invalid graph');
     const adj=Array.from({length:n},()=>[]);for(const [a,b] of e){adj[a].push(b);adj[b].push(a)}
     const seen=new Set([0]),todo=[0];while(todo.length)for(const b of adj[todo.pop()])if(!seen.has(b)){seen.add(b);todo.push(b)}
     const cycle=(v,mask,count)=>count===n?adj[v].includes(0):adj[v].some(w=>!(mask&(1<<w))&&cycle(w,mask|(1<<w),count+1));
     facts={degrees:adj.map(a=>a.length),connected:seen.size===n,hamiltonian:n>=3&&cycle(0,1,1)};
     premise=claim==='degree-connected'?Math.min(...facts.degrees)>=2:n>=3&&facts.connected&&facts.degrees.every(d=>d%2===0);
     conclusion=claim==='degree-connected'?facts.connected:facts.hamiltonian;
   }
   return {premise,conclusion,counterexample:premise&&!conclusion,facts};
 }
 const cache=new Map();
 function codes(base,len,dense){const key=[base,len,dense].join(',');if(!cache.has(key)){const buckets=Array.from({length:len+1},()=>[]);for(let code=0;code<base**len;code++){let x=code,w=0;while(x){if(x%base)w++;x=Math.floor(x/base)}buckets[w].push(code)}cache.set(key,(dense?buckets.reverse():buckets).flat());}return cache.get(key)}
 function* candidates(claim,max_n,dense){for(let n=1;n<=max_n;n++){
   if(claim==='zero-product'){for(let code of codes(3,2*n*n,dense)){const digits=Array.from({length:2*n*n},()=>{const v=[0,-1,1][code%3];code=Math.floor(code/3);return v});yield {n,a:digits.slice(0,n*n),b:digits.slice(n*n)}}}
   else {const pairs=[];for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)pairs.push([i,j]);for(const mask of codes(2,pairs.length,dense))yield {n,edges:pairs.filter((_,i)=>mask&(1<<i))}}
 }}
 function* reductions(obj){const {n,edges}=obj;if(edges){if(n>1)for(let v=0;v<n;v++)yield {n:n-1,edges:edges.filter(e=>!e.includes(v)).map(e=>e.map(a=>a-(a>v)))};for(let i=0;i<edges.length;i++)yield {n,edges:edges.filter((_,j)=>i!==j)}}else {const pos=[];for(const k of ['a','b'])for(let i=0;i<obj[k].length;i++)if(obj[k][i])pos.push([k,i]);const zero=xs=>{const a={n,a:obj.a.slice(),b:obj.b.slice()};for(const [k,i] of xs)a[k][i]=0;return a};for(const x of pos)yield zero([x]);for(let i=0;i<pos.length;i++)for(let j=i+1;j<pos.length;j++)yield zero([pos[i],pos[j]])}}
 function complexity(obj){return [obj.n,obj.edges?obj.edges.length:[...obj.a,...obj.b].filter(v=>v!==0).length]}
 function search(claim,max_n,budget=40000,mode='minimum'){
   if(!validClaim(claim)||!isInt(max_n)||max_n<1||max_n>(claim==='zero-product'?2:6)||!isInt(budget)||budget<1||budget>40000||!['minimum','shrink'].includes(mode))throw Error('Invalid search parameters');
   const domain_size=Array.from({length:max_n},(_,i)=>i+1).reduce((s,n)=>s+(claim==='zero-product'?3**(2*n*n):2**(n*(n-1)/2)),0);
   const r={schema_version:'1.0.0',experiment:ids[claim],claim,max_n,budget,mode,domain_size,searched:0,shrink_trials:0,status:'exhausted',minimal:false,locally_irreducible:false,witness:null,verification:null,trace:[]};
   for(const obj of candidates(claim,max_n,mode==='shrink')){if(r.searched>=budget){r.status='budget';break}r.searched++;const proof=evaluate(claim,obj);if(proof.counterexample){Object.assign(r,{status:'found',witness:obj,verification:proof,minimal:mode==='minimum',trace:[obj]});break}}
   if(r.witness&&mode==='shrink')while(true){let changed=false;for(const smaller of reductions(r.witness)){if(r.searched+r.shrink_trials>=budget)return r;r.shrink_trials++;const proof=evaluate(claim,smaller);if(proof.counterexample){Object.assign(r,{witness:smaller,verification:proof});r.trace.push(smaller);changed=true;break}}if(!changed){r.locally_irreducible=true;break}}
   return r;
 }
 return {evaluate,search,complexity};
})();
if(typeof module!=='undefined')module.exports=FailureCounterexamples;
