/* FailureAtlas Data Studio: discovery-only subgroup search and frozen holdout audit. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.FAData=api;})(globalThis,function(){'use strict';
const LIMIT=1000000,MAX_ROWS=10000,MAX_COLS=32,NUMBER=/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;
const numeric=s=>typeof s==='string'&&NUMBER.test(s.trim())&&Number.isFinite(Number(s))&&Math.abs(Number(s))<=1e9?Number(s):null;
function parse(text,delimiter=','){
 if(typeof text!=='string'||text.length>LIMIT||![',','\t'].includes(delimiter))throw Error('Dataset limit: 1 million characters; CSV/TSV only');
 text=text.replace(/^\uFEFF/,'');const records=[];let row=[],field='',quoted=false,closed=false;
 const push=()=>{row.push(field);field='';closed=false;if(row.length>MAX_COLS)throw Error('Maximum 32 columns');};
 const end=()=>{push();if(row.some(x=>x!==''))records.push(row);row=[];if(records.length>MAX_ROWS+1)throw Error('Maximum 10,000 data rows');};
 for(let i=0;i<text.length;i++){const c=text[i];if(quoted){if(c==='"'){if(text[i+1]==='"'){field+='"';i++;}else{quoted=false;closed=true;}}else field+=c;continue;}
 if(c===delimiter){push();continue;}if(c==='\r'||c==='\n'){if(c==='\r'&&text[i+1]==='\n')i++;end();continue;}if(closed)throw Error('Unexpected text after closing quote');if(c==='"'){if(field!=='')throw Error('Unexpected quote');quoted=true;}else field+=c;
 }if(quoted)throw Error('Unclosed quoted field');if(field!==''||row.length||closed)end();
 if(records.length<2)throw Error('Header and data rows required');const headers=records.shift().map(s=>s.trim());if(headers.length<2||headers.some(h=>!h||h.length>100)||new Set(headers).size!==headers.length)throw Error('Unique nonempty headers required');if(records.some(r=>r.length!==headers.length))throw Error('Inconsistent column count');return {headers,rows:records};
}
function config(c,headers){if(!c||!headers.includes(c.truth)||!headers.includes(c.prediction)||c.truth===c.prediction||!Array.isArray(c.features)||!c.features.length||c.features.length>12||new Set(c.features).size!==c.features.length||c.features.some(f=>!headers.includes(f)||[c.truth,c.prediction,c.split].includes(f))||!(c.split===null||headers.includes(c.split)&&![c.truth,c.prediction].includes(c.split))||!Number.isInteger(c.seed)||c.seed<0||c.seed>4294967295||!Number.isInteger(c.minSupport)||c.minSupport<2||c.minSupport>5000||!Number.isFinite(c.penalty)||c.penalty<0||c.penalty>1||![1,2].includes(c.depth))throw Error('Invalid columns or search settings');return {truth:c.truth,prediction:c.prediction,features:c.features.slice(),split:c.split,seed:c.seed,minSupport:c.minSupport,penalty:c.penalty,depth:c.depth};}
function prepare(table,settings){const c=config(settings,table.headers),h=table.headers,ti=h.indexOf(c.truth),pi=h.indexOf(c.prediction),si=h.indexOf(c.split),rows=[];let excluded=0;
 for(let i=0;i<table.rows.length;i++){const raw=table.rows[i],t=numeric(raw[ti]),p=numeric(raw[pi]);if(t===null||p===null){excluded++;continue;}const part=si<0?null:raw[si].trim().toLowerCase();if(si>=0&&!['discovery','validation'].includes(part))throw Error('Split column must contain discovery or validation for every eligible row');rows.push({id:i+1,raw,t,p,e:p-t,loss:Math.abs(p-t),part});}
 if(si<0){let state=c.seed>>>0,idx=rows.map((_,i)=>i);for(let i=idx.length-1;i>0;i--){state=(Math.imul(state,1664525)+1013904223)>>>0;const j=state%(i+1);[idx[i],idx[j]]=[idx[j],idx[i]];}const k=Math.floor(rows.length*.6);idx.forEach((v,i)=>rows[v].part=i<k?'discovery':'validation');}
 const discovery=rows.filter(r=>r.part==='discovery'),validation=rows.filter(r=>r.part==='validation');if(discovery.length<2*c.minSupport||!validation.length)throw Error('Need discovery >= 2 × minimum support and a nonempty validation partition');return {c,rows,discovery,validation,excluded};
}
function metrics(rows){if(!rows.length)return {n:0,mae:null,rmse:null,bias:null,medianAE:null};let sum=0,sq=0,bias=0;for(const r of rows){sum+=r.loss;sq+=r.e*r.e;bias+=r.e;}const a=rows.map(r=>r.loss).sort((a,b)=>a-b),m=Math.floor(a.length/2);return {n:rows.length,mae:sum/rows.length,rmse:Math.sqrt(sq/rows.length),bias:bias/rows.length,medianAE:a.length%2?a[m]:(a[m-1]+a[m])/2};}
function match(row,rule,headers){return rule.every(a=>{const x=row.raw[headers.indexOf(a.field)];if(a.op==='eq')return x.trim()!==''&&x===a.value;const v=numeric(x);return v!==null&&(a.op==='le'?v<=a.value:v>a.value);});}
function groupStats(rows,rule,headers){let n=0,sum=0,other=0;for(const r of rows){if(match(r,rule,headers)){n++;sum+=r.loss;}else other+=r.loss;}const rest=rows.length-n;const mae=n?sum/n:null,complementMAE=rest?other/rest:null;return {n,rest,coverage:rows.length?n/rows.length:0,mae,complementMAE,excess:n&&rest?mae-complementMAE:null};}
function ruleKey(rule){return JSON.stringify(rule);}
function atomic(rows,c,headers){const out=[];for(const field of c.features){const i=headers.indexOf(field),values=rows.map(r=>r.raw[i]).filter(x=>x.trim()!=='');if(!values.length)continue;const nums=values.map(numeric);if(nums.every(x=>x!==null)){nums.sort((a,b)=>a-b);for(const v of [...new Set([.2,.4,.6,.8].map(q=>nums[Math.floor(q*(nums.length-1))]))])for(const op of ['le','gt'])out.push([{field,op,value:v}]);}else{const counts=new Map();for(const v of values){counts.set(v,(counts.get(v)||0)+1);}for(const [v] of [...counts].filter(([v,n])=>n>=c.minSupport).sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:a[0]>b[0]?1:0)).slice(0,8))out.push([{field,op:'eq',value:v}]);}}return out;}
function analyze(text,delimiter,settings){const table=parse(text,delimiter),{c,rows,discovery,validation,excluded}=prepare(table,settings),base=metrics(discovery),ranked=[];let tested=0;
 const evaluate=rule=>{tested++;const s=groupStats(discovery,rule,table.headers);if(s.n<c.minSupport||s.rest<c.minSupport||s.excess<=0)return null;return {rule,discovery:s,score:s.excess*Math.sqrt(s.coverage)-c.penalty*base.mae*(rule.length-1)};};
 const order=(a,b)=>b.score-a.score||a.rule.length-b.rule.length||(ruleKey(a.rule)<ruleKey(b.rule)?-1:ruleKey(a.rule)>ruleKey(b.rule)?1:0);
 const singles=atomic(discovery,c,table.headers).map(evaluate).filter(Boolean).sort(order);ranked.push(...singles);
 if(c.depth===2){const beam=singles.slice(0,16);for(let i=0;i<beam.length;i++)for(let j=i+1;j<beam.length;j++){const a=beam[i].rule[0],b=beam[j].rule[0];if(a.field===b.field)continue;const rule=[a,b].sort((a,b)=>a.field<b.field?-1:1),r=evaluate(rule);if(r)ranked.push(r);}}
 // No validation outcome or support enters candidate generation, ranking or top-10 selection.
 const chosen=ranked.sort(order).filter(r=>r.score>0).slice(0,10).map(r=>{const v=groupStats(validation,r.rule,table.headers);return {...r,validation:v,status:v.n<c.minSupport||v.rest<c.minSupport?'insufficient':v.excess>0?'positive':'not-positive'};});
 return {schema:'fa-data-result-1',config:c,headers:table.headers,counts:{total:table.rows.length,eligible:rows.length,excluded,discovery:discovery.length,validation:validation.length},metrics:{discovery:base,validation:metrics(validation)},tested,groups:chosen};
}
function report(text,delimiter,settings){return {schema:'fa-data-report-1',delimiter,text,result:analyze(text,delimiter,settings)};}
function verify(r){if(!r||r.schema!=='fa-data-report-1'||!r.result)throw Error('Invalid data report');const clean=report(r.text,r.delimiter,r.result.config);if(JSON.stringify(clean.result)!==JSON.stringify(r.result))throw Error('Data report does not reproduce');return clean;}
function csvCell(v){v=String(v??'');if(/^(?:[\s\uFEFF]*[=+\-@]|[\t\r\n])/.test(v)&&numeric(v)===null)v="'"+v;return '"'+v.replace(/"/g,'""')+'"';}
function exportGroups(r){const cols=['rule','score','discovery_n','discovery_mae','discovery_excess','validation_n','validation_mae','validation_excess','validation_status'];return [cols.join(','),...r.groups.map(g=>[g.rule.map(a=>a.field+' '+({eq:'=',le:'<=',gt:'>'}[a.op])+' '+a.value).join(' AND '),g.score,g.discovery.n,g.discovery.mae,g.discovery.excess,g.validation.n,g.validation.mae,g.validation.excess,g.status].map(csvCell).join(','))].join('\n')+'\n';}
function demo(){const lines=['split,region,temperature,signal,truth,prediction'];let seed=20261214;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};for(const part of ['discovery','validation'])for(let i=0;i<240;i++){const region=['north','south','west'][Math.floor(rnd()*3)],temperature=10+Math.floor(rnd()*31),signal=Math.floor(rnd()*101),truth=30+Math.floor(rnd()*71),error=(region==='south'&&temperature>25?18:2)+Math.floor(rnd()*5)/2,sign=rnd()<.5?1:-1;lines.push([part,region,temperature,signal,truth,truth+sign*error].join(','));}return lines.join('\n')+'\n';}
function exportRows(table,rows){return [['row_id',...table.headers,'absolute_error'].map(csvCell).join(','),...rows.map(r=>[r.id,...r.raw,r.loss].map(csvCell).join(','))].join('\n')+'\n';}

/* Paired observations: one row per stable sample ID, common truth, no imputation. */
const transitions=['stable-correct','repaired','introduced','persistent'];
function pairedAudit(text,delimiter,c){
 const {headers,rows}=parse(text,delimiter);
 const fields=[c?.id,c?.truth,c?.baseline,c?.candidate,...(c?.group?[c.group]:[])];
 if(!c||fields.some(f=>!headers.includes(f))||new Set(fields).size!==fields.length||!['classification','regression'].includes(c.mode)||!Number.isFinite(c.tolerance)||c.tolerance<0||c.tolerance>1e9||c.mode==='classification'&&c.tolerance!==0)throw Error('Invalid paired audit configuration');
 const config={id:c.id,truth:c.truth,baseline:c.baseline,candidate:c.candidate,group:c.group||null,mode:c.mode,tolerance:c.tolerance};
 const [ii,ti,bi,ci,gi]=fields.map(f=>headers.indexOf(f)),seen=new Set(),samples=[],excluded=[];
 const empty=x=>x.trim()==='';
 for(const [index,r] of rows.entries()){
  const id=r[ii];if(empty(id)||id.length>200||seen.has(id))throw Error('Missing, oversized or duplicate sample ID at row '+(index+1));seen.add(id);
  const raw=[r[ti],r[bi],r[ci]],vals=c.mode==='regression'?raw.map(numeric):raw;
  const invalid=raw.map((v,i)=>empty(v)||vals[i]===null);
  const group=gi===undefined?null:empty(r[gi])?null:r[gi];
  if(invalid.some(Boolean)){excluded.push({id,row:index+1,reason:invalid.map((v,i)=>v?['truth','baseline','candidate'][i]:null).filter(Boolean).join('+')});continue;}
  const [truth,baseline,candidate]=vals;
  const lossA=c.mode==='regression'?Math.abs(baseline-truth):Number(baseline!==truth),lossB=c.mode==='regression'?Math.abs(candidate-truth):Number(candidate!==truth);
  const a=lossA>c.tolerance,b=lossB>c.tolerance,status=a?(b?'persistent':'repaired'):(b?'introduced':'stable-correct');
  samples.push({id,row:index+1,group,truth,baseline,candidate,lossA,lossB,delta:lossB-lossA,status});
 }
 if(!samples.length)throw Error('No valid paired samples');
 function summary(list){
  const counts=Object.fromEntries(transitions.map(k=>[k,0]));let a=0,b=0;
  for(const s of list){counts[s.status]++;a+=s.lossA;b+=s.lossB;}
  const n=list.length,baseErrors=counts.repaired+counts.persistent,candidateErrors=counts.introduced+counts.persistent;
  return {n,counts,baseErrors,candidateErrors,baseRate:baseErrors/n,candidateRate:candidateErrors/n,deltaRate:(candidateErrors-baseErrors)/n,lossA:a/n,lossB:b/n,deltaLoss:(b-a)/n};
 }
 const map=new Map();if(config.group)for(const s of samples){if(!map.has(s.group))map.set(s.group,[]);map.get(s.group).push(s);}
 const groups=[...map].map(([group,list])=>({group,...summary(list)})).sort((a,b)=>b.n-a.n||String(a.group).localeCompare(String(b.group),'en'));
 return {schema:'fa-paired-result-1',config,total:rows.length,eligible:samples.length,excluded,summary:summary(samples),groups,samples};
}
function pairedReport(text,delimiter,config){return {schema:'fa-paired-report-1',text,delimiter,result:pairedAudit(text,delimiter,config)};}
function verifyPaired(r){if(r?.schema!=='fa-paired-report-1')throw Error('Invalid paired report');const clean=pairedReport(r.text,r.delimiter,r.result?.config);if(JSON.stringify(clean.result)!==JSON.stringify(r.result))throw Error('Paired report does not reproduce');return clean;}
function exportPaired(r){return [['sample_id','source_row','group','truth','baseline','candidate','baseline_loss','candidate_loss','delta_loss','transition'].map(csvCell).join(','),...r.samples.map(s=>[s.id,s.row,s.group,s.truth,s.baseline,s.candidate,s.lossA,s.lossB,s.delta,s.status].map(csvCell).join(','))].join('\n')+'\n';}

