'use strict';
// Produce the spatial deposit and playback times used to draw the figure.
const I = require('./ink');
function scenario(id) {
  const p=I.pair(id===1?30:60,id===3?1:0);
  const m=id===3?I.mimic(60):null;
  const rows=Array.from({length:I.N+1},(_,i)=>{
    const s=I.LENGTH*i/I.N;
    const t=s/5, a=p.dip.reserve[i], b=m?m.at(s).low:p.pause.reserve[i];
    const tB=m?(m.C*Math.log(m.start.low/b)/(2*I.P.h)-I.b*s)/I.a:t;
    return {s,t,tB,a,b};
  });
  return {id,C:p.capacity,mm:p.capacityMM,added:p.added,rows,
    qA:p.dip.bins,qB:rows.slice(0,-1).map((r,i)=>(r.b-rows[i+1].b)/(0.1*I.q0)),
    vA:5,vB0:m?m.start.v:5,vB1:m?m.end.v:5,usedA:p.dip.used,usedB:rows[0].b-rows[I.N].b};
}
if (require.main===module) console.log(JSON.stringify([1,2,3].map(scenario)));
module.exports=scenario;
