/* Project-scoped, bounded notebook documents. Imported code is never run automatically. */
(function(root,factory){const api=factory(typeof module==='object'&&module.exports?require('./data-model.js'):root.FAData,typeof module==='object'&&module.exports?require('./science-charts.js'):root.FAScienceCharts);if(typeof module==='object'&&module.exports)module.exports=api;else root.FANotebook=api;})(globalThis,function(D,C){'use strict';
const clone=x=>JSON.parse(JSON.stringify(x));const id=x=>typeof x==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(x);const str=(x,n)=>typeof x==='string'&&x.length<=n;const kinds=['text','math','code','chart','evidence'];
function dataset(d){if(!d||d.schema!=='fa-dataset-1'||!str(d.name,160)||!d.name.trim())throw Error('Invalid dataset asset');const t=D.parse(d.text,d.delimiter);return {schema:d.schema,name:d.name,text:d.text,delimiter:d.delimiter,rows:t.rows.length,columns:t.headers.length};}
function diagnosticDataset(d){const a=dataset(d),t=D.parse(a.text,a.delimiter),i=t.headers.indexOf('split');if(i<0)return {data:a,scoped:false};const parts=t.rows.map(r=>r[i].trim().toLowerCase());if(!parts.includes('test')||!parts.includes('fit')||!parts.includes('discovery')||parts.some(p=>!['discovery','fit','test'].includes(p)))return {data:a,scoped:false};const quote=v=>'"'+String(v).replace(/"/g,'""')+'"';const rows=t.rows.filter((r,j)=>parts[j]!=='test').map(r=>r.map((v,k)=>k===i?(v.trim().toLowerCase()==='fit'?'validation':'discovery'):v));const text=[t.headers,...rows].map(r=>r.map(quote).join(a.delimiter)).join('\n')+'\n';return {data:dataset({...a,text}),scoped:true};}
function cell(c){if(!c||!id(c.id)||!kinds.includes(c.kind)||!str(c.source,65536))throw Error('Invalid notebook cell');const x={id:c.id,kind:c.kind,source:c.source};if(c.kind==='code'){if(!['javascript','typescript','python'].includes(c.language)||!Number.isInteger(c.timeout)||c.timeout<200||c.timeout>5000)throw Error('Invalid code settings');x.language=c.language;x.timeout=c.timeout;}if(['code','chart','evidence'].includes(c.kind)){if(c.asset!==null&&!id(c.asset))throw Error('Invalid asset reference');x.asset=c.asset;}if(c.kind==='chart'&&!str(c.column,100))throw Error('Invalid chart column');if(c.kind==='chart'){x.column=c.column;if(c.chartType!==undefined)Object.assign(x,C.config(c));}return x;}
function validate(n){if(!n||n.schema!=='fa-notebook-1'||!str(n.title,80)||!n.title.trim()||!Array.isArray(n.cells)||n.cells.length>24)throw Error('Invalid notebook');const cells=n.cells.map(cell);if(new Set(cells.map(c=>c.id)).size!==cells.length)throw Error('Duplicate cell ID');const observations={};if(n.observations!==undefined){if(!n.observations||typeof n.observations!=='object'||Array.isArray(n.observations))throw Error('Invalid observations');for(const [key,r] of Object.entries(n.observations)){if(!cells.some(c=>c.id===key&&c.kind==='code')||!r||!['ok','runtime','compile','timeout','output-limit','unavailable'].includes(r.status)||!str(r.stdout,65536)||!str(r.stderr,65536)||!str(r.error,2000)||!Number.isFinite(r.duration)||r.duration<0)throw Error('Invalid recorded output');observations[key]={status:r.status,stdout:r.stdout,stderr:r.stderr,error:r.error,duration:r.duration,...(r.execution==='shared-python'?{execution:r.execution}:{})};}}const out={schema:n.schema,title:n.title,cells,observations};if(JSON.stringify(out).length>300000)throw Error('Notebook size limit');return out;}
function asset(c,items){if(!c.asset)return null;const a=items.find(i=>i.id===c.asset);if(!a)throw Error('Referenced project asset is missing');if(['code','chart'].includes(c.kind)&&a.kind!=='dataset')throw Error('Expected a dataset');if(c.kind==='evidence'&&!['report','reduction','data','repair','correction','inference','study','model'].includes(a.kind))throw Error('Expected a research evidence asset');return a;}
function histogram(d,column){const t=D.parse(d.text,d.delimiter),i=t.headers.indexOf(column);if(i<0)throw Error('Select a column');const numeric=t.rows.map((r,j)=>({value:D.numeric(r[i])??NaN,row:j+1})).filter(v=>Number.isFinite(v.value)&&Math.abs(v.value)<=1e9);if(!numeric.length)throw Error('No finite numeric values');const values=numeric.map(x=>x.value),min=Math.min(...values),max=Math.max(...values),mean=values.reduce((a,b)=>a+b,0)/values.length;const count=min===max?1:Math.min(20,Math.max(5,Math.ceil(Math.sqrt(values.length)))),width=(max-min)/count;const bins=Array.from({length:count},(_,j)=>({lo:min+j*width,hi:j===count-1?max:min+(j+1)*width,rows:[]}));for(const r of numeric){const k=width?Math.min(count-1,Math.max(0,Math.floor((r.value-min)/width))):0;bins[k].rows.push(r.row);}return {n:values.length,excluded:t.rows.length-values.length,min,max,mean,bins};}
/* Observations are historical, not certificates. A code edit invalidates every
   shared observation because Python globals can be changed in arbitrary order. */
function invalidate(results,cellId,codeChanged){const next={};for(const [key,value] of Object.entries(results||{})){if(key===cellId||(codeChanged&&value.execution==='shared-python'))continue;next[key]=value;}return next;}
function audit(n,items,results=n.observations||{}){
 const entries=n.cells.map((c,index)=>{const row={index:index+1,id:c.id,kind:c.kind,asset:c.asset||null,state:'ready',reason:'',observation:null};
 try{cell(c);const a=asset(c,items);
 if(c.kind==='chart'){if(!a)throw Error('Select a dataset');if(c.chartType&&c.chartType!=='histogram')C.analyze(a.data,c);else histogram(a.data,c.column);}
 if(c.kind==='evidence'&&!a)throw Error('Select a research evidence asset');
 if(c.kind==='code'){if(!c.source.trim())throw Error('Empty code');if(a&&a.data.text.length>65536)throw Error('Code cell input limit: 65,536 characters');
 const r=results[c.id];if(!r){row.state='pending';row.reason='not-run';}else{row.state=r.status==='ok'?'observed':'failed';row.reason=r.status;row.observation={status:r.status,execution:r.execution==='shared-python'?'shared-python':'independent',verified:false};}}
 }catch(e){row.state='blocked';row.reason=String(e.message||e).slice(0,500);}return row;});
 const counts={ready:0,pending:0,observed:0,failed:0,blocked:0};for(const e of entries)counts[e.state]++;
 return {schema:'fa-notebook-audit-1',title:n.title,counts,entries,verified:false,limitations:['Recorded output is not independent replay.','Shared Python interpreter state is not saved.','Asset readiness does not establish scientific validity.']};
}

/* Freeze exact code and stdin before the first execution. No imported plan is executed. */
function runPlan(n,items,shared=false){
 const doc=validate({...n,observations:{}}),steps=[];
 for(const [index,c] of doc.cells.entries()){
  if(c.kind!=='code')continue;
  const a=asset(c,items),input=a?.data.text||'';
  if(!c.source.trim())throw Error('Cell '+(index+1)+': empty code');
  if(input.length>65536)throw Error('Cell '+(index+1)+': input exceeds 65,536 characters');
  steps.push({id:c.id,index:index+1,source:c.source,language:c.language,timeout:c.timeout,asset:c.asset,input,execution:shared&&c.language==='python'?'shared-python':'independent'});
 }
 if(!steps.length)throw Error('No code cells');
 return {schema:'fa-run-plan-1',title:doc.title,shared:!!shared,steps};
}
async function runSequence(plan,execute,signal,onStep=()=>{}){
 const entries=plan.steps.map(s=>({id:s.id,index:s.index,status:'not-run',observation:null}));
 let status='completed';
 for(const [i,s] of plan.steps.entries()){
  if(signal?.aborted){status='cancelled';break;}
  const e=entries[i];e.status='running';onStep(clone(entries));
  let r;
  try{r=await execute(s,signal);}catch(err){r={status:'runtime',error:String(err.message||err)};}
  if(signal?.aborted){e.status='cancelled';status='cancelled';onStep(clone(entries));break;}
  const allowed=['ok','runtime','compile','timeout','output-limit','unavailable'];
  const result={status:allowed.includes(r?.status)?r.status:'runtime',stdout:String(r?.stdout||'').slice(0,65536),stderr:String(r?.stderr||'').slice(0,65536),error:String(r?.error||'').slice(0,2000),duration:Number.isFinite(r?.duration)&&r.duration>=0?r.duration:0,...(s.execution==='shared-python'?{execution:s.execution}:{})};
  e.observation=result;e.status=result.status;onStep(clone(entries));
  if(result.status!=='ok'){status='failed';break;}
 }
 return {schema:'fa-notebook-run-1',plan:clone(plan),status,entries,verified:false};
}
function markdown(n,items,results={}){n=validate(n);const safe=x=>String(x).replace(/[\r\n]/g,' ');const fence=s=>'`'.repeat(Math.max(3,...(s.match(/`+/g)||[]).map(x=>x.length+1)));let out='# '+safe(n.title)+'\n\n';for(const c of n.cells){const a=c.asset?items.find(i=>i.id===c.asset):null;out+=`## ${c.kind}\n\n`;if(c.asset)out+=`Asset: ${safe(a?.name||'Missing')} (${c.asset})\n\n`;if(c.kind==='text')out+=c.source+'\n\n';else if(c.kind==='math')out+='$$\n'+c.source+'\n$$\n\n';else if(c.kind==='code'){const f=fence(c.source);out+=f+c.language+'\n'+c.source+'\n'+f+'\n\n';const r=results[c.id];if(r){const s=r.stdout||'',g=fence(s);out+='Observed output ('+safe(r.status)+(r.execution==='shared-python'?', shared Python session; live state not saved':'')+', not independently verified):\n\n'+g+'text\n'+s+'\n'+g+'\n\n';}}else if(c.kind==='chart'&&a){try{if(c.chartType&&c.chartType!=='histogram'){const h=C.analyze(a.data,c);out+='Chart: '+h.type+'\n\n```json\n'+JSON.stringify(h,null,2)+'\n```\n\n';continue;}const h=histogram(a.data,c.column);out+=`Column: ${safe(c.column)}; n=${h.n}; excluded=${h.excluded}; mean=${h.mean}\n\n| Lower | Upper | Count |\n|---:|---:|---:|\n`+h.bins.map(b=>`| ${b.lo} | ${b.hi} | ${b.rows.length} |`).join('\n')+'\n\n';}catch(e){out+='Chart unavailable: '+safe(e.message||e)+'\n\n';}}else if(c.kind==='chart')out+='Chart unavailable: dataset missing or not selected.\n\n';else if(c.kind==='evidence')out+=c.source+'\n\n';}return out;}
return {dataset,diagnosticDataset,validate,cell,asset,histogram,markdown,clone,audit,invalidate,runPlan,runSequence};});
