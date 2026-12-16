'use strict';
// Specificity checks, after observing the inversion. Positive conductance
// is a mathematical alternative. A measured angular law is not assumed.
const {I,C,checkFile,close}=require('./continuation');
const {k,speed,move,total,rate}=require('./rest');
const {init,rested,cross,extra:accumulated,fast,slow}=require('./prediction');
const {initial}=require('./timing');
const assert=require('node:assert/strict');
const fmt=x=>x.toFixed(10);
// General two-state dynamics with an independently integrated tip fraction
// and total, rather than the two normalized amounts in rest.js.
function general(p,half){
  const lambda=Math.log(2)/half;
  const u=lambda+k/p, alpha=(u+Math.sqrt(u*u-4*k*lambda))/2,beta=k*lambda/alpha;
  const s=Math.log(alpha/beta)/(alpha-beta);
  const step=(state,dt,contact)=>{
    const rhs=([x,z])=>[lambda*(z-x)-(contact?k*x/p:0),contact?-k*x:0];
    const n=Math.ceil(dt*400),d=dt/n;
    const add=(a,b,d)=>a.map((x,i)=>x+d*b[i]);
    for(let i=0;i<n;i++){
      const a=rhs(state),b=rhs(add(state,a,d/2)),c=rhs(add(state,b,d/2)),q=rhs(add(state,c,d));
      state=state.map((x,j)=>x+d*(a[j]+2*b[j]+2*c[j]+q[j])/6);
    }
    return state;
  };
  const ref=step([1,1],5,true);
  for(const t of [5,10,15]){
    const test=step(ref,t,false);
    assert.ok(test[0]>ref[0]);close(test[1],ref[1]);
    const gap=when=>step(test,when,true)[0]-step(ref,when,true)[0];
    assert.ok(gap(s*0.95)>0&&gap(s*1.05)<0);
    close(gap(s),0);
  }
  return s*speed;
}
function transfer(seed,L=100){
  // Feed a single liquid reserve by a positive, time-dependent coefficient
  // g(t)=x_two(t)/total_two(t). Integrate independently with Simpson quadrature
  // for d(log z)/dt = -k*g(t). This passes only g, not the desired masses.
  const state=t=>move(seed,t,rate,true);
  const coeff=t=>{const b=state(t);return b[0]/total(b);};
  const n=10*L,dt=0.1/speed,sub=8;
  let start=total(seed),low=Infinity,high=0,err=0;
  for(let i=0;i<n;i++){
    let area=0;
    for(let j=0;j<=sub;j++){
      const v=coeff((i+j/sub)*dt);
      low=Math.min(low,v);high=Math.max(high,v);
      area+=v*(j===0||j===sub?1:j%2?4:2);
    }
    const end=start*Math.exp(-k*area*dt/(3*sub));
    const actual=total(state((i+1)*dt));
    const gap=Math.abs((start-end)-(total(state(i*dt))-actual))*C/(I.q0*0.1);
    err=Math.max(err,gap);
    close(gap,0);close(end,actual);
    start=end;
  }
  assert.ok(low>0&&high<=1+1e-12);
  return {end:start,low,high,err};
}
function run(){
  const grid=['tip_fraction,half_s,cross_mm'];
  for(const p of [.2,1/3,.5,.8])for(const half of [1,5,20]){
    const x=general(p,half);
    if(p===1/3&&half===5)close(x,cross*speed);
    grid.push([fmt(p),half,fmt(x)].join(','));
  }
  const records=['stage,contact_mm,start_fraction_C,lowest_gain,highest_gain,max_abs_gap_q0,naive_start_fraction_C'];
  function record(stage,seed,L){
    const result=transfer(seed,L);
    const nominal=initial(1,5,total(seed)-total(move(seed,1,rate,true)));
    records.push([stage,L,fmt(total(seed)),fmt(result.low),fmt(result.high),
       result.err.toExponential(3),fmt(nominal)].join(','));
    return {nominal,...result};
  }
  close(record('preparation',[1,1],25).end,total(init));
  const no=record('rest0',init,100), five=record('rest5',rested(5),100);
  for(const delay of [10,15])record('rest'+delay,rested(delay),100);
  close(total(rested(5)),total(init));
  assert.ok(five.nominal>no.nominal);
  // Fixed multiplier against its own unchanged control in a single reservoir.
  const g=1.5, fixedCross=speed*Math.log(g)/(k*(g-1));
  const span=t=>g*Math.exp(-k*t*g)-Math.exp(-k*t);
  close(span(fixedCross/speed),0);
  assert.ok(span(0)>0&&span(100/speed)<0);
  const base=I.stroke(C*total(init),C,5,100,1000);
  const changed=I.stroke(C*total(init),C,5,100*g,1000);
  assert.ok(changed.bins[0]*g>base.bins[0]&&changed.bins.at(-1)*g<base.bins.at(-1));
  // Forcing a constant multiplier to match the 5 s rest gain on the first
  // window in a one-reservoir pair then predicts a different crossing.
  const z=total(init);
  const extra=z-total(move(rested(5),1,rate,true))-(z-total(move(init,1,rate,true)));
  const fitted=-Math.log(Math.exp(-k)-extra/z)/k;
  close(z*(Math.exp(-k)-Math.exp(-k*fitted)),extra);
  const implied=speed*Math.log(fitted)/(k*(fitted-1));
  assert.ok(Math.abs(implied-cross*speed)>1);
  // Additional algebraic check suggested during internal review. At one fixed
  // wait, free up both the starting volume and the baseline rate. The ENTIRE
  // difference can then be duplicated with a pair of exponential drains.
  const budget=C*k*(rested(5)[0]-init[0])/(fast-slow);
  const other=(t,r)=>budget*(-Math.expm1(-r*t));
  for(let j=0;j<=1000;j++){
    const t=j/50;
    close(other(t,fast)-other(t,slow),accumulated(5,t));
  }
  const differentBaseline=C*(total(init)-total(move(init,1,rate,true)));
  assert.ok(Math.abs(differentBaseline-other(1,slow))>.001);
  console.log({rivalBudget_nL:1000*budget,first5Base_nL:1000*other(1,slow),first5Fast_nL:1000*other(1,fast)});
  checkFile('transfer.csv',records.join('\n')+'\n');
  checkFile('sensitivity.csv',grid.join('\n')+'\n');
  console.log(grid.join('\n'));console.log(records.join('\n'));
  console.log({fixedCross,fitted,implied,naiveChargeDifference:five.nominal-no.nominal});
}
if(require.main===module)run();
