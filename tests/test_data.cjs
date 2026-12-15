const {test}=require('node:test'),assert=require('node:assert/strict'),D=require('../website/studio/data-model.js'),P=require('../website/studio/projects.js');
const cfg={truth:'truth',prediction:'prediction',split:'split',features:['region','temperature','signal'],seed:42,minSupport:12,penalty:.1,depth:2};
test('CSV quoting, CRLF, BOM and TSV',()=>{assert.deepEqual(D.parse('\ufeffa,b\r\n"x,y","line\n2"\r\n"a""b",3').rows,[['x,y','line\n2'],['a"b','3']]);assert.deepEqual(D.parse('a\tb\n1\t2','\t').rows,[['1','2']]);});
test('reject malformed and inconsistent tables',()=>{for(const x of ['a,a\n1,2','a,b\n1','a,b\n"x,1','a,b\n"x"y,1'])assert.throws(()=>D.parse(x));});
test('synthetic audit recovers coupled subgroup',()=>{const r=D.analyze(D.demo(),',',cfg);assert.equal(r.counts.eligible,480);assert.deepEqual(r.groups[0].rule,[{field:'region',op:'eq',value:'south'},{field:'temperature',op:'gt',value:27}]);assert.equal(r.groups[0].validation.n,33);assert.equal(r.groups[0].validation.mae,19);assert.equal(r.groups[0].status,'positive');assert.equal(r.metrics.validation.mae,5.88125);});
test('validation outcomes never influence selection, threshold or score',()=>{const original=D.analyze(D.demo(),',',cfg);const changed=D.demo().split('\n').map(l=>{if(l.startsWith('validation,')){const a=l.split(',');a[5]=a[4];return a.join(',');}return l;}).join('\n');const r=D.analyze(changed,',',cfg);const freeze=g=>({rule:g.rule,score:g.score,discovery:g.discovery});assert.deepEqual(r.groups.map(freeze),original.groups.map(freeze));assert(r.groups.every(g=>g.status!=='positive'));});
test('invalid outcome is excluded; missing feature stays in complement',()=>{const table=D.parse('split,region,temperature,signal,truth,prediction\ndiscovery,a,1,1,1,5\ndiscovery,a,2,2,1,4\ndiscovery,,3,3,1,1\ndiscovery,b,4,4,1,1\nvalidation,a,5,5,2,3\nvalidation,b,6,6,2,NA');const p=D.prepare(table,{...cfg,minSupport:2});assert.equal(p.excluded,1);const s=D.groupStats(p.discovery,[{field:'region',op:'eq',value:'a'}],table.headers);assert.deepEqual(s,{n:2,rest:2,coverage:.5,mae:3.5,complementMAE:0,excess:3.5});});
test('seeded row split reproducible, disjoint, complete',()=>{const t=D.parse(D.demo());const c={...cfg,split:null};const a=D.prepare(t,c),b=D.prepare(t,c);assert.deepEqual(a.discovery.map(r=>r.id),b.discovery.map(r=>r.id));assert.equal(a.discovery.length,288);assert.equal(new Set([...a.discovery,...a.validation].map(r=>r.id)).size,480);});
test('no outcome leakage through feature selection',()=>{for(const field of ['truth','prediction','split'])assert.throws(()=>D.analyze(D.demo(),',',{...cfg,features:[field]}));});
test('support check marks small validation group',()=>{const text=D.demo().split('\n').filter(l=>!l.startsWith('validation,')||l.includes(',south,')).join('\n');const r=D.analyze(text,',',cfg);assert.equal(r.groups[0].status,'positive');const sparse=D.demo().split('\n').filter((l,i)=>!l.startsWith('validation,')||i<250).join('\n');const q=D.analyze(sparse,',',cfg);assert(q.groups.every(g=>g.status==='insufficient'));});
test('one condition option and no-error results',()=>{const r=D.analyze(D.demo(),',',{...cfg,depth:1});assert(r.groups.every(g=>g.rule.length===1));const text=D.demo().split('\n').map((l,i)=>i&&l?l.split(',').slice(0,5).concat(l.split(',')[4]).join(','):l).join('\n');assert.deepEqual(D.analyze(text,',',cfg).groups,[]);});
test('replay verifies and archive rejects tampering',()=>{const r=D.report(D.demo(),',',cfg);assert.deepEqual(D.verify(r),r);const x={id:'a',name:'audit',kind:'data',date:'2026-12-14T00:00:00Z',data:r};assert.deepEqual(P.item(x).data,r);r.result.groups[0].validation.mae=0;assert.throws(()=>P.item(x));});
test('CSV escape malicious formulas and preserve numeric values',()=>{const t=D.parse('a,b\n=1+1,-3');const csv=D.exportRows(t,[{id:1,raw:t.rows[0],loss:0}]);assert(csv.includes('"\'=1+1","-3"'));});