/* Aggregate sufficient statistics on pre-defined, disjoint strata. No extrapolation. */
function shiftAudit(text,delimiter,c){
 const {headers,rows}=parse(text,delimiter),fields=[c?.stratum,c?.nA,c?.errorsA,c?.nB,c?.errorsB];
 if(!c||fields.some(f=>!headers.includes(f))||new Set(fields).size!==5||!Number.isInteger(c.minSupport)||c.minSupport<1||c.minSupport>1000000||!Number.isFinite(c.minCoverage)||c.minCoverage<0||c.minCoverage>1)throw Error('Invalid shift audit configuration');
 const config={stratum:c.stratum,nA:c.nA,errorsA:c.errorsA,nB:c.nB,errorsB:c.errorsB,minSupport:c.minSupport,minCoverage:c.minCoverage};
 const ix=fields.map(f=>headers.indexOf(f)),seen=new Set(),strata=[];
 let NA=0,NB=0,EA=0,EB=0,SA=0,SB=0,FA=0,FB=0;
 for(const [i,row] of rows.entries()){
  const [id,...v]=ix.map(j=>row[j]),[nA,eA,nB,eB]=v.map(numeric);
  if(!id.trim()||id.length>200||seen.has(id))throw Error('Missing, oversized or duplicate stratum at row '+(i+1));seen.add(id);
  if(![nA,eA,nB,eB].every(x=>Number.isSafeInteger(x)&&x>=0)||eA>nA||eB>nB||nA+nB===0)throw Error('Invalid counts at row '+(i+1));
  const supported=nA>=c.minSupport&&nB>=c.minSupport;
  NA+=nA;NB+=nB;EA+=eA;EB+=eB;
  if(supported){SA+=nA;SB+=nB;FA+=eA;FB+=eB;}
  strata.push({id,row:i+1,nA,eA,nB,eB,rateA:nA?eA/nA:null,rateB:nB?eB/nB:null,supported});
 }
 if(!NA||!NB)throw Error('Both domains need observations');
 const coverageA=SA/NA,coverageB=SB/NB,fullGap=EB/NB-EA/NA;
 const eligible=SA>0&&SB>0;
 let composition=null,conditional=null,commonGap=null,supportRemainder=null,standardA=null,standardB=null,residual=null,alternatives=null;
 if(eligible){
  composition=0;conditional=0;standardA=0;standardB=0;let fixedA=0,fixedB=0,equal=0;
  const count=strata.filter(s=>s.supported).length;
  for(const s of strata){
   if(!s.supported)continue;
   const p=s.nA/SA,q=s.nB/SB,d=s.rateB-s.rateA,w=(p+q)/2;
   Object.assign(s,{p,q,w,composition:(q-p)*(s.rateA+s.rateB)/2,conditional:w*d});
   composition+=s.composition;conditional+=s.conditional;standardA+=w*s.rateA;standardB+=w*s.rateB;fixedA+=p*d;fixedB+=q*d;equal+=d/count;
  }
  commonGap=FB/SB-FA/SA;supportRemainder=fullGap-commonGap;residual=commonGap-composition-conditional;
  alternatives={baselineWeights:fixedA,candidateWeights:fixedB,equalStrata:equal,symmetricWeights:conditional};
 }
 return {schema:'fa-shift-result-1',config,totals:{nA:NA,nB:NB,errorsA:EA,errorsB:EB,rateA:EA/NA,rateB:EB/NB},support:{nA:SA,nB:SB,coverageA,coverageB,strata:strata.filter(s=>s.supported).length,totalStrata:strata.length,gate:eligible&&coverageA>=c.minCoverage&&coverageB>=c.minCoverage?'pass':'insufficient'},fullGap,commonGap,composition,conditional,supportRemainder,standardA,standardB,residual,alternatives,strata};
}
function shiftReport(text,delimiter,config){return {schema:'fa-shift-report-1',text,delimiter,result:shiftAudit(text,delimiter,config)};}
function verifyShift(r){if(r?.schema!=='fa-shift-report-1')throw Error('Invalid shift report');const clean=shiftReport(r.text,r.delimiter,r.result?.config);if(JSON.stringify(clean.result)!==JSON.stringify(r.result))throw Error('Shift report does not reproduce');return clean;}
function exportShift(r){const keys=['id','row','nA','eA','nB','eB','rateA','rateB','supported','p','q','w','composition','conditional'];return [keys.join(','),...r.strata.map(s=>keys.map(k=>csvCell(s[k])).join(','))].join('\n')+'\n';}

