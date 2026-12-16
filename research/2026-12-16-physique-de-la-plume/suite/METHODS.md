# Identifiability when a quill pauses

**Mathematical note, 16 December 2026. No new historical or participant data.** [French findings](README.md) · [Proposed measurements](ESSAI.md) · [First model](../METHODS.md) · [English film](The-Pause-Test-30s.mp4)

## Order and scope

The [initial plan](PLAN.md) predates the new numerical runs. It builds on a known demonstration with a forced third stroke. The [timing check](TEMPS.md), [order test](ORDRE.md), [two-compartment hypothesis](REPOS.md), [post-rest prediction](PREDICTION.md) and [rival checks](RIVALES.md) were specified in sequence, **after** seeing the preceding results. The two-drain identity below was added during internal review. These files were prepared locally for one release. The software checks and a separate mathematical review by an AI agent give no independent physical validation. No human pilot information, reserved key or manuscript scan entered this work. Apparent precision reflects arithmetic.

The only coefficients borrowed from [Kim et al., 2011, eq. 3, figs. 1 and 5, pp. 3–4](https://softmath.seas.harvard.edu/wp-content/uploads/2019/10/2011-23.pdf#page=3) enter the moving-contact law of the [previous note](../METHODS.md). That paper includes a modern fountain pen on rice paper. The finite supply, capacity, illustrative speed window and all exchange coefficients here are modeling choices. A modern cartridge and air valve [studied by Nikolov et al.](https://doi.org/10.1016/j.jcis.2020.04.123) illustrate the importance of supply dynamics in a different instrument. No valve, coefficient or mechanism from that study is transferred to a quill. The [Library of Congress](https://blogs.loc.gov/preservation/2026/01/clues-from-past/) discusses competing influences on deposited ink. No asserted conversion from dry darkness to wet volume is used.

## 1. Exact matches across paths

Follow [ink.js](../ink.js). In mm and seconds let `w(v)=a/v+b` and `q(v)=2h w(v)` in µL/mm. Set `W=w(5)`, `q0=q(5)`, nominal length D = 60 mm, capacity `C=q0 D` and normalized liquid level X = V/C. The proportional-supply model on a moving path uses

`dX/ds = −g(v) X/D`, with `g(v)=q(v)/q0`.

The speed window [1,10] mm/s means `m=g(10)=0.671715… ≤ g ≤ M=g(1)=3.626282…`. There is no redistribution during lifts in this first part. Allow no contacts or additions except those specified. The successive path lengths are 20, 20 and L mm. All pens start completely full. The reference is topped up after the first path only and moves at 5 mm/s throughout. Write `r=exp(−20/D)`, `d=1−r` and `u=r exp(−L/D)`.

An ideal observer receives the deposited liquid per distance. Matching the derivative forces the two charge trajectories to differ by a constant on each uninterrupted piece. If the reference has normalized volume X and the other pen has X + δ, its required demand multiplier is `g = X/(X+δ)`. It must remain positive, in range and consistent with an initial charge at most one. The speed is unique, `v=a/(Wg−b)`. Monotonicity makes endpoint checks sufficient.

- No refill gives δ = −d on both subsequent paths. It works to `L ≤ −D log(d/(1−1/M))−20 = 36.280895… mm`. Total volume deposited is `C(1+d−u)`. Conservation alone requires an additional source when `L > −D log d−20 = 55.639216… mm`. At equality a completely exhausted load would satisfy bare mass balance, although exponential flow cannot reach zero in finite distance at bounded speed.
- A full refill before the third path gives δ = d there, with or without the first refill. Its maximum L is `−D log(dm/(1−m))−20 = 12.682176… mm`. The required speed exceeds 10 mm/s sooner than the reference empties.
- Having skipped the first opportunity and copied the deposit of path 2, the undipped pen holds `(r−d)C`. Adding `dC` before path 3 restores the reference charge `rC` exactly, independent of L. A partial addition z in units of C need only satisfy `max(0,d+u(1/M−1)) ≤ z ≤ min(2d,d+u(1/m−1))`. The physical upper limit 2d is the remaining space. In [late.csv](late.csv), the last column ignores all rate laws and gives only the lower bound `max(0,d−u)` from the total deposit.

[continuation.js](continuation.js) integrates each valid path forward with RK4 in microlitres, passing only the required speed profile and earlier charge. Eight substeps per 0.1 mm. The reference deposits come from the closed form. The bound checks use endpoint speeds, including both equality cases. Numerical checks on volume fractions and normalized deposit use absolute tolerance 10⁻⁹. [exact.csv](exact.csv) includes attempted paths. A reported speed on an infeasible row is the required final speed outside the test window. An empty speed field means there was no positive terminal volume. [profiles.csv](profiles.csv) stores the seven successful witnesses across lengths, 5,700 bins in all. [mass.csv](mass.csv) uses a fixed capacity. The final field gives the fractional reduction of deposit that would put it back within one charge, with zero reported when it already fits.

## 2. What a finite measurement can establish

Use three resolutions, one total per path, 1 mm bins and 0.1 mm bins. Each measured central deposit y in fractions of C admits any value in `[l,h]=[y(1−e),y(1+e)]`. This is a deterministic box of possibilities. No independent randomness, likelihood or historical precision is assumed. A measurement made in error can have correlated offsets.

For a bin of length w, let `a₁=1−exp(−mw/D)` and `b₁=1−exp(−Mw/D)`. Starting at X, a deposit lies in `[a₁X,b₁X]`. Every intermediate value is attainable with a constant admissible speed over that bin. Starting from a range of possible charges, intersect it with `[l/b₁,h/a₁]`. An empty intersection rejects this history. With surviving limits P and Q, the next charge interval is

`[max(P−h, P(1−b₁)), min(Q−l, Q(1−a₁))]`.

Both bounds increase with X. The feasible set in (X, deposit) is convex, so its projection has no missing interior points. A full refill resets the next starting interval to [1,1]. On the other branch the interval crosses the lift unchanged. The initial charge is exactly one. The four histories in [grid.csv](grid.csv) use **only full refills or no refill**. Flags are feasibility indicators. The final flag uses the accumulated lower deposit without the flow law. The four cases are not equally likely merely because they are feasible.

[intervals.js](intervals.js) reconstructs a feasible speed and volume sequence backwards for every admitted grid cell, checks 36 known-speed controls, and retains the true history on 576 generated cases. These are software fixtures. [verify.py](verify.py) starts instead at the final charge range [0,1], applies the inverse relation `X ∈ [R exp(mw/D), R exp(Mw/D)] ∩ [R+l,R+h]` for end level R, and checks the full starting constraint at every reset. It uses 50-digit decimal arithmetic, generates targets independently, and confirms 144 binary decisions plus the stored profile files. Endpoint roundoff allowances differ between implementations and stay separate from the measurement error e.

## 3. Moving contact time

The fraction retained over length L in contact for T seconds is `exp[−(aT+bL)/(DW)]`. With measured consumption Y in units of C, invert this expression to get the normalized starting charge

`X = Y / {1−exp[−(aT+bL)/(DW)]}`.

It is decreasing in T for positive Y, so the ends of a contact-time interval give the reversed bounds for X. In [timing.csv](timing.csv) the additions are fractions of the **first loss** dC. Length and volume are exact here. [timing.js](timing.js) reconstructs the boundary cases with direct simulation, checks nonuniform speeds, and constructs equal wall times and stroke end times by changing the lifted intervals alone. This degeneracy can be broken by measuring moving contact time separately if the law is known. During steady, non-starved delivery the duration and volume can coincide for different starting charges. Applying this inversion under the wrong law can fabricate a volume difference.

## 4. Ordering without a liquid calibration

Suppose local demand falls with speed, the supply factor is nondecreasing with remaining volume, and volume cannot increase. At any aligned point of a later pass, its total remaining volume cannot exceed that at the earlier point. If the later speed is at least as high, its local deposit is at most as high. This order survives a common nondecreasing measurement function. It need not survive local differences in response, a change in transfer factor, or delays in replenishment of the tip. Unknown motion or overlapping observation intervals require abstention.

[order.js](order.js) evaluates 900 ordered input pairs under three monotone responses, using two 10 mm pieces per path, speeds from {1,3,5,10}, nominal lengths 30, 60, 100 and three supply laws. A more depleted pass followed by a refill gives the positive control. Saturation can conceal it. A 1.5× increase of local demand and an additive observation offset are artificial violations. The cap in the equal-time example is 0.65 q0. The first path covers 3 mm at 1 mm/s and 17 at 10 mm/s. The next moves uniformly for the same 4.7 s over 20 mm. Mean volume declines while the mean capped signal increases. The first and second columns of numbers in [order.csv](order.csv) give means or selected first-bin signals, normalized to q0 before any transformation. Each row compares its own pair.

## 5. A competing finite-transfer model

The normalized filling fractions x at the tip and y upstream have capacity shares p and 1−p. Set `z = p x + (1−p)y`. At 5 mm/s `k = 5q0/C = 1/12 s⁻¹`. During contact,

`x′ = (1−p)λ(y−x) − k x/p`, `y′ = −pλ(y−x)`, hence `z′=−k x`.

On lifting, change k to zero. Then total ink is conserved and the difference y−x decays exponentially at rate λ. Start at x = y = 1. The example uses p = 1/3 and `λ=log(2)/5 s⁻¹`. It assumes a linear exchange, no capillary hysteresis, no air bubble, no evaporation, no motion during the lifted interval, no drying skin and no other losses. It is a counterexample, not a fitted description of a quill.

[rest.js](rest.js) computes the two-by-two matrix exponential, checks it against RK4 on physical compartment volumes and the delivered liquid, and tests positivity and conservation. [rest.csv](rest.csv) compares the last 5 mm of a 25 mm preparation and the first 5 mm after lifting. The finer ratio uses adjacent 0.1 mm portions. Removing internal exchange changes the preparation itself. That control must be paired with its own no-rest trajectory.

## 6. The post-rest prediction

Compare equal preparations. In the lifted pen, the tip gains `J = (1−p)(y−x)(1−exp(−λT))` after waiting T. There is no net addition. In contact again, let α > β > 0 be the two roots of `s²−(λ+k/p)s+λk=0`. For `0<p<1`, positive λ and k and an initially depleted tip, J is positive after a nonzero wait. The excess cumulative volume deposited over t seconds relative to immediate continuation is

`E(t) = C k J [exp(−βt)−exp(−αt)]/(α−β)`.

It starts and ends at zero in the limit and stays positive at every finite t>0. Its derivative, the **local flow difference**, changes sign exactly once at `log(α/β)/(α−β)`. This time is independent of T within the model. Multiplying by speed gives 37.0071 mm in the reference example. There is no reversal for J = 0. The full top-up raises both initial state coordinates above their no-top-up values. The contact dynamics preserve that componentwise order.

[prediction.js](prediction.js) verifies the crossing by numerical integration and bisection for waits of 5, 10 and 15 seconds. For each fixed portion, increasing T in equal steps gives a geometric progression of successive gains. Given the first three deposits A, B and F, the fourth is `F+(F−B)²/(B−A)`. Abstain on unresolved differences or a ratio outside (0,1). The comparison with the directly simulated fourth value in [prediction.csv](prediction.csv) is an identity check using synthetic data. Every model parameter was already specified. The error margin column is `100 |A−B|/(A+B)` for zero versus five seconds. It marks the point at which independent symmetric measurement bounds first touch. Each portion is 5 mm. Volumes here are nanolitres.

## 7. Specificity and the stopping point

[rivals.js](rivals.js) checks the sign on both sides of the crossing in a second state representation for [12 parameter choices](sensitivity.csv). A one-reservoir comparator starting with the same total liquid as the two-compartment case has base decay rate k. Multiplying its rate by g = 1.5 gives a crossover at `5 log(g)/(k(g−1)) = 48.6558 mm`. Fitting g = 1.21418 to the difference over the first 5 mm gives 54.37 mm. The fit matches only that difference, not both absolute volumes.

A further check suggested in internal review makes the ambiguity exact. Leave the initial charge and baseline free. Start two exponential drains at `U=CkJ/(α−β)`, one draining at β and one at α. At one prescribed wait they reproduce **all of E**. For the 5 s example U is 21.8995 nL. Their first 5 mm give 0.699 and 6.563 nL, compared with 14.935 and 20.799 nL for the two-compartment example. The differences match. Absolute volumes and measured loading distinguish them. A separate U for every wait would violate a common initial load. The code verifies the identity at 1,001 distances.

One can also define an effective gain `G=x/z`, giving `z′=−kGz`. Then `G′=λ(1−G)−kG/p+kG²` in contact, and `G′=λ(1−G)` in air. This **retains a hidden state**. It is the same dynamics expressed differently. It cannot identify a change of pen angle. [transfer.csv](transfer.csv) checks the matched paths by quadrature using only the constructed gain history for each path. A naive proportional inversion using the next 5 mm after preparation infers starting fractions 0.3853 and 0.5366 for zero and five seconds of rest. Both true total starting fractions are 0.7431. The apparent 0.1513 difference would be spurious.

## Reproduction

From this directory run the commands below. Numerical checks require only Node.js and Python 3 with the standard library. Versions used were Node 22.22.3 and Python 3.14.6. The simulation imports the unchanged [parent model](../ink.js). Normal verification reads the supplied files and never regenerates them.

```sh
node continuation.js
node intervals.js
python3 -B verify.py
node timing.js
node order.js
node rest.js
node prediction.js
node rivals.js
```

To reproduce the [poster](rest.png) and [30-second English film](The-Pause-Test-30s.mp4), retain [the parent diagram code](../figure.py), its [data generator](../frames.js) and the model. We used NumPy 2.4.6, Matplotlib 3.11.0 and FFmpeg 8.1.2 with libx264. Select new output names. The renderer verifies all 20 intervals against the numerical tables. [frames.js](frames.js) samples the tip and upper states. During the first animation relative bar fill is normalized separately by the capacity of each compartment. Their full lengths are proportional to those capacities. The final signed bars represent differences between matched uninterrupted and rested paths. The reveal is a chart animation. No video frames or manuscript scans were incorporated.

```sh
python3 -B figure_pause.py --poster another.png --film another.mp4
```

Each JavaScript verification script above can also write its own CSVs using `--write`. Use a separate working copy to keep the archived reference values intact. Decimal fields in the numeric tables are rounded after the computations. The checks concern mathematical identifiability under a chosen observation model. No empirical detection rate, historical quill capacity, language or writing intention follows.