const pairConfig={id:'id',truth:'truth',baseline:'baseline',candidate:'candidate',group:'group',mode:'classification',tolerance:0};
const pairCSV='id,truth,baseline,candidate,group\ns1,A,B,A,north\ns2,A,A,B,north\ns3,B,A,A,south\ns4,B,B,B,south\ns5,A,A,,south\ns6,A,B,A,south\n';
test('paired transitions reconcile denominators and net failures',()=>{
 const r=D.pairedAudit(pairCSV,',',pairConfig),s=r.summary;
 assert.equal(r.total,6);assert.equal(s.n,5);assert.deepEqual(s.counts,{'stable-correct':1,repaired:2,introduced:1,persistent:1});
 assert.equal(s.baseErrors,3);assert.equal(s.candidateErrors,2);assert.equal(s.deltaRate,-.2);assert.equal(s.deltaLoss,-.2);assert.deepEqual(r.excluded,[{id:'s5',row:5,reason:'candidate'}]);
 assert.equal(r.groups.reduce((a,g)=>a+g.n,0),5);assert.equal(r.samples.find(x=>x.id==='s3').status,'persistent');
});
test('paired identity rejects duplicates and missing IDs even if outcomes invalid',()=>{
 for(const extra of ['s1,A,,B,north\n',',A,A,A,north\n'])assert.throws(()=>D.pairedAudit(pairCSV+extra,',',pairConfig),/sample ID/);
 assert.throws(()=>D.pairedAudit(pairCSV,',',{...pairConfig,candidate:'truth'}));
});
test('regression tolerance includes boundary and distinguishes loss from transitions',()=>{
 const r=D.pairedAudit('id,truth,baseline,candidate,group\n1,0,2,1,g\n2,0,1,2,g\n3,0,3,4,g\n4,0,0,1,g\n5,0,NA,1,g\n',',',{...pairConfig,mode:'regression',tolerance:1});
 assert.deepEqual(r.summary.counts,{'stable-correct':1,repaired:1,introduced:1,persistent:1});assert.equal(r.summary.deltaRate,0);assert.equal(r.summary.deltaLoss,.5);assert.equal(r.excluded.length,1);
});
test('paired archive round trip rechecks source and report, CSV includes stable IDs',()=>{
 const r=D.pairedReport(pairCSV,',',pairConfig),stamp='2026-12-14T00:00:00Z';let a=P.create(P.empty(),'paired-project','paired',stamp);
 a=P.add(a,'paired-project',{id:'witness',kind:'paired',name:'Audit',date:stamp,data:r});
 let raw;const storage={getItem:()=>raw,setItem:(_,v)=>{raw=v;}};P.save(storage,a);assert.deepEqual(P.load(storage).projects[0].items[0].data,r);
 const bad=JSON.parse(JSON.stringify(r));bad.result.summary.counts.repaired++;assert.throws(()=>D.verifyPaired(bad));
 assert.match(D.exportPaired(r.result),/"s1","1","north","A","B","A","1","0","-1","repaired"/);
});

