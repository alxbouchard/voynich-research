'use strict';
// Linear two-compartment falsification example. No claims of calibration.
const assert=require('node:assert/strict');
const {I,C,close,checkFile}=require('./continuation');
const p=1/3, rate=Math.log(2)/5, speed=5, k=I.demand(speed)*speed/C;
const total=([x,y])=>p*x+(1-p)*y;
// Compute exp(A t) as the sum of the two spectral projectors.
function move([x,y],time,lambda,touch) {
  const a=-(1-p)*lambda-(touch?k:0)/p,b=(1-p)*lambda,c=p*lambda,d=-p*lambda;
  const m=(a+d)/2,h=Math.hypot((a-d)/2,Math.sqrt(b*c));
  if(h===0)return [x,y];
  const up=m+h,lo=m-h;
  const g=(Math.exp(up*time)-Math.exp(lo*time))/(2*h);
  return [x*Math.exp(lo*time)+g*((a-lo)*x+b*y),
          y*Math.exp(lo*time)+g*(c*x+(d-lo)*y)];
}
// Independent ODE integration in microlitres. Track wet deposition separately.
function integrate([u,v],time,lambda,touch) {
  const right=([a,b])=>{
    const transfer=lambda*(p*b-(1-p)*a);
    const dep=touch?I.q0*speed*a/(p*C):0;
    return [transfer-dep,-transfer,dep];
  };
  const shift=(x,y,m)=>x.map((n,j)=>n+m*y[j]);
  const n=Math.ceil(time*400),dt=n?time/n:0;
  let w=[p*C*u,(1-p)*C*v,0];
  for(let i=0;i<n;i++){
    const a=right(w),b=right(shift(w,a,dt/2)),c=right(shift(w,b,dt/2)),d=right(shift(w,c,dt));
    w=w.map((z,j)=>z+dt*(a[j]+2*b[j]+2*c[j]+d[j])/6);
    assert.ok(w.every(z=>z>=-1e-13)&&w[0]<=p*C+1e-12&&w[1]<=(1-p)*C+1e-12);
  }
  return [w[0]/(p*C),w[1]/((1-p)*C),w[2]/C];
}
function checked(state,time,lambda,touch){
  const dest=move(state,time,lambda,touch);
  const v=integrate(state,time,lambda,touch);
  dest.forEach((a,j)=>close(a,v[j]));
  close(total(dest)+v[2],total(state));
  if(!touch)close(total(dest),total(state));
  return dest;
}
function run(label,lambda,delay,refill){
  const seg=(s,L)=>checked(s,L/speed,lambda,true);
  const start=seg([1,1],20);
  const near=seg(start,4.9);
  const pre=seg(near,0.1);
  close(total(pre),total(seg([1,1],25)));
  const lifted=checked(pre,delay,lambda,false);
  if(lambda===rate&&delay===5)close(lifted[1]-lifted[0],(pre[1]-pre[0])/2);
  const post=refill?[1,1]:lifted;
  const next=seg(post,0.1);
  const end=seg(next,4.9);
  const added=total(post)-total(pre);
  const amountBefore=total(start)-total(pre), amountAfter=total(post)-total(end);
  const localBefore=total(near)-total(pre),localAfter=total(post)-total(next);
  close(total(end)+amountAfter+amountBefore+(1-total(start)),1+added);
  return {label,delay,before_uL:amountBefore*C,after_uL:amountAfter*C,
    ratio_5mm:amountAfter/amountBefore,ratio_point1mm:localAfter/localBefore,
    tip_pre:pre[0],tip_post:post[0],upper_pre:pre[1],upper_post:post[1],
    total_pre:total(pre),total_post:total(post),added_uL:added*C};
}
function test(){
  const a=run('rest',rate,5,false), b=run('no_exchange',0,5,false),
        c=run('no_rest',rate,0,false),d=run('full_top_up',rate,5,true);
  for(const z of [a,b,c])close(z.added_uL,0);
  assert.ok(b.ratio_5mm<1&&c.ratio_5mm<1&&d.ratio_5mm>1&&d.added_uL>0);
  assert.ok(a.ratio_5mm>1&&a.ratio_point1mm>1&&a.tip_post>a.tip_pre&&a.upper_post<a.upper_pre);
  close(b.tip_pre,b.tip_post);
  close(c.tip_pre,c.tip_post);
  close(a.total_pre,a.total_post);
  const rows=[Object.keys(a).join(','),...[a,b,c,d].map(z=>Object.values(z).map(
    x=>typeof x==='number'?x.toFixed(10):x).join(','))];
  console.log(rows.join('\n'));
  checkFile('rest.csv',rows.join('\n')+'\n');
}
if(require.main===module)test();
module.exports={move,total,run,integrate,checked,p,rate,speed,k};
