'use strict';
const assert=require('node:assert/strict'),test=require('node:test'),M=require('../website/labs/model.js');
test('all three exact roots and singular point',()=>{assert.equal(M.newton(1,0).root,0);assert.equal(M.newton(-.5,Math.sqrt(3)/2).root,1);assert.equal(M.newton(-.5,-Math.sqrt(3)/2).root,2);assert.equal(M.newton(0,0).root,-1);});
test('conjugate symmetry away from numerical tie',()=>{for(const [x,y] of [[.1,.5],[-1,.5],[-2,.7]]){const a=M.newton(x,y),b=M.newton(x,-y);assert.equal(b.root,[0,2,1][a.root]);assert.equal(a.steps,b.steps);}});
test('stable fixed point and finite estimate',()=>{const r=M.logistic(2.8,.371,600,1000);assert.ok(Math.abs(r.samples.at(-1)-(1-1/2.8))<1e-12);assert.ok(Math.abs(r.lyapunov-Math.log(.8))<1e-12);});
test('zero derivative and invalid input',()=>{assert.equal(M.logistic(2,.5,0,1).lyapunov,-Infinity);assert.throws(()=>M.logistic(4.01,.5));});
test('minimum coin witness',()=>{const r=M.coins([4,3,1],100);assert.equal(r.amount,6);assert.equal(r.greedyCount,3);assert.equal(r.optimalCount,2);assert.equal(M.coins([1,3,4],5).amount,null);});
test('canonical examples within bounds and invalid inputs',()=>{assert.equal(M.coins([1,5,10,25],1000).amount,null);assert.throws(()=>M.coins([3,4],100));assert.throws(()=>M.coins([1,2],10001));});
