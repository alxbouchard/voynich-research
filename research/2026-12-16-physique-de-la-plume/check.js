'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const I = require('./ink.js');
const {LENGTH:L,VREF:v0,N,q0} = I;
const near=(actual,target,tol=1e-9)=>{
  assert.ok(Number.isFinite(actual) && Math.abs(actual-target)<=tol,
    'expected '+actual+' within '+tol+' of '+target);
};
// An independent forward pass. RK4 in distance, with velocity supplied.
// No call to the model's inverse V(s), deposit, k(v), or analytic integral.
function forward(C,V,inSpeed,n,steps=8) {
  const ds = L/n/steps, volume = [V], bins = [];
  let time = 0;
  const derivative = (v,y) => -2*0.005*(0.16*(0.2*0.063*0.000005/0.0038)*1e6/v+5.55*0.05)*y/C;
  for(let i=0;i<n;i++) {
    for(let j=0;j<steps;j++) {
      const k=i*steps+j;
      const va=inSpeed(k*ds), vm=inSpeed((k+0.5)*ds), vb=inSpeed((k+1)*ds);
      const y1=derivative(va,V), y2=derivative(vm,V+y1*ds/2);
      const y3=derivative(vm,V+y2*ds/2), y4=derivative(vb,V+y3*ds);
      V+=ds*(y1+2*y2+2*y3+y4)/6;
      time+=ds*(1/va+4/vm+1/vb)/6;
      assert.ok(V>=0 && V<=C);
    }
    bins.push((volume[i]-V)/(q0*L/n));
    volume.push(V);
  }
  return {bins,volume,V,time};
}
const sum = xs=>xs.reduce((x,y)=>x+y,0);
const gap = (a,b)=>Math.max(...a.map((x,i)=>Math.abs(x-b[i])));
const rounded = x=>Number(x.toFixed(8));
const old = I.pair(30,0);
near(old.dip.used/(L*q0),1);
near(old.pause.used/(L*q0),0.5);
near(old.pause.end,0);
near(gap(old.pause.bins,Array.from({length:N},(_,i)=>i<N/2?1:0)),0);
near(gap(old.dip.bins,Array(N).fill(1)),0);
near(I.pair(60,0).added/(L*q0),1);
near(I.wf(5),0.8080263157894737,1e-12);
near(I.blot(2),3.0222275020084233,1e-12);
assert.throws(()=>I.wf(0), RangeError);
assert.throws(()=>I.blot(0), RangeError);
assert.throws(()=>I.mimic(20), /Too little/);
assert.throws(()=>I.mimic(30), /Speed outside/);
assert.throws(()=>I.pair(-1), RangeError);
assert.throws(()=>I.pair(20,1.1), RangeError);
assert.throws(()=>I.pair(20,0,5,-1), RangeError);
const rows = [];
for(const alpha of [0,0.15,1]) for(const mm of [30,60]) {
  const p = I.pair(mm,alpha);
  const ratio = p.pause.used/p.dip.used;
  if (alpha===1) near(ratio,Math.exp(-L/mm));
  if (mm===60 && alpha!==1) near(gap(p.dip.bins,p.pause.bins),0);
  const fast = I.pair(mm,alpha,v0,0.5);
  const slow = I.pair(mm,alpha,v0,10);
  near(slow.time-fast.time,9.5);
  for(const key of ['first','dip','pause']) near(gap(slow[key].bins,fast[key].bins),0);
  rows.push([mm,alpha,v0,p.capacity,p.added,p.dip.used,p.pause.used,ratio,gap(p.dip.bins,p.pause.bins)].map(rounded));
}
let cases=0;
for(const alpha of [0,0.15,1]) for(const mm of [10,20,25,30,35,40,45,50,55,60,70,75,80,90,100,120]) {
  for(const speed of [1,2,3,4,5,6,7,8,9,10]) {
    const x=I.pair(mm,alpha,speed), C=x.capacity;
    for(const z of [x.first,x.dip,x.pause]){
      assert.ok(z.end>=0 && z.initial<=C && z.used>=0 && z.used<=z.initial);
      const deposited=sum(z.bins)*L/N*q0;
      near((deposited+z.end)/C,z.initial/C);
      z.bins.forEach((f,j)=>{
        assert.ok(f>=-1e-10 && f<=I.demand(speed)/q0+1e-10);
        if(j) assert.ok(f<=z.bins[j-1]+1e-10);
      });
      // Splitting the same trajectory must not affect what remains.
      const a=I.stroke(z.initial,x.knee,speed,7.1,71);
      const b=I.stroke(a.end,x.knee,speed,12.9,129);
      near(gap(z.bins,[...a.bins,...b.bins]),0);
    }
    near((x.first.used+x.dip.used+x.dip.end-x.added)/C,1);
    near((x.first.used+x.pause.used+x.pause.end)/C,1);
    assert.ok(x.dip.used>=x.pause.used-1e-12);
    if (alpha===0) near(x.pause.used,Math.max(0,Math.min(C-L*I.demand(speed),L*I.demand(speed))));
    cases++;
  }
}
// First pass at 5 mm/s for both writers. Pass 2 starts from the RK4
// remainder for the lifted pen and full capacity for the dipped pen.
const b=I.mimic(60), {C}=b;
const f=forward(C,C,()=>v0,N);
const A=forward(C,C,()=>v0,N), B=forward(C,f.V,s=>b.at(s).v,N);
const fixed=forward(C,f.V,()=>v0,N);
near(B.time,b.seconds);
near(A.time,4);
near(f.V/C,b.start.low/C);
near(A.V/C,b.end.full/C);
near(B.V/C,b.end.low/C);
near((sum(B.bins)*q0*L/N+B.V)/C,f.V/C);
near((sum(A.bins)*q0*L/N+A.V)/C,1);
near(gap(A.bins,B.bins),0);
assert.ok(gap(A.bins,fixed.bins)>0.25);
for(let i=0;i<=N;i++){
  const t=b.at(L*i/N);
  near(t.full/C,A.volume[i]/C); near(t.low/C,B.volume[i]/C);
  near(t.rate/q0,(I.demand(t.v)/q0)*(t.low/C));
}
// Optional diagnostic: a constant velocity adjusted to give the same total
// is NOT the same profile. This calculation cannot replace the main check.
const meanSpeed=L/b.seconds;
const constB=forward(C,f.V,()=>meanSpeed,N);
near((A.V-C)/C,(constB.V-f.V)/C);
assert.ok(gap(A.bins,constB.bins)>0.01);
const profile=A.bins.map((a,i)=>[i*L/N,(i+1)*L/N,b.at((i+0.5)*L/N).v,a,B.bins[i],fixed.bins[i],constB.bins[i]].map(rounded));
const csv = (header,list)=>[header,...list.map(r=>r.join(','))].join('\n')+'\n';
const files={
  'cases.csv':csv('nominal_range_mm,alpha,speed_mm_s,charge_uL,added_uL,dip_used_uL,pause_used_uL,pause_over_dip,max_bin_gap_in_q0',rows),
  'profile.csv':csv('from_mm,to_mm,matched_speed_midpoint_mm_s,dip_in_q0,slowed_in_q0,unchanged_in_q0,constant_same_total_in_q0',profile)
};
for(const [name,content] of Object.entries(files)) {
  const file=path.join(__dirname,name);
  if(process.argv.includes('--write')) fs.writeFileSync(file,content);
  else assert.equal(fs.readFileSync(file,'utf8'),content);
}
console.log('PASS: '+cases+' budget cases, six scenarios, contact benchmarks, rejection cases, '+N+' independent RK4 bins.');
console.log({wf_mm:I.wf(5),r_mm:I.blot(2),uL:A.volume[0]-A.V,start_mm_s:b.start.v,end_mm_s:b.end.v,
  A_seconds:A.time,B_seconds:B.time,matchedGap:gap(A.bins,B.bins),unchangedGap:gap(A.bins,fixed.bins),
  meanSpeed,constantSameTotalGap:gap(A.bins,constB.bins)});
