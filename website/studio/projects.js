/* Versioned local project archive. Imported source is data, never executed on import. */
(function(root,factory){const api=factory(typeof module==='object'&&module.exports?require('./judge.js'):root.FAJudge,typeof module==='object'&&module.exports?require('./discovery.js'):root.FADiscovery,typeof module==='object'&&module.exports?require('./data-model.js'):root.FAData,typeof module==='object'&&module.exports?require('./repair-model.js'):root.FARepair,typeof module==='object'&&module.exports?require('./correction-model.js'):root.FACorrection,typeof module==='object'&&module.exports?require('./inference-model.js'):root.FAInference,typeof module==='object'&&module.exports?require('./notebook-model.js'):root.FANotebook);if(typeof module==='object'&&module.exports)module.exports=api;else root.FAProjects=api;})(globalThis,function(J,D,A,R,C,I,N){'use strict';
const KEY='failureatlas.projects.v1',MAX_PROJECTS=12,MAX_ITEMS=20,MAX_BYTES=3500000;
const clone=x=>JSON.parse(JSON.stringify(x));
const idOK=x=>typeof x==='string'&&/^[a-zA-Z0-9_-]{1,80}$/.test(x);
const dateOK=x=>typeof x==='string'&&x.length<=40&&Number.isFinite(Date.parse(x));
function name(x){if(typeof x!=='string'||!x.trim()||x.trim().length>80)throw Error('Name must contain 1–80 characters');return x.trim();}
function report(r){if(!r||r.schema!=='fa-code-report-1'||!Array.isArray(r.results)||!dateOK(r.started)||!dateOK(r.finished)||typeof r.cancelled!=='boolean'||typeof r.complete!=='boolean')throw Error('Invalid code report');const s=J.validateSuite(r.suite);if(r.results.length>s.cases.length||r.complete!==(r.results.length===s.cases.length&&!r.cancelled))throw Error('Invalid result count');for(let i=0;i<r.results.length;i++){const v=r.results[i];if(v.index!==i+1||v.input!==s.cases[i].input||typeof v.expected!=='string'||v.expected.length>J.LIMIT||typeof v.check!=='boolean'||typeof v.stdout!=='string'||v.stdout.length>J.LIMIT||!Number.isFinite(v.duration)||v.duration<0||!['ok','runtime','compile','timeout','output-limit','unavailable','oracle-error'].includes(v.status))throw Error('Invalid result');if(s.mode==='expected'&&(v.expected!==s.cases[i].expected||v.check!==s.cases[i].check))throw Error('Case expectation mismatch');if(s.mode==='reference'&&v.status==='ok'&&!v.check)throw Error('Missing reference expectation');if(J.classify(v,v,s).verdict!==v.verdict)throw Error('Verdict mismatch');}return clone({...r,suite:s});}
function reduction(r,s){
 if(!r||r.schema!=='fa-reduction-1'||typeof r.input!=='string'||typeof r.original!=='string'||r.input.length>65536||r.original.length>65536||!Array.isArray(r.trace)||r.trace.length<1||r.trace.length>120||!Array.isArray(r.history)||!Number.isInteger(r.attempts)||r.attempts<1||!Number.isInteger(r.budget)||r.budget<3||r.budget>120||r.attempts>r.budget||r.history.length!==r.attempts||r.finalVerified!==true||typeof r.locallyMinimal!=='boolean'||s.mode!=='reference')throw Error('Invalid reduction record');
 if(!s.cases.some(c=>{try{return D.encode(D.parse(c.input))===r.original}catch{return false}}))throw Error('Original case missing from suite');
 const mismatch=(a,b)=>typeof a==='string'&&typeof b==='string'&&a.length<=J.LIMIT&&b.length<=J.LIMIT&&!J.compare(a,b,s.comparison,s.atol,s.rtol).pass;
 if(r.trace[0].input!==r.original||r.trace.at(-1).input!==r.input||!mismatch(r.actual,r.expected)||r.history.at(-1).phase!=='replay'||r.history.at(-1).verdict!=='wrong')throw Error('Invalid final witness');
 for(let i=0;i<r.history.length;i++){const h=r.history[i];if(h.attempt!==i+1||!['baseline','delete','value','replay'].includes(h.phase)||!['pass','wrong','indeterminate'].includes(h.verdict)||typeof h.accepted!=='boolean'||(h.accepted&&h.verdict!=='wrong'))throw Error('Invalid probe history');}
 for(let i=0;i<r.trace.length;i++){const t=r.trace[i],a=D.parse(t.input),h=r.history[t.attempt-1],prev=r.trace[i-1];if(!h||h.verdict!=='wrong'||(i===0?t.attempt!==1:!h.accepted)||t.length!==a.length||t.magnitude!==D.magnitude(a)||!mismatch(t.actual,t.expected)||(prev&&(t.attempt<=prev.attempt||t.length>prev.length||t.magnitude>prev.magnitude||(t.length===prev.length&&t.magnitude===prev.magnitude))))throw Error('Invalid reduction step');}
 if(r.locallyMinimal&&(r.stop!=='local-fixed-point'||r.history.some(h=>h.verdict==='indeterminate')))throw Error('Invalid minimality flag');return clone(r);
}

/* Research judgment is a user assertion, not a computed scientific verdict. */
const evidenceKinds=['report','reduction','data','paired','shift','repair','correction','inference','notebook-run','study','model','dataset','figure'];
function decisionText(x,max){if(typeof x!=='string'||!x.trim()||x.trim().length>max)throw Error('Required research text exceeds limit or is empty');return x.trim();}
function protocol(v){
 if(v?.schema!=='fa-research-protocol-1'||!['prospective','retrospective'].includes(v.timing)||!Array.isArray(v.criteria)||v.criteria.length<1||v.criteria.length>8)throw Error('Invalid research protocol');
 const criteria=v.criteria.map(x=>decisionText(x,500));if(new Set(criteria).size!==criteria.length)throw Error('Duplicate research criterion');
 const hypotheses=[decisionText(v.hypothesisA,1000),decisionText(v.hypothesisB,1000)];if(hypotheses[0]===hypotheses[1])throw Error('Competing hypotheses must differ');
 return {schema:v.schema,timing:v.timing,question:decisionText(v.question,1000),cohort:decisionText(v.cohort,2000),hypothesisA:hypotheses[0],hypothesisB:hypotheses[1],criteria};
}
function decision(v){
 if(v?.schema!=='fa-research-decision-1'||!idOK(v.protocolId)||!['continue','revise','archive'].includes(v.verdict)||!Array.isArray(v.assessments)||v.assessments.length<1||v.assessments.length>8)throw Error('Invalid research decision');
 const assessments=v.assessments.map(a=>{
  if(!a||!['pass','fail','unknown'].includes(a.status)||!Array.isArray(a.evidence)||a.evidence.length>8||a.evidence.some(x=>!idOK(x))||new Set(a.evidence).size!==a.evidence.length||a.status!=='unknown'&&!a.evidence.length)throw Error('Pass/fail requires linked evidence; use unknown for missing evidence');
  return {status:a.status,reason:decisionText(a.reason,1500),evidence:a.evidence.slice()};
 });
 if(v.verdict==='continue'&&assessments.some(a=>a.status!=='pass'))throw Error('Continue requires every frozen criterion to pass; record revise or archive instead');
 return {schema:v.schema,protocolId:v.protocolId,verdict:v.verdict,assessments,rationale:decisionText(v.rationale,3000)};
}
function validateDecisionLinks(items){
 const byId=new Map(items.map(a=>[a.id,a]));
 for(const a of items.filter(a=>a.kind==='decision')){
  const p=byId.get(a.data.protocolId);
  if(!p||p.kind!=='protocol'||p.data.criteria.length!==a.data.assessments.length)throw Error('Decision needs its frozen protocol in the same project and one assessment per criterion');
  for(const assessment of a.data.assessments)for(const id of assessment.evidence)if(!evidenceKinds.includes(byId.get(id)?.kind))throw Error('Decision evidence must exist in the same project and have a supported evidence kind');
 }
}
function item(v){if(!v||!idOK(v.id)||!dateOK(v.date)||!['suite','report','reduction','model','study','data','repair','correction','inference','dataset','notebook','notebook-run','paired','shift','protocol','decision','figure'].includes(v.kind))throw Error('Invalid artifact');let data;if(v.kind==='suite')data=J.validateSuite(v.data);else if(v.kind==='report')data=report(v.data);else if(v.kind==='data')data=A.verify(v.data);else if(v.kind==='paired')data=A.verifyPaired(v.data);else if(v.kind==='shift')data=A.verifyShift(v.data);else if(v.kind==='protocol')data=protocol(v.data);else if(v.kind==='decision')data=decision(v.data);else if(v.kind==='repair')data=R.verify(v.data);else if(v.kind==='correction')data=C.verify(v.data);else if(v.kind==='inference')data=I.verify(v.data);else if(v.kind==='dataset')data=N.dataset(v.data);else if(v.kind==='notebook')data=N.validate(v.data);else if(v.kind==='notebook-run')data=N.validateRun(v.data);else if(v.kind==='figure')data=N.verifyPublication(v.data);else if(v.kind==='reduction'){const suite=J.validateSuite(v.data.suite);data={suite,result:reduction(v.data.result,suite)};}else{if(!v.data||typeof v.data!=='object'||Array.isArray(v.data))throw Error('Invalid JSON artifact');data=clone(v.data);}return {id:v.id,name:name(v.name),kind:v.kind,date:v.date,data};}
function project(p){if(!p||!idOK(p.id)||!dateOK(p.created)||!Array.isArray(p.items)||p.items.length>MAX_ITEMS)throw Error('Invalid project');const items=p.items.map(item);if(new Set(items.map(i=>i.id)).size!==items.length)throw Error('Duplicate artifact ID');validateDecisionLinks(items);return {id:p.id,name:name(p.name),created:p.created,items};}
function validate(x){if(!x||x.schema!=='fa-projects-1'||!Array.isArray(x.projects)||x.projects.length>MAX_PROJECTS)throw Error('Invalid archive');const projects=x.projects.map(project);if(new Set(projects.map(p=>p.id)).size!==projects.length||!(x.active===null&&projects.length===0||projects.some(p=>p.id===x.active)))throw Error('Invalid project selection');const out={schema:x.schema,active:x.active,projects};if(JSON.stringify(out).length>MAX_BYTES)throw Error('Archive size limit');return out;}
function empty(){return {schema:'fa-projects-1',active:null,projects:[]};}
function load(storage){const raw=storage.getItem(KEY);return raw===null?empty():validate(JSON.parse(raw));}
function save(storage,state){const clean=validate(state);storage.setItem(KEY,JSON.stringify(clean));return clean;}
function create(state,id,title,date){const x=clone(state);x.projects.push({id,name:name(title),created:date,items:[]});x.active=id;return validate(x);}
function add(state,id,v){const x=clone(state),p=x.projects.find(p=>p.id===id);if(!p)throw Error('Select a project first');p.items.unshift(item(v));return validate(x);}
function remove(state,pid,iid){const x=clone(state),p=x.projects.find(p=>p.id===pid);if(!p)throw Error('Unknown project');if(p.items.some(i=>i.kind==='notebook'&&i.id!==iid&&i.data.cells.some(c=>c.asset===iid)))throw Error('Asset is referenced by a saved notebook; remove the notebook snapshot first');if(p.items.some(i=>i.kind==='decision'&&i.id!==iid&&(i.data.protocolId===iid||i.data.assessments.some(a=>a.evidence.includes(iid)))))throw Error('Artifact is referenced by a research decision; remove the decision first');p.items=p.items.filter(i=>i.id!==iid);return validate(x);}
function rename(state,id,title){const x=clone(state),p=x.projects.find(p=>p.id===id);if(!p)throw Error('Unknown project');p.name=name(title);return validate(x);}
function removeProject(state,id){const x=clone(state);x.projects=x.projects.filter(p=>p.id!==id);if(x.active===id)x.active=x.projects[0]?.id||null;return validate(x);}

/* Portable single-project evidence. SHA-256 detects changes, not authorship. */
function canonical(x,depth=0){
 if(depth>100)throw Error('Evidence nesting limit');
 if(x===null||typeof x==='boolean'||typeof x==='string'||typeof x==='number'&&Number.isFinite(x))return JSON.stringify(x);
 if(Array.isArray(x))return '['+x.map(v=>canonical(v,depth+1)).join(',')+']';
 if(x&&typeof x==='object')return '{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k],depth+1)).join(',')+'}';
 throw Error('Non-JSON evidence value');
}
async function sha256(x,crypto=globalThis.crypto){
 if(!crypto?.subtle)throw Error('SHA-256 unavailable; use HTTPS or localhost');
 const bytes=new TextEncoder().encode(canonical(x)),buffer=await crypto.subtle.digest('SHA-256',bytes);
 return Array.from(new Uint8Array(buffer),v=>v.toString(16).padStart(2,'0')).join('');
}
function portableProject(p){
 const clean=project(p);
 // Notebook links must resolve for a portable package. Run plans carry frozen input text.
 for(const a of clean.items.filter(a=>a.kind==='notebook'))for(const c of a.data.cells)if(c.asset)N.asset(c,clean.items);
 if(JSON.stringify(clean).length>MAX_BYTES)throw Error('Project size limit');
 return clean;
}
const grade=k=>['data','paired','shift','repair','correction','inference','figure'].includes(k)?'recomputed-report':['report','reduction'].includes(k)?'record-consistency':k==='notebook-run'?'historical-observation':k==='protocol'||k==='decision'?'researcher-assertion':'structural-only';
async function evidencePackage(p,exportedAt,crypto=globalThis.crypto){
 if(!dateOK(exportedAt))throw Error('Invalid export date');
 const clean=portableProject(p);
 const entries=await Promise.all(clean.items.map(async a=>({id:a.id,kind:a.kind,grade:grade(a.kind),sha256:await sha256(a,crypto)})));
 const payload={schema:'fa-evidence-package-1',hashFormat:'sha256-canonical-json-v1',exportedAt,project:clean,manifest:entries};
 return {...payload,sha256:await sha256(payload,crypto)};
}
async function verifyPackage(v,crypto=globalThis.crypto){
 if(v?.schema!=='fa-evidence-package-1'||v.hashFormat!=='sha256-canonical-json-v1'||!dateOK(v.exportedAt)||!Array.isArray(v.manifest)||v.manifest.length>MAX_ITEMS||typeof v.sha256!=='string'||!/^[0-9a-f]{64}$/.test(v.sha256))throw Error('Invalid evidence package');
 if(JSON.stringify(v).length>MAX_BYTES+20000)throw Error('Evidence package size limit');
 const {sha256:hash,...payload}=v;
 if(await sha256(payload,crypto)!==hash)throw Error('Package digest mismatch');
 const clean=await evidencePackage(v.project,v.exportedAt,crypto);
 if(canonical(clean)!==canonical(v))throw Error('Manifest or normalized evidence mismatch');
 return clean;
}
async function importPackage(state,v,newId,crypto=globalThis.crypto){
 const clean=await verifyPackage(v,crypto),x=clone(state);
 if(!idOK(newId)||x.projects.some(p=>p.id===newId))throw Error('New project ID must be unique');
 x.projects.push({...clean.project,id:newId});x.active=newId;return validate(x);
}
function packageSummary(v){
 const p=v.project,byId=new Map(p.items.map(a=>[a.id,a]));
 // Escape Markdown punctuation and HTML metacharacters in user text.
 const text=x=>String(x??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/[\\`*_{}\[\]#|!~()]/g,ch=>'\\'+ch).replace(/\r?\n/g,' ');
 const lines=['# Research evidence summary','', '**Project:** '+text(p.name),'**Exported:** '+text(v.exportedAt),'**Package SHA-256:** '+v.sha256,'','This index is descriptive. Hashes detect changes relative to a trusted copy; they do not establish authorship, execution, preregistration or scientific validity. Review confidential inputs before sharing.','','## Evidence inventory',''];
 for(const a of v.manifest)lines.push('- '+text(byId.get(a.id).name)+' — '+text(a.kind)+' / '+text(a.grade)+' — ID: '+text(a.id)+' — SHA-256: '+a.sha256);
 for(const a of p.items.filter(a=>a.kind==='decision')){
  const d=a.data,q=byId.get(d.protocolId).data;
  lines.push('','## Research decision: '+text(a.name),'','**Timing (self-declared):** '+text(q.timing),'**Question:** '+text(q.question),'**Cohort:** '+text(q.cohort),'**Explanation A:** '+text(q.hypothesisA),'**Explanation B:** '+text(q.hypothesisB),'**Decision:** '+text(d.verdict),'**Rationale:** '+text(d.rationale),'','### Criteria','');
  d.assessments.forEach((r,i)=>lines.push('- '+text(q.criteria[i])+' — '+text(r.status)+': '+text(r.reason)+'; evidence IDs: '+(r.evidence.map(text).join(', ')||'none')));
 }
 return lines.join('\n')+'\n';
}

/* Cockpit is a derived read model. It never changes research evidence or infers a scientific verdict. */
const cockpitGroups={inputs:['dataset','suite','notebook','model','study'],runs:['report','notebook-run'],analysis:['reduction','data','paired','shift','repair','correction','inference','figure'],judgment:['protocol','decision']};
function cockpit(p,protocolId=null){
 if(!p)return null;
 const items=p.items,byId=new Map(items.map(a=>[a.id,a])),protocols=items.filter(a=>a.kind==='protocol'),q=protocols.find(a=>a.id===protocolId)||protocols[0]||null;
 // Archive order is newest first; timestamps are display metadata, not trusted chronology.
 const decisions=q?items.filter(a=>a.kind==='decision'&&a.data.protocolId===q.id):[],latest=decisions[0]||null;
 const criteria=q?q.data.criteria.map((label,i)=>({label,status:latest?.data.assessments[i]?.status||'unassessed',reason:latest?.data.assessments[i]?.reason||'',evidence:(latest?.data.assessments[i]?.evidence||[]).map(id=>({id,name:byId.get(id)?.name||id,kind:byId.get(id)?.kind||null}))})):[];
 const counts={pass:0,fail:0,unknown:0,unassessed:0};for(const c of criteria)counts[c.status]++;
 const groups=Object.entries(cockpitGroups).map(([id,kinds])=>({id,count:items.filter(a=>kinds.includes(a.kind)).length}));
 const runs=items.filter(a=>a.kind==='notebook-run'||a.kind==='report').map(a=>({id:a.id,name:a.name,kind:a.kind,date:a.date,status:a.kind==='notebook-run'?a.data.status:a.data.cancelled?'cancelled':a.data.complete?'completed':'incomplete',ok:a.kind==='notebook-run'?a.data.entries.filter(e=>e.status==='ok').length:a.data.results.filter(e=>e.verdict==='pass').length,total:a.kind==='notebook-run'?a.data.entries.length:a.data.suite.cases.length}));
 const missing=[];for(const a of items.filter(a=>a.kind==='notebook'))for(const c of a.data.cells)if(c.asset){try{N.asset(c,items)}catch(e){missing.push({notebookId:a.id,cellId:c.id,assetId:c.asset})}}
 const next=!q?'protocol':!latest?'assess':latest.data.verdict==='archive'?'archive':latest.data.verdict==='continue'?'continue':'review';
 return {projectId:p.id,artifacts:items.length,groups,protocols:protocols.map(a=>({id:a.id,name:a.name,timing:a.data.timing})),protocol:q?{id:q.id,...q.data}:null,decision:latest?{id:latest.id,date:latest.date,verdict:latest.data.verdict,rationale:latest.data.rationale}:null,criteria,counts,runs,missing,next,recent:items.slice(0,5).map(a=>({id:a.id,name:a.name,kind:a.kind,date:a.date}))};
}

/* Explicit archived relationships only. Assessment links do not establish causality. */
function evidenceGraph(p,protocolId=null,decisionId=null,scope='review'){
 if(!p)return null;if(!['review','all'].includes(scope))throw Error('Invalid graph scope');
 const items=p.items,byId=new Map(items.map(a=>[a.id,a])),protocols=items.filter(a=>a.kind==='protocol'),q=protocols.find(a=>a.id===protocolId)||protocols[0]||null;
 const decisions=q?items.filter(a=>a.kind==='decision'&&a.data.protocolId===q.id):[],d=decisions.find(a=>a.id===decisionId)||decisions[0]||null;
 const nodes=new Map(),edges=[],assetId=id=>'asset:'+id;
 const add=(id,kind,label,extra={})=>{if(!nodes.has(id))nodes.set(id,{id,kind,label,...extra});return id;};
 const asset=a=>add(assetId(a.id),a.kind,a.name,{assetId:a.id,grade:grade(a.kind)});
 const edge=(from,to,relation,status='linked',detail='')=>edges.push({id:'edge:'+edges.length,from,to,relation,status,detail});
 function reference(id,target,relation,check,detail){
  const a=byId.get(id);let status='missing';if(a){try{status=check(a)?'linked':'mismatch';}catch{status='mismatch';}}
  const from=a?asset(a):add('missing:'+id,'missing',id,{referenceId:id});
  edge(from,target,relation,status,detail);
 }
 for(const a of items)asset(a);
 for(const a of items){
  if(a.kind==='notebook')for(const c of a.data.cells)if(c.asset)reference(c.asset,assetId(a.id),'notebook-cell',()=>!!N.asset(c,items),c.id);
  if(a.kind==='notebook-run')for(const s of a.data.plan.steps)if(s.asset)reference(s.asset,assetId(a.id),'recorded-input',v=>v.kind==='dataset'&&v.data.text===s.input,s.id);
  if(a.kind==='figure')reference(a.data.source.id,assetId(a.id),'figure-source',v=>v.kind==='dataset'&&v.data.text===a.data.source.text&&v.data.delimiter===a.data.source.delimiter,'embedded-source');
 }
 const reviewIds=[];
 if(q){
  const qid=assetId(q.id);reviewIds.push(qid);
  for(const key of ['A','B']){const id=add('hypothesis:'+q.id+':'+key,'hypothesis',q.data['hypothesis'+key],{protocolId:q.id,alternative:key});edge(qid,id,'declared-explanation');reviewIds.push(id);}
  if(d)reviewIds.push(assetId(d.id));
  q.data.criteria.forEach((label,i)=>{
   const a=d?.data.assessments[i],id=add('criterion:'+q.id+':'+i,'criterion',label,{protocolId:q.id,index:i,status:a?.status||'unassessed',reason:a?.reason||''});reviewIds.push(id);edge(qid,id,'defines-criterion');
   if(d){edge(id,assetId(d.id),'recorded-assessment',a.status);for(const e of a.evidence)reference(e,id,'cited-evidence',v=>evidenceKinds.includes(v.kind),a.status);}
  });
 }
 // In all mode show other decisions as protocol-level references only. Their per-criterion review is available by selecting them.
 for(const a of items.filter(a=>a.kind==='decision'&&a.id!==d?.id))edge(assetId(a.data.protocolId),assetId(a.id),'other-decision');
 const allNodes=[...nodes.values()];let selected=new Set(allNodes.map(n=>n.id));
 if(scope==='review'&&q){selected=new Set(reviewIds);let changed=true;while(changed){changed=false;for(const e of edges)if(selected.has(e.to)&&!selected.has(e.from)){selected.add(e.from);changed=true;}}}
 const visible=allNodes.filter(n=>selected.has(n.id)),links=edges.filter(e=>selected.has(e.from)&&selected.has(e.to));
 const counts={linked:0,missing:0,mismatch:0,pass:0,fail:0,unknown:0};for(const e of links)counts[e.status]++;
 return {schema:'fa-evidence-graph-1',projectId:p.id,projectName:p.name,scope,protocolId:q?.id||null,decisionId:d?.id||null,protocols:protocols.map(a=>({id:a.id,name:a.name})),decisions:decisions.map(a=>({id:a.id,name:a.name,verdict:a.data.verdict,date:a.date})),nodes:visible,edges:links,counts,hiddenAssets:items.filter(a=>!selected.has(assetId(a.id))).length,limitation:'Recorded references and assessments only. No inferred causal links, independent execution or evidence-to-hypothesis attribution. Missing historical sources may have embedded snapshots.'};
}
function graphTrace(graph,id){
 if(!graph.nodes.some(n=>n.id===id))throw Error('Unknown graph node');
 const walk=reverse=>{const seen=new Set([id]),links=new Set(),queue=[id];while(queue.length){const u=queue.shift();for(const e of graph.edges)if((reverse?e.to:e.from)===u){links.add(e.id);const v=reverse?e.from:e.to;if(!seen.has(v)){seen.add(v);queue.push(v);}}}seen.delete(id);return {nodes:[...seen],edges:[...links]};};
 const ancestors=walk(true),descendants=walk(false);return {id,ancestors:ancestors.nodes,descendants:descendants.nodes,edges:[...new Set([...ancestors.edges,...descendants.edges])]};
}
return {KEY,MAX_BYTES,cockpit,evidenceGraph,graphTrace,canonical,sha256,evidencePackage,verifyPackage,importPackage,packageSummary,protocol,decision,evidenceKinds,empty,validate,load,save,create,add,remove,rename,removeProject,item};});
