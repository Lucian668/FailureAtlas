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
