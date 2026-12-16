'use strict';
// Diagnostic after observing the 5 s rest example. See PREDICTION.md.
const assert=require('node:assert/strict');
const {I,C,checkFile,close}=require('./continuation');
const {move,total,run,integrate,checked,p,rate,speed,k}=require('./rest');
const delta=Math.sqrt((rate+k/p)**2-4*k*rate);
const fast=(rate+k/p+delta)/2, slow=rate*k/fast;
const cross=Math.log(fast/slow)/(fast-slow);
const init=checked([1,1],5,rate,true);
function rested(t){return checked(init,t,rate,false);}
function extra(t,s){
  const jump=(1-p)*(init[1]-init[0])*(-Math.expm1(-rate*t));
  return C*k*jump*(Math.exp(-slow*s)-Math.exp(-fast*s))/(fast-slow);
}
function value(state,t){
  return C*(total(state)-total(move(state,t,rate,true)));
}
function bisect(t){
  // Direct integration of both states, no use of eigenvalues or the closed form.
  const start=integrate([1,1],5,rate,true).slice(0,2);
  const after=integrate(start,t,rate,false).slice(0,2);
  const density=x=>integrate(after,x,rate,true)[0]-integrate(start,x,rate,true)[0];
  let l=0,h=20;
  assert.ok(density(l)>0&&density(h)<0);
  for(let j=0;j<40;j++){
    const mid=(l+h)/2;
    if(density(mid)>0)l=mid;else h=mid;
  }
  return (l+h)/2;
}
function extrapolate(a,b,c,noise=1e-12){
  if(![a,b,c,noise].every(Number.isFinite)||noise<0)throw new RangeError('bad values');
  if(Math.abs(b-a)<=2*noise||Math.abs(c-b)<=2*noise)return null;
  const ratio=(c-b)/(b-a);
  return ratio>0&&ratio<1?c+(c-b)*ratio:null;
}
function test(){
  const delays=[0,5,10,15], seeds=delays.map(rested);
  const rows=['from_mm,to_mm,zero_nL,rest5_nL,rest10_nL,rest15_nL,full_nL,forecast15_nL,rest5_minus_zero_nL,rest5_cumulative_excess_nL,tied_relative_error_pct'];
  const refills=[1,1], fmt=x=>x.toFixed(10);
  let max=0,maxpos=0,trough=0,troughpos=0,flips=0,previous=null;
  let error=0,acc=0;
  for(const delay of delays.slice(1)){
    close(bisect(delay),cross);
    close(extra(delay,0),0);
    // No addition: the end-to-end excess must vanish on complete drainage.
    close(extra(delay,2000),0);
    const u=rested(delay);
    close(value(u,2000),value(init,2000));
    close(value(refills,2000)-value(u,2000),C*(1-total(u)));
  }
  for(let j=0;j<20;j++){
    const [a,b,c,d,f]=[...seeds,refills].map(state=>{
      const start=checked(state,j,rate,true);
      const end=checked(start,1,rate,true);
      const nL=(total(start)-total(end))*C*1000;
      close(nL,1000*(value(state,j+1)-value(state,j)));
      return nL;
    });
    for(const [i,x] of [a,b,c,d].entries()){
      close(x-a,(extra(delays[i],j+1)-extra(delays[i],j))*1000);
      assert.ok(f>x);
    }
    const pred=extrapolate(a,b,c);
    assert.ok(pred!==null);
    error=Math.max(error,Math.abs(pred-d));
    close(pred,d);
    close((c-b)/(b-a),0.5);
    close((d-c)/(c-b),0.5);
    if(previous!==null&&(b-a)*previous<0)flips++;
    previous=b-a;
    acc+=b-a;
    close(acc,extra(5,j+1)*1000);
    if(b-a>max){max=b-a;maxpos=5*j;}
    if(b-a<trough){trough=b-a;troughpos=5*j;}
    const tolerance=100*Math.abs(b-a)/(b+a);
    rows.push([5*j,5*j+5,...[a,b,c,d,f,pred,b-a,acc,tolerance].map(fmt)].join(','));
  }
  assert.ok(flips===1&&trough<0&&max>0);
  assert.equal(extrapolate(1,1,1),null);
  assert.equal(extrapolate(1,1.1,1.15,0.06),null);
  // Both negative controls are equality between the same post-preparation path
  // with and without a lifted wait, not equality with a previous segment.
  const noExchange=run('no_exchange',0,5,false), withoutPause=run('none',0,0,false);
  close(noExchange.after_uL,withoutPause.after_uL);
  const single=wait=>{
    const first=I.pair(60,1,5,wait,25);
    close(first.time,10+wait);
    return I.stroke(first.pause.initial,C,5,5,50);
  };
  close(single(5).used,single(0).used);
  single(5).bins.forEach((q,i)=>close(q,single(0).bins[i]));
  checkFile('prediction.csv',rows.join('\n')+'\n');
  console.log({fast,slow,cross_s:cross,cross_mm:speed*cross,flips,max,maxpos,trough,troughpos,
    maxForecastError_nL:error,remainingExcessAt100mm_nL:acc,maximumExcess_nL:extra(5,cross)*1000});
}
if(require.main===module)test();
module.exports={fast,slow,cross,extra,rested,value,init,extrapolate};
