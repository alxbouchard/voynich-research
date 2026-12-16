'use strict';
// Diagnostic introduced after the original pair calculation. See SUITE.md.
const assert = require('node:assert/strict');
const I = require('./ink');
const scene = require('./frames');
const close = (a,b) => assert.ok(Number.isFinite(a) && Math.abs(a-b)<1e-9);
const gap=(a,b)=>Math.max(...a.map((x,i)=>Math.abs(x-b[i])));
for (const id of [2,3]) {
  const m=scene(id), last=m.rows.at(-1), knee=id===2?0:m.C;
  close(gap(m.qA,m.qB),0);
  close(last.a-last.b,m.added);
  const finish=(initial,s=30)=>I.stroke(initial,knee,5,s,10*s);
  const a=finish(last.a), b=finish(last.b);
  close(gap(a.bins,finish(last.b+m.added).bins),0);
  close(gap(b.bins,finish(last.a-m.added).bins),0);
  assert.ok(a.used>b.used);
  assert.ok(a.used-b.used<=m.added+1e-12);
  close(a.used-b.used+a.end-b.end,m.added);
  close(m.qA.reduce((s,x)=>s+x,0)*0.1*I.q0,m.usedA);
  close(m.qB.reduce((s,x)=>s+x,0)*0.1*I.q0,m.usedB);
  if(id===2) {
    close(gap(finish(last.a,10).bins,finish(last.b,10).bins),0);
    close(a.used/I.q0,30);close(b.used/I.q0,20);
    close(gap(b.bins,Array.from({length:300},(_,j)=>j<200?1:0)),0);
    close(b.end,0);
  } else {
    close(b.used/a.used,last.b/last.a);
    close(b.used/a.used,2-Math.exp(1/3));
  }
  console.log(id===2?'plateau':'proportional',{dip_uL:a.used,sham_uL:b.used,ratio:b.used/a.used});
}
// Additional prediction. Equal demands in a series conserve the
// geometric ratio for a proportional supply, including variable speeds.
const C=60*I.q0;
function pass(V,alpha,parts) {
  let left=V;
  for (const [mm,v] of parts) left=I.stroke(left,C*alpha,v,mm).end;
  return {left,used:V-left};
}
for(const alpha of [0,1]) {
  const uniform = [[20,5]], variable = [[8,4],[12,6]];
  // Both have total length 20 mm and time 4 s.
  const d1=pass(C,alpha,uniform), d2=pass(d1.left,alpha,variable), d3=pass(d2.left,alpha,uniform);
  close(pass(C,alpha,variable).used,d1.used);
  close(d2.used/d1.used,alpha===0?1:Math.exp(-1/3));
  close(d3.used/d2.used,d2.used/d1.used);
}
console.log('PASS: equal budgets, short negative control, extension, ratios.');
