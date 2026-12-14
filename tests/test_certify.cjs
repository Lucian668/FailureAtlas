const test=require('node:test'),assert=require('node:assert/strict'),M=require('../website/labs/certify/model.js');
const p={dimension:3,depth:7,budget:4097,terms:[[-1,-1,-1],[4,0,0],[4,1,1],[-7,0,1],[2,2,-1]]};
test('same-budget reference and conserved volume',()=>{const s=M.study(p);assert.deepEqual(s.runs.map(r=>r.unknown/r.total),[.29736328125,.07763671875,.067779541015625]);for(const r of s.runs){assert.equal(r.safe+r.fail+r.unknown,r.total);assert.ok(r.evaluations<=p.budget)}});
test('invalid data and strict signs',()=>{assert.throws(()=>M.study({...p,terms:[[1,1,0]]}));assert.throws(()=>M.study({...p,code:'eval'}));assert.equal(M.run({...p,budget:1,terms:[[0,-1,-1]]}).cells[0].status,'unknown')});
test('radius bound and witness',()=>{const r=M.run({dimension:2,depth:6,budget:4097,terms:[[-1,-1,-1],[2,0,-1]]});const x=M.radius(r,[16,32]);assert.ok(x.lower<=.25&&x.upper>=.25);assert.ok(x.witness[0]>.5)});
test('half-open slice selects one side of shared boundary',()=>{const s=M.run({...p,depth:3,budget:100});const cells=M.slice(p,s,[s.grid/2]);assert.equal(cells.reduce((sum,q)=>sum+(q.u[0]-q.l[0])*(q.u[1]-q.l[1]),0),s.grid**2)});
