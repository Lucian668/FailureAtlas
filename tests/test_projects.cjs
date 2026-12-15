const test=require('node:test'),assert=require('node:assert/strict'),P=require('../website/studio/projects.js'),J=require('../website/studio/judge.js');const date='2026-12-14T00:00:00Z';
const suite=J.example('javascript');const make=()=>P.create(P.empty(),'p1','Test project',date);const item={id:'a1',date,name:'Source',kind:'suite',data:suite};
test('project isolation and persistence',()=>{const m=new Map(),storage={getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v)};let a=P.add(make(),'p1',item);a=P.create(a,'p2','Another',date);assert.equal(a.projects[1].items.length,0);P.save(storage,a);assert.deepEqual(P.load(storage),a);});
test('immutable add and delete',()=>{const a=make(),b=P.add(a,'p1',item);assert.equal(a.projects[0].items.length,0);assert.equal(P.remove(b,'p1','a1').projects[0].items.length,0);});
test('reject duplicate and bad active',()=>{const b=P.add(make(),'p1',item);assert.throws(()=>P.add(b,'p1',item));assert.throws(()=>P.validate({...b,active:'missing'}));});
test('reject modified report verdict',()=>{const r={schema:'fa-code-report-1',suite,started:date,finished:date,complete:false,cancelled:true,results:[{index:1,input:suite.cases[0].input,expected:suite.cases[0].expected,check:true,status:'ok',stdout:'99',duration:1,verdict:'pass'}]};assert.throws(()=>P.add(make(),'p1',{...item,kind:'report',data:r}),/Verdict/);r.results[0].verdict='wrong';assert.equal(P.add(make(),'p1',{...item,kind:'report',data:r}).projects[0].items.length,1);});
test('malformed storage is not silently overwritten',()=>assert.throws(()=>P.load({getItem:()=>'{bad'})));
test('rename and delete project without modifying prior state',()=>{const a=make(),b=P.rename(a,'p1','Renamed');assert.equal(a.projects[0].name,'Test project');assert.equal(b.projects[0].name,'Renamed');assert.deepEqual(P.removeProject(b,'p1'),P.empty());});
test('validate accepted reduction evidence and reject forged final output',async()=>{const D=require('../website/studio/discovery.js'),s={...suite,mode:'reference'},r=await D.reduce(s.cases[1].input,async input=>{const a=D.parse(input),e=String(a.reduce((x,y)=>x+y,0)),v=String(a.filter(x=>x>=0).reduce((x,y)=>x+y,0));return {verdict:e===v?'pass':'wrong',expected:e,actual:v};});const a={...item,kind:'reduction',data:{suite:s,result:r}};assert.equal(P.add(make(),'p1',a).projects[0].items.length,1);assert.throws(()=>P.add(make(),'p1',{...a,data:{suite:s,result:{...r,actual:r.expected}}}),/Invalid final/);});

