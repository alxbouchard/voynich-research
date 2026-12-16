'use strict';
// Direct witnesses for exact deposits, using the previously fixed ink model.
// Charge is normalized to one. Flow per mm is shown in units of q0.
const I = require('../ink.js');
const assert = require('node:assert/strict');
const {writeFileSync,readFileSync} = require('node:fs');
const {join} = require('node:path');

const D=60, C=I.q0*D, v0=5, vmin=1, vmax=10;
const r=Math.exp(-20/D), d=1-r;
const m=I.demand(vmax)/I.q0, M=I.demand(vmin)/I.q0;
const limits={
  no_recharge_mm: -D*Math.log(d/(1-1/M))-20,
  full_late_mm: -D*Math.log(d*m/(1-m))-20,
  budget_mm: -D*Math.log(d)-20
};
const lengths=[30,40,60], modes=['none','early','late','both','partial_late'];
function close(x,y,tol=1e-9){
  assert.ok(Number.isFinite(x)&&Math.abs(x-y)<=tol,'Expected '+y+', got '+x);
}
function checkFile(name,content){
  const dst=join(__dirname,name);
  if(process.argv.includes('--write'))writeFileSync(dst,content);
  else assert.equal(readFileSync(dst,'utf8'),content);
}
function target(j,s){
  return Math.exp(-((j===2?20:0)+s)/D);
}
function additions(mode){
  switch(mode){
    case 'none':return [0,0,0];
    case 'early':return [0,d,0];
    case 'late':return [0,0,2*d];
    case 'both':return [0,d,d];
    case 'partial_late':return [0,0,d];
    default:throw new RangeError(mode);
  }
}
function relative(j,mode,s){
  const a=additions(mode);
  const offset=j===0?0:j===1?a[1]-d:a[1]+a[2]-d;
  const u=target(j,s),v=u+offset;
  // The same local deposit forces an exact speed if the supply is positive.
  const denom=I.q0*u/(2*I.P.h*v)-I.b;
  return {u,v,speed:v>0&&denom>0?I.a/denom:NaN};
}
// The required speed is monotone on a path, since the offset is constant.
function permitted(j,mode,L){
  return [0,L].every(s=>{
    const {v,speed}=relative(j,mode,s);
    return v>0&&v<=1+1e-12&&speed>=vmin-1e-12&&speed<=vmax+1e-12;
  });
}
function possible(mode,L){return [20,20,L].every((n,j)=>permitted(j,mode,n));}
function elapsed(j,mode,L){
  const a=relative(j,mode,0),b=relative(j,mode,L);
  return (C*Math.log(a.v/b.v)/(2*I.P.h)-I.b*L)/I.a;
}
// Second implementation: integrate only given local speeds and additions,
// directly in microlitres. The velocity is the only input from the inverse.
function forward(initial,L,speedAt,n=8){
  const steps=L*10, ds=0.1/n;
  let vol=initial,t=0,lo=Infinity,hi=-Infinity;
  const cells=[];
  const rate=(y,v)=>-2*0.005*(0.16*0.2*0.063*0.000005*1e6/(0.0038*v)+5.55*0.05)*y/C;
  for(let k=0;k<steps;k++){
    const before=vol;
    for(let i=0;i<n;i++){
      const x=(k*n+i)*ds;
      const l=speedAt(x),c=speedAt(x+ds/2),h=speedAt(x+ds);
      lo=Math.min(lo,l,c,h);hi=Math.max(hi,l,c,h);
      assert.ok(lo>=vmin-1e-12&&hi<=vmax+1e-12);
      const f1=rate(vol,l),f2=rate(vol+ds*f1/2,c);
      const f3=rate(vol+ds*f2/2,c),f4=rate(vol+ds*f3,h);
      vol+=ds*(f1+2*f2+2*f3+f4)/6;
      t+=ds*(1/l+4/c+1/h)/6;
      assert.ok(vol>0&&vol<=C+1e-12);
    }
    cells.push((before-vol)/(I.q0*0.1));
  }
  return {vol,t,cells,lo,hi};
}
function verify(mode,L){
  assert.ok(possible(mode,L));
  let vol=C,total=0,time=0,maxGap=0;
  const add=additions(mode);
  const parts=[20,20,L].map((len,j)=>{
    vol+=C*add[j];
    close(vol/C,relative(j,mode,0).v);
    if(add[j]>0 && mode!=='partial_late')close(vol/C,1);
    if(add[j]>0 && mode==='partial_late')assert.ok(vol<C);
    const f=forward(vol,len,s=>relative(j,mode,s).speed);
    const ref=I.stroke(C*target(j,0),C,v0,len,len*10);
    let gap=0;
    f.cells.forEach((q,k)=>{
      gap=Math.max(gap,Math.abs(q-ref.bins[k]));
      total+=q*0.1*I.q0;
    });
    close(gap,0);
    close(f.vol/C,relative(j,mode,len).v);
    close(f.t,elapsed(j,mode,len));
    vol=f.vol;time+=f.t;
    maxGap=Math.max(maxGap,gap);
    return f;
  });
  close((vol+total)/C,1+add[1]+add[2]);
  close(total/C,1+d-target(2,L));
  return {vol,total,time,maxGap,parts};
}
const fmt=x=>Number.isFinite(x)?x.toFixed(10):'';
function run(){
  // Bracket both exact velocity boundaries. Speed exactly at a bound is allowed.
  for(const [mode,key] of [['none','no_recharge_mm'],['late','full_late_mm'],['both','full_late_mm']]){
    assert.ok(possible(mode,limits[key]));
    assert.ok(possible(mode,limits[key]-1e-6));
    assert.ok(!possible(mode,limits[key]+1e-6));
  }
  close(1+d-target(2,limits.budget_mm),1);
  assert.ok(target(2,limits.budget_mm+1e-6)<d);
  const rows=['third_mm,history,exact_fit,third_end_required_mm_s,second_seconds,third_seconds,contact_seconds,added_at_first_uL,added_at_second_uL,final_uL,max_error_q0'];
  const bins=['third_mm,history,stroke,from_mm,to_mm,speed_at_mid_mm_s,deposited_in_q0'];
  const mass=['third_mm,total_as_fraction_C,min_added_fraction_C_by_conservation,drop_to_one_C_fraction'];
  let n=0,maxGap=0;
  for(const L of lengths){
    const used=1+d-target(2,L);
    mass.push([L,fmt(used),fmt(Math.max(0,used-1)),fmt(Math.max(0,1-1/used))].join(','));
    for(const mode of modes){
      const ok=possible(mode,L);
      const out=ok?verify(mode,L):null;
      const t=relative(2,mode,L);
      const add=additions(mode);
      if(ok){
        maxGap=Math.max(maxGap,out.maxGap);
        out.parts.forEach((f,j)=>f.cells.forEach((q,k)=>{
          bins.push([L,mode,j+1,(k/10).toFixed(1),((k+1)/10).toFixed(1),
            fmt(relative(j,mode,(k+0.5)/10).speed),fmt(q)].join(','));
          n++;
        }));
      }
      const tail=out?[out.parts[1].t,out.parts[2].t,out.time,C*add[1],C*add[2],out.vol].map(fmt):Array(6).fill('');
      rows.push([L,mode,+ok,fmt(t.speed),...tail,out?out.maxGap.toExponential(4):''].join(','));
    }
    // The fixed-speed negative and positive controls from the previous note.
    const high=I.stroke(r*C,C,5,L,L*10);
    const low=I.stroke((r-d)*C,C,5,L,L*10);
    close(low.used/high.used,2-Math.exp(1/3));
    assert.ok(high.used>low.used);
    close(high.used,I.stroke((r-d+d)*C,C,5,L,L*10).used);
  }
  checkFile('exact.csv',rows.join('\n')+'\n');
  checkFile('profiles.csv',bins.join('\n')+'\n');
  checkFile('mass.csv',mass.join('\n')+'\n');
  console.log({C,r,d,m,M,limits,points:n,maxGap});
  console.log(rows.join('\n'));
}
if(require.main===module) run();
module.exports={I,D,C,r,d,m,M,lengths,limits,vmin,vmax,possible,target,relative,additions,verify,elapsed,forward,checkFile,close};
