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
