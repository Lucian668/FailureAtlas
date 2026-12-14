const test=require('node:test'),assert=require('node:assert/strict'),N=require('../website/studio/notebook-model.js'),P=require('../website/studio/projects.js');
const ds=N.dataset({schema:'fa-dataset-1',name:'demo.csv',text:'x,y\n0,1\n1,2\n2,3\n2,4\n,5\n',delimiter:','});
const notebook={schema:'fa-notebook-1',title:'Test',cells:[{id:'c1',kind:'chart',source:'',asset:'d1',column:'x'},{id:'c2',kind:'code',source:'print(stdin)',language:'javascript',timeout:2000,asset:'d1'},{id:'c3',kind:'math',source:'x^2'}]};
const asset={id:'d1',kind:'dataset',name:'Demo',date:'2026-12-14T00:00:00Z',data:ds};
test('dataset recomputes shape and rejects malformed CSV',()=>{assert.equal(ds.rows,5);assert.equal(ds.columns,2);assert.throws(()=>N.dataset({...ds,text:'a,b\n1,2,3'}));assert.equal(N.dataset({...ds,rows:99}).rows,5)});
test('histogram conserves counts and handles missing values',()=>{const h=N.histogram(ds,'x');assert.equal(h.n,4);assert.equal(h.excluded,1);assert.equal(h.mean,1.25);assert.deepEqual(h.bins.flatMap(b=>b.rows).sort((a,b)=>a-b),[1,2,3,4]);assert.equal(h.bins.at(-1).rows.length,2);assert.throws(()=>N.histogram(ds,'z'));});
test('constant histogram and strict decimal parser',()=>{const h=N.histogram(N.dataset({...ds,text:'x,y\n3,0\n3,1\n0x10,2'}),'x');assert.equal(h.n,2);assert.equal(h.bins.length,1);assert.equal(h.excluded,1);});
test('notebook rejects duplicate ids, invalid language and limits',()=>{assert.throws(()=>N.validate({...notebook,cells:[notebook.cells[0],notebook.cells[0]]}));assert.throws(()=>N.cell({...notebook.cells[1],language:'shell'}));assert.throws(()=>N.cell({...notebook.cells[1],timeout:9000}));assert.equal(N.validate(notebook).cells.length,3);});
test('assets resolved only from supplied project and checked by kind',()=>{assert.equal(N.asset(notebook.cells[0],[asset]).id,'d1');assert.throws(()=>N.asset(notebook.cells[0],[]));assert.throws(()=>N.asset(notebook.cells[0],[{...asset,kind:'report'}]));});
test('archive validates dataset and notebook snapshots without execution',()=>{let a=P.create(P.empty(),'p1','test',asset.date);a=P.add(a,'p1',asset);a=P.add(a,'p1',{...asset,id:'n1',kind:'notebook',data:notebook});assert.equal(P.validate(a).projects[0].items.length,2);assert.equal(P.validate(a).projects[0].items[0].data.cells[1].source,'print(stdin)');});
test('markdown includes references, chart counts, latex and observed output label',()=>{const m=N.markdown(notebook,[asset],{c2:{status:'ok',stdout:'2'}});assert.match(m,/Demo \(d1\)/);assert.match(m,/n=4; excluded=1/);assert.match(m,/\$\$\nx\^2/);assert.match(m,/not independently verified/);});
test('recorded output is bounded, code-only and restored as data',()=>{const o={status:'ok',stdout:'2\n',stderr:'',error:'',duration:1};const n=N.validate({...notebook,observations:{c2:o}});assert.deepEqual(n.observations.c2,o);assert.throws(()=>N.validate({...notebook,observations:{c1:o}}));assert.throws(()=>N.validate({...notebook,observations:{c2:{...o,stdout:'x'.repeat(65537)}}}));});
test('referenced dataset cannot be removed from saved project',()=>{let a=P.create(P.empty(),'p1','test',asset.date);a=P.add(a,'p1',asset);a=P.add(a,'p1',{...asset,id:'n1',kind:'notebook',data:notebook});assert.throws(()=>P.remove(a,'p1','d1'));a=P.remove(a,'p1','n1');assert.equal(P.remove(a,'p1','d1').projects[0].items.length,0);});
test('three-way dataset diagnosis excludes final test and maps fit explicitly',()=>{const d=N.dataset({schema:'fa-dataset-1',name:'split.csv',delimiter:',',text:'split,truth,prediction\ndiscovery,1,2\nfit,2,3\ntest,999,999\n'});const scoped=N.diagnosticDataset(d);assert.equal(scoped.scoped,true);assert.equal(scoped.data.rows,2);assert.ok(!scoped.data.text.includes('999'));assert.match(scoped.data.text,/validation/);assert.equal(d.rows,3);assert.equal(N.diagnosticDataset(ds).scoped,false);});

