/* A liquid budget, not a model of pigment reflectance. No dependencies.
 * All lengths are in mm, volumes in microlitres, times in seconds.
 * Constants in the contact/spread law are from Kim et al. (2011).
 * All finite-charge laws are hypotheses of this notebook. See METHODS.md.
 */
const Ink = (() => {
  'use strict';
  const P = Object.freeze({phi: 0.2, gamma: 0.063, h: 0.005, mu: 0.0038, R: 0.05});
  const A = P.phi * P.gamma * (P.h / 1000) / P.mu * 1e6;  // mm²/s
  const a = 0.16 * A, b = 5.55 * P.R;
  const VREF = 5, LENGTH = 20, N = 200;
  function nonneg(x) {
    if (!Number.isFinite(x) || x < 0) throw new RangeError('Expected a nonnegative finite number');
    return x;
  }
  function positive(x) {
    if (!nonneg(x)) throw new RangeError('Expected a positive number');
    return x;
  }
  function wf(v) { return a / positive(v) + b; }
  // This empirical fit is only used for the separate stationary benchmark.
  function blot(t) { return 0.51 * Math.sqrt(A * positive(t)) + 1.71 * P.R; }
  const demand = v => 2 * P.h * wf(v); // nominal µL/mm. Eq. 3 volume balance.
  const q0 = demand(VREF);
  function speedFor(q) { return a / positive(q / (2 * P.h) - b); }
  // f(V) = min(1, V / (alpha*C)), with a hard stop at zero when alpha=0.
  // dV/ds = -q(v)*f(V). Integrate exactly with respect to nominal demand.
  function left(initial, nominal, knee) {
    nonneg(initial); nonneg(nominal); nonneg(knee);
    if (!knee) return Math.max(0, initial - nominal);
    const plateau = Math.max(0, initial - knee);
    if (nominal <= plateau) return initial - nominal;
    return Math.min(knee, initial) * Math.exp(-(nominal - plateau) / knee);
  }
  function stroke(initial, knee, speed, length=LENGTH, n=N) {
    positive(length);
    if (!Number.isInteger(n) || n < 1) throw new RangeError('Expected a positive bin count');
    const q = demand(speed), ds = length / n;
    const reserve = Array.from({length:n+1}, (_,i) => left(initial, q * (length*i/n), knee));
    const bins = reserve.slice(1).map((v,i) => (reserve[i]-v) / (q0*ds));
    return {initial, end:reserve[n], used:initial-reserve[n], reserve, bins, time:length/speed};
  }
  // The starting charge is parameterized by nominal travel at 5 mm/s.
  // No losses, transfer or tip evolution during a lifted wait in this model.
  function pair(capacityMM, alpha=0, speed=VREF, wait=5, length=LENGTH, n=N) {
    const capacity = positive(capacityMM)*q0, knee = nonneg(alpha)*capacity;
    if (alpha>1) throw new RangeError('alpha must be between 0 and 1');
    const first = stroke(capacity,knee,speed,length,n);
    const dip = stroke(capacity,knee,speed,length,n);
    const pause = stroke(first.end,knee,speed,length,n);
    const time = first.time + nonneg(wait) + dip.time;
    return {capacityMM,capacity,knee,alpha,speed,wait,length,first,dip,pause,
            time,added:capacity-first.end};
  }
  // Proportional supply only. The dipped stroke is made at constant v.
  // Match its deposit by slowing the *undipped* one, where feasible.
  function mimic(capacityMM=60, speed=VREF, length=LENGTH) {
    const C = positive(capacityMM)*q0;
    const q = demand(speed);
    const delta = C * -Math.expm1(-q*positive(length)/C);
    function at(s) {
      if (nonneg(s)>length) throw new RangeError('Outside the second stroke');
      const full = C * Math.exp(-q*s/C);
      const low = full - delta;
      if (low<=0) throw new RangeError('Too little liquid to match');
      const v = speedFor(q * full / low);
      if (v<1-1e-12 || v>10+1e-12) throw new RangeError('Speed outside the chosen window');
      return {s, full, low, v, rate:q*full/C};
    }
    // Both low charge and matching speed decrease along this stroke.
    const start = at(0), end = at(length);
    // Integral ds/v(s) = ( C log(V_B(0)/V_B(L))/(2h) - b L )/a.
    const seconds = (C * Math.log(start.low/end.low)/(2*P.h) - b*length)/a;
    return {C, delta, at, start, end, seconds};
  }
  return Object.freeze({P,A,a,b,VREF,LENGTH,N,wf,blot,demand,q0,left,stroke,pair,mimic});
})();
if (typeof module !== 'undefined' && module.exports) module.exports = Ink;
