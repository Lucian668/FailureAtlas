'use strict';
// Synthetic population experiments; no training dataset or stochastic runtime.
const FailureML = (() => {
  function dimension(d) {
    if (!Number.isInteger(d) || d < 0 || d > 256) throw RangeError('d must be an integer in [0,256]');
    // Conditional on the query, mismatches to the two independent prototypes are iid Bin(d, 1/2).
    const pmf = [2 ** (-d)];
    for (let k=0;k<d;k++) pmf.push(pmf[k]*(d-k)/(k+1));
    let cdf=0, accuracy=0, tie=0;
    for(let k=0;k<=d;k++) {
      cdf += pmf[k]; // correct if X <= Y; tie if X = Y+1
      accuracy += pmf[k]*cdf;
      tie += pmf[k]*(pmf[k+1]??0);
    }
    return {dimension:d,accuracy:Math.min(1,accuracy+.5*tie),tie,mean:d/2,sd:Math.sqrt(d)/2,cv:d?1/Math.sqrt(d):null,pmf};
  }
  function shift(train,test) {
    if (![train,test].every(x=>Number.isFinite(x)&&x>=0&&x<=1)) throw RangeError('probability outside [0,1]');
    // Population risk minimization over two fixed, positively oriented stumps. Ties select signal.
    const signal=.75,selected=train>signal?'shortcut':'signal';
    return {train,test,signal,selected,trainAccuracy:Math.max(signal,train),testAccuracy:selected==='shortcut'?test:signal,invariantAccuracy:signal};
  }
  function calibration(scale,temp) {
    if (![scale,temp].every(x=>Number.isFinite(x)&&x>=.25&&x<=4)) throw RangeError('scale and temperature must be in [.25,4]');
    const groups=[.60,.75,.90].map((p,i)=>({truth:p,weight:[.25,.5,.25][i],confidence:1/(1+Math.exp(-scale/temp*Math.log(p/(1-p))))}));
    let accuracy=0,brier=0,nll=0,gap=0;
    for(const {truth:p,weight:w,confidence:q} of groups){accuracy+=w*p;brier+=w*(p*(1-q)**2+(1-p)*q*q);const z=scale/temp*Math.log(p/(1-p));nll+=w*((1-p)*z+Math.log1p(Math.exp(-z)));gap+=w*Math.abs(p-q);}
    return {scale,temp,groups,accuracy,brier,nll,gap};
  }
  return {dimension,shift,calibration};
})();
if(typeof module!=='undefined')module.exports=FailureML;
