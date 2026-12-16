'use strict';
// Lower bound for net external ink additions after the initial load.
// Exact integer arithmetic. Use the same unit for both inputs.
const assert = require('node:assert/strict');
function bound(M,C) {
  if(typeof M!=='bigint'||typeof C!=='bigint'||M<0n||C<=0n) throw new RangeError('Expect integer M >= 0 and C > 0');
  return M===0n ? 0n : (M-1n)/C;
}
function robust(m,c,u,v,d) {
  if(u<0n||u>d||v<0n||d<=0n) throw new RangeError('Invalid multiplicative uncertainty');
  return bound(m*(d-u),c*(d+v));
}
function test() {
  for (const [m,c,n] of [[0,1,0],[30,30,0],[31,30,1],[60,30,1],[61,30,2],[40,60,0]]) {
    assert.equal(bound(BigInt(m),BigInt(c)),BigInt(n));
  }
  assert.equal(robust(40n,30n,10n,10n,100n),1n);
  assert.equal(robust(40n,30n,20n,20n,100n),0n);
  assert.equal(robust(40n,30n,1n,1n,7n),0n);
  assert.throws(()=>bound(0n,0n),RangeError);
  // Exhaustive dynamic programming with integer ink, initial charge
  // 0..C, one unit consumed at each step, any partial top-up allowed.
  // The state tracks the cheapest history for every attainable remainder.
  let pairs=0, windows=0;
  for(let C=1;C<=30;C++){
    let states = Array(C+1).fill(0);
    for(let m=1;m<=3*C+2;m++){
      const next = Array(C+1).fill(Infinity);
      for(let r=0;r<=C;r++){
        if(!Number.isFinite(states[r])) continue;
        for(let before=Math.max(1,r);before<=C;before++){
          const count = states[r] + Number(before>r);
          assert.ok(BigInt(count)>=bound(BigInt(m),BigInt(C)));
          next[before-1]=Math.min(next[before-1],count);
        }
      }
      states=next;
      assert.equal(BigInt(Math.min(...states)),bound(BigInt(m),BigInt(C)));
      pairs++;
      if(m>C && m<=2*C) {
        const possible=[];
        for(let pos=1;pos<m;pos++){
          let ok=false;
          for(let init=pos;init<=C;init++)
            for(let extra=1;extra<=C-(init-pos);extra++)
              if(init-pos+extra>=m-pos) ok=true;
          if(ok) possible.push(pos);
        }
        assert.deepEqual(possible,Array.from({length:2*C-m+1},(_,j)=>m-C+j));
        windows++;
      }
    }
  }
  assert.ok([8,24,8].every(n=>n<=30)); // two top-ups, at 8 and 32, outside [10,30]
  console.log('PASS: '+pairs+' (amount, capacity) pairs and '+windows+' single-refill windows.');
  for(const e of [0,10,14,15,20]){
    console.log(e+'%: minimum additions = '+robust(40n,30n,BigInt(e),BigInt(e),100n));
  }
}
if(require.main===module) test();
module.exports={bound,robust};
