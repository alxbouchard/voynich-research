'use strict';
// Uniform 0.1 mm samples and 24 Hz states of the lifted nib for the explainer.
const {C,I,close}=require('./continuation');
const {total,move,rate,speed}=require('./rest');
const {rested,cross,init}=require('./prediction');
function state(y){
  return {tip:y[0],upper:y[1],reserve:total(y),permm:y[0]*I.q0*1000};
}
function frameData(){
  const waits=Array.from({length:121},(_,j)=>state(move(init,j/24,rate,false)));
  const path=u=>Array.from({length:1001},(_,i)=>state(move(u,i/10/speed,rate,true)));
  const a=path(init),b=path(rested(5)),f=path([1,1]);
  const prep=Array.from({length:251},(_,i)=>state(move([1,1],i/10/speed,rate,true)));
  for(const z of waits)close(z.reserve,total(init));
  close(waits.at(-1).tip,b[0].tip);
  close(prep.at(-1).reserve,a[0].reserve);
  return {prep,waits,a,b,f,cross:cross*speed,capacity_nL:C*1000};
}
if(require.main===module)console.log(JSON.stringify(frameData()));
module.exports=frameData;