const protocolItem={id:'protocol-1',date,name:'Frozen research question',kind:'protocol',data:{schema:'fa-research-protocol-1',timing:'retrospective',question:'Do the effects repeat?',cohort:'Frozen synthetic cohort; no holdout access',hypothesisA:'Composition differs',hypothesisB:'Conditional error differs',criteria:['Common support gate','Independent repeat']}};
const evidenceItem={id:'evidence-1',date,name:'Synthetic evidence',kind:'model',data:{schema:'synthetic-test-only',result:'support gate passed'}};
const decisionItem={id:'decision-1',date,name:'Archive decision',kind:'decision',data:{schema:'fa-research-decision-1',protocolId:'protocol-1',verdict:'archive',assessments:[{status:'pass',reason:'Reported coverage gate passed',evidence:['evidence-1']},{status:'unknown',reason:'No independent repeat',evidence:[]}],rationale:'Archive a limited observation; no general claim'}};
const ledger=()=>P.add(P.add(make(),'p1',protocolItem),'p1',evidenceItem);
test('research ledger round trip preserves frozen criterion order, unknown and evidence IDs',()=>{
 const a=P.add(ledger(),'p1',decisionItem),storage={raw:null,getItem(){return this.raw},setItem(k,v){this.raw=v}};
 P.save(storage,a);assert.deepEqual(P.load(storage),a);
 assert.equal(a.projects[0].items[0].data.assessments[1].status,'unknown');
 assert.equal(a.projects[0].items.find(x=>x.id==='protocol-1').data.criteria[1],'Independent repeat');
 assert.throws(()=>P.remove(a,'p1','protocol-1'),/referenced/);assert.throws(()=>P.remove(a,'p1','evidence-1'),/referenced/);
 assert.equal(P.remove(P.remove(a,'p1','decision-1'),'p1','evidence-1').projects[0].items.length,1);
});
test('continue cannot bypass unknown criteria, evidence or protocol linkage',()=>{
 const a=ledger(),d=structuredClone(decisionItem);d.data.verdict='continue';assert.throws(()=>P.add(a,'p1',d),/every frozen criterion/);
 d.data.assessments[1].status='pass';assert.throws(()=>P.add(a,'p1',d),/linked evidence/);
 d.data.assessments[1].evidence=['missing'];assert.throws(()=>P.add(a,'p1',d),/same project/);
 d.data.assessments[1].evidence=['evidence-1'];assert.equal(P.add(a,'p1',d).projects[0].items[0].data.verdict,'continue');
 d.data.assessments.pop();assert.throws(()=>P.add(a,'p1',d),/one assessment/);
});
test('protocol validation and same-project evidence links reject malformed records',()=>{
 assert.throws(()=>P.protocol({...protocolItem.data,criteria:['same','same']}),/Duplicate/);
 assert.throws(()=>P.protocol({...protocolItem.data,hypothesisB:protocolItem.data.hypothesisA}),/must differ/);
 const a=P.create(ledger(),'p2','Other project',date);assert.throws(()=>P.add(a,'p2',decisionItem),/same project/);
 const d=structuredClone(decisionItem);d.data.assessments[0].evidence=['protocol-1'];assert.throws(()=>P.add(ledger(),'p1',d),/supported evidence kind/);
});

