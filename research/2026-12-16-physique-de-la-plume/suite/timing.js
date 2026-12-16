'use strict';
// Additional diagnosis, planned separately after exact.csv and grid.csv.
const assert=require('node:assert/strict');
const {I,C,D,r,d,m,M,lengths,target,verify,forward,close,checkFile}=require('./continuation');
const unit=I.q0/(2*I.P.h);
const fmt=x=>x.toFixed(10);
// Late-only top-up after matching path 2 without a refill. Units of C.
function windowFor(L){
  const u=target(2,L);
  return {min:Math.max(0,d+u*(1/M-1)),max:Math.min(2*d,d+u*(1/m-1))};
}
function need(j,z,s){
  const u=target(j,s),rest=u+z-d;
  return rest<=0?NaN:I.a/(unit*u/rest-I.b);
}
function fits(j,L,z){
  if(z<0||z>(j===2?2*d:d))return false;
  return [0,L].every(s=>{const v=need(j,z,s);return v>=1-1e-12&&v<=10+1e-12;});
}
function validate(j,L,z){
  assert.ok(fits(j,L,z));
  const f=forward((target(j,0)+z-d)*C,L,s=>need(j,z,s));
  const g=I.stroke(target(j,0)*C,C,5,L,L*10);
  f.cells.forEach((y,i)=>close(y,g.bins[i]));
  close(f.vol/C,target(j,L)+z-d);
  return f;
}
// Inverse from the duration in moving contact, length, and liquid consumed.
// For a proportional supply, Y = X * (1 - exp(-(aT + bL)/(D*unit))).
function initial(T,L,Y){
  if(![T,L,Y].every(Number.isFinite)||T<=0||L<=0||Y<0)throw new RangeError('bad inputs');
  return Y/(-Math.expm1(-(I.a*T+I.b*L)/(D*unit)));
}
function infer(T,e){
  const lo=Math.max(0,initial(T*(1+e),20,d)-r);
  const hi=Math.min(d,initial(T*(1-e),20,d)-r);
  if(lo>hi+1e-10)return null;
  return [Math.min(d,Math.max(0,lo)),Math.min(d,Math.max(0,hi))];
}
function test(){
  const late=['third_mm,lo_fraction_C,hi_fraction_C,lo_uL,hi_uL,min_by_total_only_fraction_C'];
  const times=['added_fraction_of_first_loss,T_s,error_pct,lo_fraction_of_first_loss,hi_fraction_of_first_loss'];
  const test30=verify('none',30);
  const ref=verify('early',30);
  const shifted=verify('partial_late',30);
  for(const L of lengths){
    const {min,max}=windowFor(L);
    assert.ok(min<d&&d<max);
    for(const z of [min,(min+max)/2,max,d])validate(2,L,z);
    assert.ok(!fits(2,L,max+1e-5));
    if(min>0)assert.ok(!fits(2,L,min-1e-5));
    else assert.ok(fits(2,L,0));
    const lower=Math.max(0,d-target(2,L));
    assert.ok(min>=lower);
    late.push([L,...[min,max,C*min,C*max,lower].map(fmt)].join(','));
  }
  for(const frac of [0,0.5,1]){
    const f=validate(1,20,d*frac);
    const reconstructed=initial(f.t,20,d);
    close(reconstructed,r+frac*d);
    for(const err of [0,0.05,0.1]){
      const [lo,hi]=infer(f.t,err);
      assert.ok(lo<=frac*d+1e-10&&frac*d<=hi+1e-10);
      for(const v of [lo,hi]){
        const g=validate(1,20,v);
        assert.ok(Math.abs(g.t-f.t)<=err*f.t+1e-9);
      }
      times.push([frac,fmt(f.t),Math.round(100*err),fmt(lo/d),fmt(hi/d)].join(','));
    }
  }
  // Non-constant speed, same length and time as 20 mm at 5 mm/s.
  for(const x of [r,r+d/2,1]) {
    let rem=x*C;
    for(const [l,v] of [[8,4],[12,6]])rem=I.stroke(rem,C,v,l).end;
    close(initial(4,20,x-rem/C),x);
  }
  // A known-duration, equal-volume pair does not distinguish supply on a plateau.
  const flat=I.pair(60,0);
  close(flat.dip.time,flat.pause.time);
  close(flat.dip.used,flat.pause.used);
  assert.ok(flat.dip.initial>flat.pause.initial);
  // Equal wall times and even equal stroke end times are possible
  // if lift and contact are not observed separately. Use a 5 s lift in the
  // undipped history before each path, then lengthen the other lifts.
  const unseen=[test30,ref,shifted].map(x=>({
    lifts:[1,2].map(j=>5+test30.parts[j].t-x.parts[j].t),
    touch:x.time,
  }));
  const wall=test30.time+10;
  for(const s of unseen){
    assert.ok(s.lifts.every(x=>x>=5-1e-10));
    close(s.touch+s.lifts[0]+s.lifts[1],wall);
  }
  assert.equal(infer(1,0),null);
  assert.equal(infer(12,0),null);
  assert.throws(()=>initial(0,20,d));
  checkFile('late.csv',late.join('\n')+'\n');
  checkFile('timing.csv',times.join('\n')+'\n');
  console.log(late.join('\n'));console.log(times.join('\n'));
  console.log({wall,unseen:JSON.stringify(unseen)});
}
if(require.main===module)test();
module.exports={windowFor,initial,infer,validate};