const shiftCfg={stratum:'stratum',nA:'n_a',errorsA:'errors_a',nB:'n_b',errorsB:'errors_b',minSupport:10,minCoverage:.8};
const shiftCSV='stratum,n_a,errors_a,n_b,errors_b\nlow,80,8,20,4\nhigh,20,10,80,48\nA-only,10,3,0,0\nB-only,0,0,10,8\n';
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-12,`${a} != ${b}`);
test('shift decomposition closes exactly on common support and full gap',()=>{
 const r=D.shiftAudit(shiftCSV,',',shiftCfg);
 assert.equal(r.support.gate,'pass');assert.equal(r.support.strata,2);
 near(r.support.coverageA,100/110);near(r.support.coverageB,100/110);
 near(r.fullGap,39/110);near(r.commonGap,.34);near(r.composition,.24);near(r.conditional,.1);
 near(r.supportRemainder,39/110-.34);near(r.residual,0);
 near(r.standardB-r.standardA,r.conditional);near(r.composition+r.conditional+r.supportRemainder,r.fullGap);
 for(const k of ['baselineWeights','candidateWeights','equalStrata','symmetricWeights'])near(r.alternatives[k],.1);
});
test('swap domains reverses every component and swaps reference weights',()=>{
 const a=D.shiftAudit(shiftCSV,',',shiftCfg),b=D.shiftAudit(shiftCSV,',',{...shiftCfg,nA:'n_b',errorsA:'errors_b',nB:'n_a',errorsB:'errors_a'});
 for(const k of ['fullGap','commonGap','composition','conditional','supportRemainder'])near(a[k],-b[k]);
 near(a.alternatives.baselineWeights,-b.alternatives.candidateWeights);
});
test('coverage gate and missing support do not invent rates or decomposition',()=>{
 const r=D.shiftAudit(shiftCSV,',',{...shiftCfg,minCoverage:.95});assert.equal(r.support.gate,'insufficient');
 const x=D.shiftAudit(shiftCSV,',',{...shiftCfg,minSupport:81});assert.equal(x.support.gate,'insufficient');
 assert.equal(x.commonGap,null);assert.equal(x.conditional,null);assert.equal(x.alternatives,null);
 assert.equal(x.strata[2].rateB,null);assert.equal(x.strata[3].rateA,null);
});
test('invalid aggregate counts and duplicate stratum IDs reject entire report',()=>{
 for(const row of ['low,1,0,1,0','bad,1,2,1,0','bad,1.5,0,1,0','bad,1,,1,0','bad,0,0,0,0'])assert.throws(()=>D.shiftAudit(shiftCSV+row+'\n',',',shiftCfg));
});
test('shift reports re-compute on project load and reject tampering',()=>{
 const r=D.shiftReport(shiftCSV,',',shiftCfg),stamp='2026-12-16T00:00:00Z';let a=P.create(P.empty(),'shift-project','shift',stamp);
 a=P.add(a,'shift-project',{id:'shift-evidence',kind:'shift',name:'Audit',date:stamp,data:r});
 let raw;const storage={getItem:()=>raw,setItem:(_,v)=>{raw=v;}};P.save(storage,a);assert.deepEqual(P.load(storage).projects[0].items[0].data,r);
 const b=JSON.parse(JSON.stringify(r));b.result.conditional+=.01;assert.throws(()=>D.verifyShift(b));assert.match(D.exportShift(r.result),/"A-only"/);
});

test('fixed-support omission matches independent full re-computation',()=>{
 const report=D.shiftReport(shiftCSV,',',shiftCfg),r=D.shiftSensitivity(report);
 assert.equal(r.counts.supported,2);assert.equal(r.counts.estimable,2);assert.equal(r.counts.passing,0);
 for(const x of r.cases){
  const reduced=shiftCSV.split('\n').filter(l=>!l.startsWith(x.omitted+',')).join('\n'),direct=D.shiftAudit(reduced,',',shiftCfg);
  for(const k of ['commonGap','composition','conditional'])near(x[k],direct[k]);
  near(x.coverageA,x.nA/report.result.totals.nA);near(x.coverageB,x.nB/report.result.totals.nB);
 }
 near(r.ranges.conditional.min,.1);near(r.ranges.conditional.max,.1);assert.equal(r.passingRanges.conditional,null);
 assert.match(D.exportShiftSensitivity(r),/"low"/);
});
test('omission sign changes are visible even when overall conditional gap is positive',()=>{
 const csv='stratum,n_a,errors_a,n_b,errors_b\nx,40,4,40,24\ny,40,20,40,12\nz,20,8,20,12\n';
 const r=D.shiftSensitivity(D.shiftReport(csv,',',{...shiftCfg,minCoverage:.5}));
 near(r.baseline.conditional,.16);assert.equal(r.counts.signChanged,1);assert.equal(r.counts.passingSignChanged,1);
 assert.equal(r.ranges.conditional.minOmitted,'x');near(r.ranges.conditional.min,-.06666666666666667);
});
test('one supported stratum deletion is non-estimable; archived report stays unchanged',()=>{
 const csv='stratum,n_a,errors_a,n_b,errors_b\nx,40,4,40,24\ny,0,0,30,10\n';
 const report=D.shiftReport(csv,',',shiftCfg),before=JSON.stringify(report),r=D.shiftSensitivity(report);
 assert.equal(r.counts.estimable,0);assert.equal(r.cases[0].conditional,null);assert.equal(r.ranges.conditional,null);assert.equal(JSON.stringify(report),before);
 assert.deepEqual(D.verifyShift(report),report);
});