test('audit distinguishes configuration readiness from recorded and failed observations',()=>{
 const result={status:'ok',stdout:'2',stderr:'',error:'',duration:1};
 const n=N.audit(notebook,[asset],{c2:result});
 assert.deepEqual(n.counts,{ready:2,pending:0,observed:1,failed:0,blocked:0});
 assert.equal(n.verified,false);assert.equal(n.entries[1].observation.verified,false);
 assert.equal(N.audit(notebook,[asset],{c2:{...result,status:'timeout'}}).counts.failed,1);
 assert.equal(N.audit(notebook,[asset],{}).counts.pending,1);
 assert.equal(N.audit(notebook,[],{c2:result}).counts.blocked,2);
});
test('audit identifies wrong asset kinds, missing columns, empty code and unlinked evidence',()=>{
 const n={...notebook,cells:[{...notebook.cells[0],column:'absent'},{...notebook.cells[1],source:'   '},{id:'ev',kind:'evidence',source:'',asset:null}]};
 assert.equal(N.audit(n,[asset],{}).counts.blocked,3);
 assert.equal(N.audit(notebook,[{...asset,kind:'report'}],{}).counts.blocked,2);
});
test('code changes invalidate shared observations conservatively without mutating input',()=>{
 const r={c1:{status:'ok',execution:'shared-python'},c2:{status:'ok',execution:'shared-python'},c3:{status:'ok'}};
 assert.deepEqual(N.invalidate(r,'c1',true),{c3:r.c3});
 assert.deepEqual(N.invalidate(r,'c3',false),{c1:r.c1,c2:r.c2});
 assert.deepEqual(N.invalidate(r,null,true),{c3:r.c3});
 assert.equal(Object.keys(r).length,3);
});
test('markdown export retains other cells when a chart is incomplete or missing',()=>{
 const n={...notebook,cells:[{...notebook.cells[0],column:'unknown'},...notebook.cells.slice(1)]};
 assert.match(N.markdown(n,[asset]),/Chart unavailable/);
 assert.match(N.markdown(n,[asset]),/x\^2/);
 assert.match(N.markdown(n,[]),/Chart unavailable: dataset missing/);
});

const batchDoc={schema:'fa-notebook-1',title:'Pipeline',cells:[
 {id:'a',kind:'code',source:'x = 42',language:'python',timeout:2000,asset:'d1'},
 {id:'note',kind:'text',source:'Intervening note'},
 {id:'b',kind:'code',source:'print(x)',language:'python',timeout:2000,asset:null},
 {id:'c',kind:'code',source:'print(1)',language:'javascript',timeout:2000,asset:null}]};
test('run plan freezes exact code and input, skips non-code and preserves order',()=>{
 const d=structuredClone(batchDoc),a=structuredClone(asset),p=N.runPlan(d,[a],true);
 d.cells[0].source='changed';a.data.text='changed';
 assert.deepEqual(p.steps.map(s=>[s.id,s.index,s.execution]),[['a',1,'shared-python'],['b',3,'shared-python'],['c',4,'independent']]);
 assert.equal(p.steps[0].source,'x = 42');assert.equal(p.steps[0].input,asset.data.text);
 assert.equal(p.steps[1].input,'');assert.equal(N.runPlan(batchDoc,[asset],false).steps[0].execution,'independent');
 assert.throws(()=>N.runPlan(batchDoc,[],true));assert.throws(()=>N.runPlan({...batchDoc,cells:[]},[]));
 assert.throws(()=>N.runPlan(batchDoc,[{...asset,data:{...asset.data,text:'x'.repeat(65537)}}],true));
});
test('sequential execution records all successful observations and snapshots progress',async()=>{
 const p=N.runPlan(batchDoc,[asset],true),seen=[],progress=[];
 const r=await N.runSequence(p,async s=>{seen.push(s.id);return {status:'ok',stdout:s.id,duration:1}},undefined,entries=>progress.push(entries));
 assert.deepEqual(seen,['a','b','c']);assert.equal(r.status,'completed');assert.equal(r.verified,false);
 assert.deepEqual(r.entries.map(x=>x.observation.stdout),seen);assert.equal(progress[0][0].status,'running');
 assert.equal(r.entries[0].observation.execution,'shared-python');assert.equal(r.entries[2].observation.execution,undefined);
});
test('first failure stops later cells, thrown runner errors become recorded failure',async()=>{
 const p=N.runPlan(batchDoc,[asset],true),seen=[];
 const r=await N.runSequence(p,async s=>{seen.push(s.id);if(s.id==='b')throw Error('broken');return {status:'ok'}});
 assert.deepEqual(seen,['a','b']);assert.equal(r.status,'failed');assert.equal(r.entries[1].observation.error,'broken');assert.equal(r.entries[2].status,'not-run');
});
test('cancellation suppresses interrupted result and never starts remaining cells',async()=>{
 const p=N.runPlan(batchDoc,[asset],true),ctl=new AbortController(),seen=[];
 const r=await N.runSequence(p,async s=>{seen.push(s.id);ctl.abort();return {status:'ok',stdout:'stale'}},ctl.signal);
 assert.deepEqual(seen,['a']);assert.equal(r.status,'cancelled');assert.equal(r.entries[0].status,'cancelled');assert.equal(r.entries[0].observation,null);assert.equal(r.entries[1].status,'not-run');
});

