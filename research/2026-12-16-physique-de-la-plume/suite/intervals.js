'use strict';
// Reachability by an interval of remaining volumes. Charge = 1.
// The observation is fixed; hypotheses receive no hidden trajectory.
const assert=require('node:assert/strict');
const {I,D,m,M,lengths,checkFile,close}=require('./continuation');
const cases=['none','early','late','both'];
const steps=[0,1,0.1], errors=[0,0.01,0.05,0.10], eps=2e-12;
const resets=mode=>[false,['early','both'].includes(mode),['late','both'].includes(mode)];
function observe(L,h,mode='early',speeds=[5,5,5]){
  assert.ok(cases.includes(mode));
  let charge=1;
  return [20,20,L].map((len,j)=>{
    if(resets(mode)[j])charge=1;
    const n=h===0?1:Math.round(len/h);
    const step=len/n;
    const stroke=I.stroke(charge*I.q0*D,I.q0*D,speeds[j],len,n);
    charge=stroke.end/(D*I.q0);
    return stroke.bins.map(q=>({h:step,y:q*step/D}));
  });
}
function meet(a,b,c,d){
  const x=Math.max(a,c),y=Math.min(b,d);
  if(x>y+eps)return null;
  return x<=y?[x,y]:[(x+y)/2,(x+y)/2];
}
// Remaining volume X in [l,u], deposit z in [lo,hi] and
// fraction removed in [a,b]. The projected feasible X set is [L,H].
// X - min(hi,bX) and X - max(lo,aX) are both increasing.
function project(range,cell,error,klo=m,khi=M){
  const {h,y}=cell;
  if(!range||!Number.isFinite(y)||!Number.isFinite(h)||y<0||h<=0||
      !Number.isFinite(error)||error<0||error>=1||
      !(khi>=klo&&klo>0&&Number.isFinite(khi)))throw new RangeError('Bad interval');
  const lo=y*(1-error),hi=y*(1+error);
  const a=-Math.expm1(-klo*h/D),b=-Math.expm1(-khi*h/D);
  const cut=meet(range[0],range[1],lo/b,hi/a);
  if(!cut)return null;
  const [l,u]=cut;
  return [Math.max(l-hi,l*(1-b)),Math.min(u-lo,u*(1-a))];
}
function track(data,mode,error=0,fixed=false,witness=false){
  if(!cases.includes(mode))throw new RangeError('unknown hypothesis');
  const reset=resets(mode);
  let range=[1,1];
  const chain=[];
  for(const [j,stroke] of data.entries()){
    if(reset[j])range=[1,1];
    const steps=[];
    for(const cell of stroke){
      const before=range;
      range=project(range,cell,error,fixed?1:m,fixed?1:M);
      if(!range)return null;
      if(witness)steps.push({before,cell,range});
    }
    if(witness)chain.push(steps);
  }
  if(!witness)return range;
  // Reconstruct one feasible initial reserve and speed for every cell by
  // walking backwards from the centre of the last reachable interval.
  let rem=(range[0]+range[1])/2;
  const path=[];
  for(let j=chain.length-1;j>=0;j--){
    if(j+1<chain.length&&reset[j+1]){
      close(rem,1);
      const end=chain[j].at(-1).range;
      rem=(end[0]+end[1])/2;
    }
    for(let k=chain[j].length-1;k>=0;k--){
      const {before,cell:{h,y}}=chain[j][k];
      const cut=meet(before[0],before[1],Math.max(rem*Math.exp((fixed?1:m)*h/D),rem+y*(1-error)),
        Math.min(rem*Math.exp((fixed?1:M)*h/D),rem+y*(1+error)));
      assert.ok(cut);
      const start=(cut[0]+cut[1])/2;
      const g=D/h*Math.log(start/rem);
      const speed=I.a/(I.q0*g/(2*I.P.h)-I.b);
      assert.ok(speed>=(fixed?5:1)-1e-8&&speed<=(fixed?5:10)+1e-8);
      const after=I.stroke(start*D*I.q0,D*I.q0,speed,h,1).end/(D*I.q0);
      close(rem,after);
      assert.ok(Math.abs(start-after-y)<=error*y+eps);
      path.push({j,k,h,y,speed,start,end:rem});
      rem=start;
    }
  }
  close(rem,1);
  return {range,path:path.reverse()};
}
const compatible=(cells,error,fixed=false)=>cases.filter(x=>!!track(cells,x,error,fixed,true));
function test(){
  const csv=['third_mm,bin_mm,error_pct,none,early,late,both,only_early_full,deposit_requires_addition_by_mass'];
  let fixedChecks=0,heldTruth=0;
  for(const L of lengths){
    for(const h of steps) {
      for (const truth of cases){
        const obs=observe(L,h,truth);
        assert.deepEqual(compatible(obs,0,true),[truth]);
        fixedChecks++;
        for(const speeds of [[5,5,5],[1,10,1],[10,1,10],[3.4,7.1,2.7]]){
          const series=observe(L,h,truth,speeds);
          for(const e of errors){
            assert.ok(track(series,truth,e,false,true));
            heldTruth++;
          }
        }
      }
      const data=observe(L,h);
      const total=data.flat().reduce((s,x)=>s+x.y,0);
      let prev=[];
      for(const e of errors){
        const ok=compatible(data,e);
        assert.ok(ok.includes('early')&&prev.every(x=>ok.includes(x)));
        prev=ok;
        const mass=total*(1-e)>1+eps;
        if(mass)assert.ok(!ok.includes('none'));
        csv.push([L,h||'stroke',Math.round(e*100),...cases.map(x=>+ok.includes(x)),+(ok.length===1),+mass].join(','));
      }
    }
  }
  for(const bad of [-1,1,NaN,Infinity])assert.throws(()=>project([1,1],{y:.5,h:20},bad));
  assert.throws(()=>track([], 'typo'));
  assert.equal(project([1,1],{y:1,h:5},0),null);
  checkFile('grid.csv',csv.join('\n')+'\n');
  console.log({fixedChecks,heldTruth});
  console.log(csv.join('\n'));
}
if(require.main===module)test();
module.exports={cases,steps,errors,resets,observe,project,track,compatible};
