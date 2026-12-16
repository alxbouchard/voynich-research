'use strict';
// Sufficient inequalities only within the stated single-reservoir model.
const assert=require('node:assert/strict');
const {I,D,C,close,checkFile}=require('./continuation');
const tol=1e-9;
function flag(bounds){
  const {before,after,v1,v2}=bounds;
  const rows=[before,after,v1,v2];
  if(rows.some(r=>!Array.isArray(r)||r.length!==2||!r.every(Number.isFinite)||r[0]>r[1]))return false;
  return v1[0]>0&&v2[0]>=v1[1]&&after[0]>before[1]+tol;
}
const exact=(a,b,v,w)=>flag({before:[a,a],after:[b,b],v1:[v,v],v2:[w,w]});
function two(initial,knee,speeds) {
  const seg=[];
  let v=initial;
  for(const s of speeds){
    const p=I.stroke(v,knee,s,10,100);
    seg.push(...p.bins);
    v=p.end;
  }
  return {v,seg};
}
const mean=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
function run(){
  const scales=[x=>x,x=>-Math.expm1(-x),x=>Math.min(0.5,x)];
  const speeds=[1,3,5,10], pairs=speeds.flatMap(v=>speeds.map(w=>[v,w]));
  let n=0;
  for(const a of [0,0.15,1])for(const c of [30,60,100]){
    const cap=c*I.q0;
    for(const u of pairs)for(const v of pairs) {
      if(v[0]<u[0]||v[1]<u[1])continue;
      const x=two(cap,a*cap,u),y=two(x.v,a*cap,v);
      for(const f of scales){
        const xa=x.seg.map(f),ya=y.seg.map(f);
        xa.forEach((p,j)=>{const k=j<100?0:1;assert.ok(!exact(p,ya[j],u[k],v[k]));});
        assert.ok(mean(ya)<=mean(xa)+tol);
        n++;
      }
    }
  }
  const path=(initial,s=5)=>I.stroke(initial,C,s,20,200);
  const p=path(C);
  const depleted=path(p.end);
  const fresh=path(C);
  const quicker=path(C,6);
  assert.ok(!exact(mean(p.bins),mean(depleted.bins),5,5));
  assert.ok(exact(mean(depleted.bins),mean(fresh.bins),5,5));
  assert.ok(exact(mean(depleted.bins),mean(quicker.bins),5,6));
  assert.ok(!exact(mean(p.bins),mean(fresh.bins),5,5));
  const clip=x=>Math.min(x,0.5);
  assert.ok(!exact(mean(depleted.bins.map(clip)),mean(quicker.bins.map(clip)),5,6));
  assert.ok(flag({before:[0.55,0.65],after:[0.70,0.80],v1:[4.9,5.1],v2:[5.9,6.1]}));
  assert.ok(!flag({before:[.6,.9],after:[.8,1],v1:[4,5],v2:[6,7]}));
  assert.ok(!flag({before:[.6,.8],after:[.9,1],v1:[4,6],v2:[5,7]}));
  assert.ok(!flag({before:null,after:[.8,1],v1:[4,5],v2:[6,7]}));
  const y1=mean(p.bins),y2=mean(depleted.bins);
  // Deliberate assumption violations, not empirical angle or paper laws.
  const gain=1.5;
  // Instead of relying on the knee, increase the local demand by 1.5.
  // Equivalent to integrating the proportional ODE over 1.5 times the path.
  const rot=I.stroke(p.end,C,5,20*gain,200);
  const local=rot.bins.map(q=>q*gain);
  close(mean(local)*20*I.q0+rot.end,p.end);
  assert.ok(exact(p.bins[0],local[0],5,5));
  assert.ok(exact(y1,y2+0.30,5,5));
  // Two 10 mm parts, same total moving time on each whole path.
  // A flash of slow movement can raise a local reading, while the total falls.
  const x=two(C,C,[10,2]), y=two(x.v,C,[2,10]);
  assert.ok(y.seg[0]>x.seg[0]);
  assert.ok(mean(y.seg)<mean(x.seg));
  close(x.v/C,Math.exp(-(I.demand(2)+I.demand(10))*10/C));
  // Equal time, different speed profiles. A saturating response to a spiky first
  // path can make the second look stronger on average while it deposits less.
  // Three mm at 1 and seventeen mm at 10 versus 20 mm at 20/4.7.
  const s1=I.stroke(C,C,1,3,30),s2=I.stroke(s1.end,C,10,17,170);
  const s3=I.stroke(s2.end,C,20/4.7,20,200);
  const v1=[...s1.bins,...s2.bins],v2=s3.bins;
  close(s1.time+s2.time,s3.time);
  assert.ok(mean(v2)<mean(v1));
  const sat=q=>Math.min(q,0.65);
  const obs1=mean(v1.map(sat)),obs2=mean(v2.map(sat));
  assert.ok(obs2>obs1);
  const z=[
    ['equal_full',y1,y1],['no_refill',y1,y2],['known_refill',y2,y1],
    ['known_refill_faster',y2,mean(quicker.bins)],
    ['saturation',mean(depleted.bins.map(clip)),mean(quicker.bins.map(clip))],
    ['gain_local',p.bins[0],local[0]],['baseline_shift',y1,y2+0.30],
    ['swapped_local',x.seg[0],y.seg[0]],['same_time_liquid',mean(v1),mean(v2)],
    ['same_time_capped',obs1,obs2]
  ];
  const rows=['example,before,after',...z.map(([name,a,b])=>[name,a.toFixed(10),b.toFixed(10)].join(','))];
  console.log(n,'ordered simulations x responses');console.log(rows.join('\n'));
  checkFile('order.csv',rows.join('\n')+'\n');
}
if(require.main===module)run();
module.exports={flag};
