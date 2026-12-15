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
