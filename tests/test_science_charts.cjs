const test=require('node:test'),assert=require('node:assert/strict'),C=require('../website/studio/science-charts.js'),N=require('../website/studio/notebook-model.js');
const d={text:'x,y,region,z\n1,4,a,8\n2,3,a,8\n3,2,b,8\n4,1,b,8\n,2,b,8\n5,,b,8\n',delimiter:','};
test('scatter preserves source row indices and paired exclusion',()=>{const r=C.analyze(d,{chartType:'scatter',column:'x',secondary:'y'});assert.equal(r.n,4);assert.equal(r.excluded,2);assert.equal(r.r,-1);assert.deepEqual(r.points.map(p=>p.row),[1,2,3,4]);});
test('correlation matrix uses pairwise complete data; constant is undefined',()=>{const r=C.analyze(d,{chartType:'correlation',fields:['x','y','z']});assert.equal(r.matrix[0][1].n,4);assert.equal(r.matrix[0][2].n,5);assert.equal(r.matrix[0][2].r,null);assert.deepEqual(r.matrix[0][1],r.matrix[1][0]);});
test('box plot quantiles, Tukey whiskers and source outliers',()=>{const r=C.analyze({text:'x,g\n1,a\n2,a\n3,a\n4,a\n100,a\n9,b\n',delimiter:','},{chartType:'box',column:'x',secondary:'g'});assert.deepEqual([r.groups[0].q1,r.groups[0].median,r.groups[0].q3,r.groups[0].high],[2,3,4,4]);assert.equal(r.groups[0].outliers[0].row,5);assert.equal(r.groups[1].median,9);});
test('strict configuration and limits',()=>{assert.throws(()=>C.config({chartType:'invalid'}));assert.throws(()=>C.config({chartType:'correlation',fields:['x','x']}));assert.throws(()=>C.analyze(d,{chartType:'scatter',column:'x',secondary:'missing'}));assert.throws(()=>C.analyze({text:'x,g\n'+Array.from({length:13},(_,i)=>`${i},g${i}`).join('\n'),delimiter:','},{chartType:'box',column:'x',secondary:'g'}));});
test('backwards compatible snapshots and new chart settings',()=>{const a={id:'c',kind:'chart',source:'',asset:'a',column:'x'};assert.deepEqual(N.cell(a),a);const b={...a,chartType:'scatter',secondary:'y'};assert.deepEqual(N.cell(b),b);assert.match(N.markdown({schema:'fa-notebook-1',title:'Test',cells:[b]},[{id:'a',name:'data',kind:'dataset',data:d}]),/"r": -1/);});
test('quantile interpolates and Pearson rejects constant and singleton',()=>{assert.equal(C.quantile([1,2,3,4],.25),1.75);assert.equal(C.pearson([{x:1,y:2}]),null);assert.equal(C.pearson([{x:1,y:2},{x:1,y:3}]),null);});

test('paired difference retains complete pairs, orientation and sample-SD descriptive limits',()=>{
 const r=C.analyze(d,{chartType:'difference',column:'x',secondary:'y'});assert.equal(r.n,4);assert.equal(r.excluded,2);assert.equal(r.mean,0);assert.equal(r.sd,Math.sqrt(20/3));assert.equal(r.lower,-1.96*r.sd);assert.equal(r.upper,1.96*r.sd);assert.deepEqual(r.points.map(p=>[p.row,p.x,p.y]),[[1,2.5,3],[2,2.5,1],[3,2.5,-1],[4,2.5,-3]]);
 const flip=C.analyze(d,{chartType:'difference',column:'y',secondary:'x'});assert.deepEqual(flip.points.map(p=>p.y),r.points.map(p=>-p.y));assert.equal(flip.sd,r.sd);
 const single=C.analyze({text:'a,b\n1,2\n',delimiter:','},{chartType:'difference',column:'a',secondary:'b'});assert.equal(single.mean,1);assert.equal(single.sd,null);assert.equal(single.lower,null);assert.equal(single.upper,null);assert.throws(()=>C.analyze(d,{chartType:'difference',column:'x',secondary:'x'}),/distinct/);
});
test('publication snapshots recompute exact statistics and persist appearance',()=>{
 const a={id:'source1',name:'Source',kind:'dataset',data:{...d,schema:'fa-dataset-1'}},c={id:'chart1',kind:'chart',source:'',asset:a.id,column:'x',chartType:'difference',secondary:'y',figure:{title:'Paired differences',xLabel:'units',yLabel:'units',palette:'mono',width:900}};
 const p=C.publication(a,c);assert.deepEqual(C.verifyPublication(p),p);assert.deepEqual(N.cell(c),c);
 assert.throws(()=>C.verifyPublication({...p,result:{...p.result,mean:1}}),/recomputation mismatch/);
 assert.throws(()=>C.verifyPublication({...p,source:{...p.source,text:p.source.text.replace('1,4','1,5')}}),/recomputation mismatch/);
 assert.throws(()=>C.figureConfig({width:1}));assert.throws(()=>C.figureConfig({title:'a\nb'}));
 const h=C.analyze(d,{column:'x'});const {type,column,...hist}=h;assert.deepEqual(hist,N.histogram(d,'x'));
});
test('publication tables preserve numeric rows, undefined values and escape text',()=>{
 const r=C.analyze(d,{chartType:'difference',column:'x',secondary:'y'}),csv=C.csv(r);assert.equal(csv.split('\r\n').length,6);assert.ok(csv.includes('"1","1","4","2.5","3"'));
 const tex=C.latex(r);assert.ok(tex.includes('\\toprule'));assert.ok(tex.includes('\\bottomrule'));assert.ok(tex.includes('sample SD'));assert.ok(C.latex(C.analyze({text:'a,b\n1,2\n',delimiter:','},{chartType:'difference',column:'a',secondary:'b'})).includes('--'));
 const b=C.analyze({text:'x,g\n1,=SUM(1)\n2,a_b&c%\\end{tabular}\n',delimiter:','},{chartType:'box',column:'x',secondary:'g'});
 assert.ok(C.csv(b).includes("\"'=SUM(1)\""));assert.ok(C.latex(b).includes('a\\_b\\&c\\%\\textbackslash{}end\\{tabular\\}'));
});
test('archived publication figure has a recomputed grade and protects decision references',async()=>{
 const P=require('../website/studio/projects.js'),{webcrypto}=require('node:crypto'),date='2026-12-16T00:00:00Z';
 const a={id:'source1',name:'Source',kind:'dataset',data:{...d,schema:'fa-dataset-1'}},p=C.publication(a,{column:'x',chartType:'difference',secondary:'y'});
 let s=P.create(P.empty(),'p1','Test',date);s=P.add(s,'p1',{id:'fig1',date,name:'Figure',kind:'figure',data:p});
 assert.equal(P.cockpit(s.projects[0]).groups.find(g=>g.id==='analysis').count,1);
 const pkg=await P.evidencePackage(s.projects[0],date,webcrypto);assert.equal(pkg.manifest[0].grade,'recomputed-report');assert.deepEqual(await P.verifyPackage(pkg,webcrypto),pkg);
 assert.throws(()=>P.add(s,'p1',{id:'fig2',date,name:'Bad',kind:'figure',data:{...p,result:{...p.result,n:100}}}),/recomputation/);
 const n={id:'c',kind:'evidence',asset:'fig1',source:'Frozen figure'};assert.equal(N.asset(n,s.projects[0].items).id,'fig1');
});