const stamp='2026-12-14T00:00:00Z';
async function savedRun(doc=batchDoc,assets=[asset],shared=true,fn=async s=>({status:'ok',stdout:s.id})){
 const result=await N.runSequence(N.runPlan(doc,assets,shared),fn);
 return N.validateRun({...result,startedAt:stamp,finishedAt:stamp});
}
test('run archive survives JSON storage reload and preserves two distinct snapshots',async()=>{
 const a=await savedRun(),b=await savedRun(batchDoc,[asset],true,async s=>({status:'ok',stdout:s.id+' revised'}));
 let archive=P.create(P.empty(),'p','history',stamp);
 for(const [id,data] of [['r1',a],['r2',b]])archive=P.add(archive,'p',{id,kind:'notebook-run',name:id,date:stamp,data});
 let raw=null;const storage={setItem(k,v){raw=v},getItem(){return raw}};
 P.save(storage,archive);const restored=P.load(storage);
 assert.equal(restored.projects[0].items.length,2);assert.deepEqual(restored.projects[0].items.find(i=>i.id==='r1').data,a);
 assert.deepEqual(restored.projects[0].items.find(i=>i.id==='r2').data,b);
 assert.equal(N.compareRuns(a,b).counts.outcome,3);
});
test('shared prefix changes propagate to later cells but independent code is unaffected',async()=>{
 const a=await savedRun(),doc=structuredClone(batchDoc);doc.cells[0].source='x = 43';
 const b=await savedRun(doc),r=N.compareRuns(a,b);
 assert.deepEqual(r.rows[0].changes,['source']);assert.ok(r.rows[1].changes.includes('shared-prefix'));assert.equal(r.rows[2].category,'unchanged');
 assert.equal(r.rows[1].outputChanged,false);assert.equal(r.verified,false);
});
test('failed or cancelled runs cannot claim paired output on unexecuted cells',async()=>{
 const a=await savedRun(batchDoc,[asset],true,async()=>({status:'runtime',error:'failed'}));
 const r=N.compareRuns(a,a);assert.equal(r.counts.uncompared,2);assert.equal(r.rows[1].outputChanged,null);
 const b=structuredClone(a);b.entries[2]={...b.entries[0],id:'c',index:4};assert.throws(()=>N.validateRun(b));
 const c=structuredClone(a);c.status='completed';assert.throws(()=>N.validateRun(c));
 const d=structuredClone(a);d.verified=true;assert.throws(()=>N.validateRun(d));
});
test('comparison identifies added and removed cells, reversed direction and changed data',async()=>{
 const a=await savedRun(),d=structuredClone(batchDoc);d.cells.pop();d.cells.push({id:'new',kind:'code',language:'javascript',source:'print(2)',timeout:2000,asset:null});
 const b=await savedRun(d,[{...asset,data:{...asset.data,text:'x,y\n2,3\n'}}]);const r=N.compareRuns(a,b);
 assert.equal(r.counts.added,1);assert.equal(r.counts.removed,1);assert.ok(r.rows.find(x=>x.id==='a').changes.includes('input'));
 assert.equal(N.compareRuns(b,a).rows.find(x=>x.id==='c').category,'added');
});

test('numeric comparison pairs finite named JSON fields, ignores text and nested fields',()=>{
 const r=N.numericPairs('{"raw_gap_pp":30.89,"common_weight_gap_pp":23.05,"method":"A","nested":{"x":1}}','{"raw_gap_pp":28.19,"common_weight_gap_pp":24.79,"method":"B","nested":{"x":2}}');
 assert.deepEqual(r.map(x=>x.key),['common_weight_gap_pp','raw_gap_pp']);assert.ok(Math.abs(r[0].delta-1.74)<1e-10);assert.ok(Math.abs(r[1].delta+2.7)<1e-10);assert.deepEqual(N.numericPairs('not JSON','{}'),[]);assert.deepEqual(N.numericPairs('{"x":1e309}','{"x":1}'),[]);
});