const {webcrypto}=require('node:crypto');
test('portable evidence package hashes canonical content and preserves links on additive import',async()=>{
 const p=P.add(ledger(),'p1',decisionItem),source=p.projects[0];
 const pkg=await P.evidencePackage(source,date,webcrypto);
 assert.equal(pkg.manifest.length,3);assert.match(pkg.sha256,/^[0-9a-f]{64}$/);
 assert.equal(pkg.manifest.find(m=>m.id==='decision-1').grade,'researcher-assertion');
 assert.deepEqual(await P.verifyPackage(pkg,webcrypto),pkg);
 const before=JSON.stringify(p),next=await P.importPackage(p,pkg,'copy',webcrypto);
 assert.equal(JSON.stringify(p),before);assert.equal(next.projects.length,2);assert.equal(next.active,'copy');
 assert.deepEqual(next.projects[1].items,source.items);
 assert.throws(()=>P.remove(next,'copy','evidence-1'),/referenced/);
 await assert.rejects(P.importPackage(p,pkg,'p1',webcrypto),/unique/);
 assert.match(P.packageSummary(pkg),/Independent repeat — unknown/);
 assert.ok(P.packageSummary(pkg).includes(pkg.sha256));
 assert.equal(await P.sha256({b:2,a:1},webcrypto),await P.sha256({a:1,b:2},webcrypto));
 // Known SHA-256 of the UTF-8 canonical JSON literal null.
 assert.equal(await P.sha256(null,webcrypto),'74234e98afe7498fb5daf1f36ac2d78acc339464f950703b8c019892f982b90b');
});
test('tampered packages reject even when a changed manifest is rehashed',async()=>{
 const pkg=await P.evidencePackage(P.add(ledger(),'p1',decisionItem).projects[0],date,webcrypto);
 const bad=structuredClone(pkg);bad.project.items[0].data.rationale='Changed';
 await assert.rejects(P.verifyPackage(bad,webcrypto),/digest mismatch/);
 const altered=structuredClone(pkg);altered.manifest[0].grade='recomputed-report';const {sha256,...payload}=altered;altered.sha256=await P.sha256(payload,webcrypto);
 await assert.rejects(P.verifyPackage(altered,webcrypto),/Manifest or normalized/);
 const broken=structuredClone(pkg);broken.project.items=broken.project.items.filter(a=>a.id!=='evidence-1');const {sha256:old,...b}=broken;broken.sha256=await P.sha256(b,webcrypto);
 await assert.rejects(P.verifyPackage(broken,webcrypto),/same project/);
});
test('portable packages reject unresolved notebook references without invalidating old archives',async()=>{
 const n={schema:'fa-notebook-1',title:'Notebook',cells:[{id:'c1',kind:'evidence',asset:'missing',source:'evidence'}]};
 const a=P.add(make(),'p1',{id:'n1',date,name:'Notebook',kind:'notebook',data:n});
 assert.equal(P.validate(a).projects[0].items.length,1);
 await assert.rejects(P.evidencePackage(a.projects[0],date,webcrypto),/asset is missing/);
 const b=P.add(P.add(ledger(),'p1',decisionItem),'p1',{id:'n1',date,name:'Notebook',kind:'notebook',data:{...n,cells:[{...n.cells[0],asset:'decision-1'}]}});
 const pkg=await P.evidencePackage(b.projects[0],date,webcrypto);
 assert.deepEqual((await P.importPackage(P.empty(),pkg,'copy',webcrypto)).projects[0].items,b.projects[0].items);
});
test('offline CLI verifies a package and refuses a mismatched trusted digest',async()=>{
 const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{spawnSync}=require('node:child_process'),dir=fs.mkdtempSync(path.join(os.tmpdir(),'fa-evidence-'));
 try{
  const pkg=await P.evidencePackage(P.add(ledger(),'p1',decisionItem).projects[0],date,webcrypto),file=path.join(dir,'evidence.json');fs.writeFileSync(file,JSON.stringify(pkg));
  const cli=path.resolve(__dirname,'../scripts/verify_evidence.cjs');
  let run=spawnSync(process.execPath,[cli,file,'--expected-sha256='+pkg.sha256],{encoding:'utf8'});assert.equal(run.status,0,run.stderr);assert.equal(JSON.parse(run.stdout).sha256,pkg.sha256);
  run=spawnSync(process.execPath,[cli,file,'--summary'],{encoding:'utf8'});assert.equal(run.status,0,run.stderr);assert.ok(run.stdout.includes(pkg.sha256));
  run=spawnSync(process.execPath,[cli,file,'--expected-sha256='+'0'.repeat(64)],{encoding:'utf8'});assert.notEqual(run.status,0);assert.match(run.stderr,/Trusted digest/);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});

test('historical acceptance CLI packages two inert run exports and rejects unexpected differences',async()=>{
 const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{accept}=require('../scripts/accept_historical_runs.cjs'),dir=fs.mkdtempSync(path.join(os.tmpdir(),'fa-historical-'));
 const run=(title,value)=>({schema:'fa-notebook-run-1',plan:{schema:'fa-run-plan-1',title,shared:false,steps:[{id:'cell1',index:1,source:'throw Error("must not execute")',language:'javascript',timeout:2000,asset:null,input:'',execution:'independent'}]},status:'completed',entries:[{id:'cell1',index:1,status:'ok',observation:{status:'ok',stdout:JSON.stringify({gap:value}),stderr:'',error:'',duration:1}}],verified:false,startedAt:date,finishedAt:date});
 const review={schema:'fa-historical-acceptance-review-1',exportedAt:date,projectName:'Synthetic acceptance',expected:[{cellId:'cell1',key:'gap',delta:2,tolerance:1e-12}],protocol:{...protocolItem.data,criteria:['Recorded numeric difference']},decision:{...decisionItem.data,protocolId:'protocol',assessments:[{status:'pass',reason:'Recorded delta matches expected',evidence:['baseline','candidate','comparison']}]}};
 const put=(n,x)=>{const f=path.join(dir,n);fs.writeFileSync(f,JSON.stringify(x));return f};
 try{const a=put('a.json',run('A',1)),b=put('b.json',run('B',3)),r=put('review.json',review),out=path.join(dir,'out');
 const result=await accept(a,b,r,out),pkg=JSON.parse(fs.readFileSync(path.join(out,'evidence.json'),'utf8'));
 assert.equal(result.artifacts,6);assert.equal(result.packageSha256,pkg.sha256);assert.equal(pkg.project.items.find(a=>a.id==='baseline').data.plan.steps[0].source,'throw Error("must not execute")');
 assert.equal(result.expectedDifferences,1);assert.equal(result.checks.length,7);
 await assert.rejects(accept(a,b,r,out),/already exists/);
 const wrong=put('wrong.json',{...review,expected:[{...review.expected[0],delta:4}]}),missing=path.join(dir,'missing');
 await assert.rejects(accept(a,b,wrong,missing),/Expected difference not reproduced/);assert.equal(fs.existsSync(missing),false);
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});

test('cockpit separates unassessed criteria, recorded unknowns and archived decisions',()=>{
 const a=ledger(),initial=P.cockpit(a.projects[0]);
 assert.equal(initial.next,'assess');assert.deepEqual(initial.counts,{pass:0,fail:0,unknown:0,unassessed:2});
 const b=P.add(a,'p1',decisionItem),c=P.cockpit(b.projects[0]);
 assert.equal(c.next,'archive');assert.equal(c.decision.id,'decision-1');assert.deepEqual(c.counts,{pass:1,fail:0,unknown:1,unassessed:0});assert.equal(c.criteria[0].evidence[0].id,'evidence-1');
 assert.equal(c.groups.reduce((s,g)=>s+g.count,0),c.artifacts);assert.equal(P.cockpit(null),null);
 const second={...protocolItem,id:'protocol-2',name:'New hypothesis',data:{...protocolItem.data,question:'New question?',criteria:['Different criterion']}};
 const newer=P.add(b,'p1',second);
 assert.equal(P.cockpit(newer.projects[0]).next,'assess');
 assert.equal(P.cockpit(newer.projects[0],'protocol-1').next,'archive');
 assert.equal(P.cockpit(newer.projects[0],'nonexistent').protocol.id,'protocol-2');
});
test('cockpit uses archive order, not timestamps; remains project-scoped and read-only',()=>{
 let a=P.add(ledger(),'p1',decisionItem);
 const d={...decisionItem,id:'decision-2',date:'2025-01-01T00:00:00Z',data:{...decisionItem.data,verdict:'revise',rationale:'New archived review'}};
 a=P.add(a,'p1',d);const before=JSON.stringify(a),c=P.cockpit(a.projects[0],'protocol-1');
 assert.equal(c.decision.id,'decision-2');assert.equal(c.next,'review');assert.equal(JSON.stringify(a),before);
 const b=P.create(a,'p2','Other project',date);assert.equal(P.cockpit(b.projects[1]).next,'protocol');assert.equal(P.cockpit(b.projects[1]).artifacts,0);assert.equal(P.cockpit(b.projects[1],'protocol-1').protocol,null);
});
test('cockpit flags dangling notebook references and reports archived run outcomes without execution',()=>{
 const notebook={schema:'fa-notebook-1',title:'Missing',cells:[{id:'c1',kind:'evidence',source:'Evidence',asset:'missing'}]};
 const r={schema:'fa-notebook-run-1',plan:{schema:'fa-run-plan-1',title:'Run',shared:false,steps:[{id:'c1',index:1,source:'throw Error("do not execute")',language:'javascript',timeout:2000,asset:null,input:'',execution:'independent'}]},status:'completed',entries:[{id:'c1',index:1,status:'ok',observation:{status:'ok',stdout:'1',stderr:'',error:'',duration:1}}],verified:false,startedAt:date,finishedAt:date};
 let a=P.add(make(),'p1',{id:'n1',date,name:'Missing',kind:'notebook',data:notebook});a=P.add(a,'p1',{id:'run1',date,name:'Run',kind:'notebook-run',data:r});
 const c=P.cockpit(a.projects[0]);assert.deepEqual(c.missing,[{notebookId:'n1',cellId:'c1',assetId:'missing'}]);assert.equal(c.runs[0].ok,1);assert.equal(c.runs[0].total,1);assert.equal(c.runs[0].status,'completed');
});

test('graph preserves explicit review links without attributing evidence to competing hypotheses',()=>{
 let a=P.add(ledger(),'p1',decisionItem);a=P.add(a,'p1',{...evidenceItem,id:'unrelated',name:'Unrelated asset'});const p=a.projects[0],before=JSON.stringify(p),g=P.evidenceGraph(p);
 assert.equal(g.nodes.length,7);assert.equal(g.edges.length,7);assert.equal(g.hiddenAssets,1);
 assert.equal(g.nodes.find(n=>n.id==='criterion:protocol-1:1').status,'unknown');
 assert.equal(g.edges.filter(e=>e.relation==='cited-evidence').length,1);
 assert.equal(g.edges.filter(e=>e.from==='asset:evidence-1'&&e.to.startsWith('hypothesis:')).length,0);
 const t=P.graphTrace(g,'asset:evidence-1');assert.deepEqual(t.descendants,['criterion:protocol-1:0','asset:decision-1']);
 assert.deepEqual(t.ancestors,[]);assert.equal(P.evidenceGraph(p,null,null,'all').hiddenAssets,0);
 assert.equal(JSON.stringify(p),before);
});
test('graph selects historical decisions and distinguishes unassessed from unknown',()=>{
 const a=ledger(),g=P.evidenceGraph(a.projects[0]);assert.equal(g.decisionId,null);assert.equal(g.nodes.filter(n=>n.status==='unassessed').length,2);assert.equal(g.edges.filter(e=>e.relation==='cited-evidence').length,0);
 let b=P.add(a,'p1',decisionItem);b=P.add(b,'p1',{...decisionItem,id:'decision-2',data:{...decisionItem.data,verdict:'revise',assessments:[{status:'fail',reason:'Reported gate failed',evidence:['evidence-1']},{status:'unknown',reason:'Not repeated',evidence:[]}]}});
 assert.equal(P.evidenceGraph(b.projects[0]).nodes.find(n=>n.id==='criterion:protocol-1:0').status,'fail');
 const old=P.evidenceGraph(b.projects[0],'protocol-1','decision-1');assert.equal(old.nodes.find(n=>n.id==='criterion:protocol-1:0').status,'pass');assert.ok(!old.nodes.some(n=>n.id==='asset:decision-2'));
 const isolated=P.create(b,'p2','Other',date);assert.equal(P.evidenceGraph(isolated.projects[1]).nodes.length,0);assert.equal(P.evidenceGraph(null),null);
});
test('graph distinguishes matching frozen input, changed input and absent optional source',()=>{
 const dataset={id:'data1',date,name:'Original',kind:'dataset',data:{schema:'fa-dataset-1',name:'a.csv',text:'x,y\n1,2\n',delimiter:','}};
 const run=(id,source,input)=>({id,date,name:id,kind:'notebook-run',data:{schema:'fa-notebook-run-1',plan:{schema:'fa-run-plan-1',title:id,shared:false,steps:[{id:'c',index:1,source:'throw Error("never execute")',language:'javascript',timeout:2000,asset:source,input,execution:'independent'}]},status:'completed',entries:[{id:'c',index:1,status:'ok',observation:{status:'ok',stdout:'1',stderr:'',error:'',duration:1}}],verified:false,startedAt:date,finishedAt:date}});
 let a=P.add(make(),'p1',dataset);for(const r of [run('match','data1',dataset.data.text),run('mismatch','data1','x,y\n3,4\n'),run('absent','gone',dataset.data.text)])a=P.add(a,'p1',r);
 const n={id:'nb',date,name:'Notebook',kind:'notebook',data:{schema:'fa-notebook-1',title:'Notebook',cells:[{id:'c1',kind:'evidence',asset:'match',source:'evidence'},{id:'c2',kind:'code',asset:'match',source:'print(stdin)',language:'javascript',timeout:2000}]}};
 a=P.add(a,'p1',n);const g=P.evidenceGraph(a.projects[0],null,null,'all');
 assert.equal(g.counts.linked,2);assert.equal(g.counts.missing,1);assert.equal(g.counts.mismatch,2);
 assert.equal(g.nodes.find(n=>n.id==='missing:gone').kind,'missing');assert.equal(g.edges.find(e=>e.to==='asset:mismatch').status,'mismatch');
 assert.ok(P.graphTrace(g,'asset:data1').descendants.includes('asset:nb'));assert.throws(()=>P.graphTrace(g,'missing:unknown'),/Unknown/);
});
