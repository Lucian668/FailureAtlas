const test=require('node:test'),assert=require('node:assert/strict'),D=require('../website/studio/discovery.js');
const oracle=async input=>{const a=D.parse(input),e=a.reduce((x,y)=>x+y,0),v=a.filter(x=>x>=0).reduce((x,y)=>x+y,0);return {verdict:e===v?'pass':'wrong',expected:String(e),actual:String(v)};};
test('reduces integer list to negative unit and replays',async()=>{const r=await D.reduce('8\n5 6 7 8 -32 9 0 4',oracle);assert.equal(r.input,'1\n-1\n');assert.equal(r.expected,'-1');assert.equal(r.actual,'0');assert(r.finalVerified&&r.locallyMinimal);assert(r.attempts<=r.budget);});
test('budget and no incorrect global minimality claim',async()=>{const r=await D.reduce('4 2 3 -99 8',oracle,{budget:3});assert.equal(r.attempts,3);assert.equal(r.stop,'budget');assert(!r.locallyMinimal);assert(r.finalVerified);});
test('baseline not reproduced',async()=>{const r=await D.reduce('2 1 2',oracle);assert.equal(r.stop,'not-reproduced');assert(!r.finalVerified);});
test('indeterminate is never treated as mismatch',async()=>{const r=await D.reduce('3 -1 2 3',async s=>D.parse(s).length===3?oracle(s):{verdict:'indeterminate'});assert.equal(r.input,'3\n-1 0 0\n');assert(!r.locallyMinimal);});
test('reject malformed structured inputs',()=>{for(const s of ['0','3 1 2','2 1.2 -1','2 1e3 2','1 1000001'])assert.throws(()=>D.parse(s));});
test('cancellation',async()=>{const c=new AbortController();c.abort();const r=await D.reduce('1 -1',oracle,{signal:c.signal});assert.equal(r.stop,'cancelled');assert.equal(r.attempts,0);});