/* Fixed-support deletion diagnostic. Existing v1 shift reports remain unchanged. */
function shiftSensitivity(report){
 const source=verifyShift(report),r=source.result,s=r.strata.filter(x=>x.supported);
 const baseline={commonGap:r.commonGap,composition:r.composition,conditional:r.conditional,gate:r.support.gate};
 const keys=['commonGap','composition','conditional'],cases=[],sign=x=>Math.abs(x)<=1e-12?0:Math.sign(x);
 const sumA=s.reduce((n,x)=>n+x.eA,0),sumB=s.reduce((n,x)=>n+x.eB,0);
 const weightedA=s.reduce((n,x)=>n+x.nA*(x.rateB-x.rateA),0),weightedB=s.reduce((n,x)=>n+x.nB*(x.rateB-x.rateA),0);
 for(const x of s){
  const nA=r.support.nA-x.nA,nB=r.support.nB-x.nB,coverageA=nA/r.totals.nA,coverageB=nB/r.totals.nB;
  const valid=nA>0&&nB>0,gate=valid&&coverageA>=r.config.minCoverage&&coverageB>=r.config.minCoverage?'pass':'insufficient';
  let commonGap=null,conditional=null,composition=null,deltaConditional=null,signChanged=null;
  if(valid){
   commonGap=(sumB-x.eB)/nB-(sumA-x.eA)/nA;
   const d=x.rateB-x.rateA;
   conditional=((weightedA-x.nA*d)/nA+(weightedB-x.nB*d)/nB)/2;
   composition=commonGap-conditional;deltaConditional=conditional-r.conditional;signChanged=sign(conditional)!==sign(r.conditional);
  }
  cases.push({omitted:x.id,nA,nB,coverageA,coverageB,gate,commonGap,composition,conditional,deltaConditional,signChanged});
 }
 const summarize=list=>Object.fromEntries(keys.map(k=>{let min=Infinity,max=-Infinity,minOmitted=null,maxOmitted=null;for(const x of list){if(x[k]===null)continue;if(x[k]<min){min=x[k];minOmitted=x.omitted;}if(x[k]>max){max=x[k];maxOmitted=x.omitted;}}return [k,min===Infinity?null:{min,max,minOmitted,maxOmitted}];}));
 const estimable=cases.filter(x=>x.conditional!==null),passing=estimable.filter(x=>x.gate==='pass');
 return {schema:'fa-shift-sensitivity-1',method:'leave-one-supported-stratum-out',source,baseline,counts:{supported:s.length,estimable:estimable.length,passing:passing.length,signChanged:estimable.filter(x=>x.signChanged).length,passingSignChanged:passing.filter(x=>x.signChanged).length},ranges:summarize(estimable),passingRanges:summarize(passing),cases};
}
function exportShiftSensitivity(r){const keys=['omitted','nA','nB','coverageA','coverageB','gate','commonGap','composition','conditional','deltaConditional','signChanged'];return [keys.join(','),...r.cases.map(s=>keys.map(k=>csvCell(s[k])).join(','))].join('\n')+'\n';}
return {shiftSensitivity,exportShiftSensitivity,shiftAudit,shiftReport,verifyShift,exportShift,pairedAudit,pairedReport,verifyPaired,exportPaired,LIMIT,numeric,parse,prepare,metrics,match,groupStats,analyze,report,verify,exportGroups,exportRows,demo};});
