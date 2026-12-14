'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const M=require('../website/labs/ml/model.js');
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-10,`${a} != ${b}`);
function compare(a,b){if(typeof a==='number'){close(a,b);return;}if(a===null||typeof a!=='object'){assert.equal(a,b);return;}assert.deepEqual(Object.keys(a).sort(),Object.keys(b).sort());for(const k of Object.keys(a))compare(a[k],b[k]);}
test('small dimension exact values and monotonicity',()=>{close(M.dimension(0).accuracy,1);close(M.dimension(1).accuracy,.875);for(let d=1;d<=256;d++){const r=M.dimension(d);assert.ok(r.accuracy<=M.dimension(d-1).accuracy+1e-14);close(r.pmf.reduce((a,b)=>a+b,0),1)}});
test('shortcut population selection and stable tie rule',()=>{assert.equal(M.shift(.95,.1).testAccuracy,.1);assert.equal(M.shift(.75,0).selected,'signal');assert.equal(M.shift(.75,0).testAccuracy,.75)});
test('calibration preserves accuracy; true temperature minimizes scores',()=>{const r=M.calibration(2,2);close(r.gap,0);close(r.accuracy,.75);for(const t of [.25,.5,1,3,4]){const s=M.calibration(2,t);close(s.accuracy,r.accuracy);assert.ok(s.brier>r.brier&&s.nll>r.nll)}});
test('invalid input rejected',()=>{assert.throws(()=>M.dimension(-1));assert.throws(()=>M.dimension(257));assert.throws(()=>M.shift(NaN,.2));assert.throws(()=>M.calibration(1,0))});
test('cross-language population model parity',()=>{const py=process.env.PYTHON||'python';const cases=[['dimension',{d:0},[0]],['dimension',{d:1},[1]],['dimension',{d:32},[32]],['dimension',{d:256},[256]],['shift',{train:.95,test:.1},[.95,.1]],['shift',{train:.75,test:0},[.75,0]],['calibration',{scale:2,temp:1},[2,1]],['calibration',{scale:.25,temp:4},[.25,4]],['calibration',{scale:4,temp:.25},[4,.25]]];const out=JSON.parse(execFileSync(py,['-c','import json,sys; from failureatlas import ml; print(json.dumps([getattr(ml,m)(**p) for m,p in json.loads(sys.argv[1])]))',JSON.stringify(cases.map(([m,p])=>[m,p]))],{encoding:'utf8'}));cases.forEach(([m,p,args],i)=>compare(M[m](...args),out[i]));});

test('extreme positive logits use stable log loss',()=>close(M.calibration(4,.25).nll,3.725238913135367));
