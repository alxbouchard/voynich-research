# What a refill can leave on a page

**Physical thought experiment with a numerical cross-check, 16 December 2026.** The target observable is the local volume of liquid deposited per unit distance. The result is a counterexample to unique recovery in this family of models. The parameter settings are illustrative. There are no new manuscript observations, human records or estimates of a historical writer's speed.

[French report](README.md) · [Decision questions](QUESTIONS.md) · [Sources](SOURCES.md) · [Additional mass bound](BORNE.md)

## Scope and order

The contact benchmark was known before the calculation. The three supply laws, paired 20 mm paths, fixed-speed controls, inverse speed window and verification tolerances were specified locally in `QUESTIONS.md` before the runs. The 60 mm reference case was used for the inverse example. A uniform speed with the same contact time was added as a diagnostic after the constructed match. The mass bound and the proposed three-stroke experiment followed that calculation. These files were prepared locally for a single release. No public preregistration or independent experimental validation is claimed.

## A published contact law

[Kim et al. (2011), eq. 3, figs. 1, 4 and 5 and final page](https://softmath.seas.harvard.edu/wp-content/uploads/2019/10/2011-23.pdf#page=3) study spreading on a porous surface with capillary tubes, model substrates and a modern pen example. Write `A = φ γ h / μ`, expressed in mm²/s after converting from SI. For positive sliding speed v in mm/s, use

`w_f(v) = a/v + b`, where `a = 0.16 A` and `b = 5.55 R`.

For a stationary nib already in contact with the surface, the separate fitted relation is `r(t) = 0.51 sqrt(A t) + 1.71 R`. Do not take the sliding formula at zero speed or treat a lifted pen as a stationary tip on the substrate.

| Quantity | Value used | Origin |
|---|---:|---|
| Effective h | 0.005 mm | Estimated from real paper in the paper's comparison |
| φ | 0.2 | Dimensionless factor from that comparison |
| Surface tension γ | 0.063 N/m | Printed value |
| Dynamic viscosity μ | 0.0038 Pa s | Printed value at the stated test conditions |
| R | 0.05 mm | Half the reported opening |
| A | 16.578947 mm²/s | Computed with the rounded values |

Using the printed numbers gives `w_f(5) = 0.8080 mm` and `r(2) = 3.0222 mm`, close to the authors' quoted 0.82 and 3.0. Their corresponding observations were **0.7 mm and 1.3 mm**. The blot radius misses by over a factor of two. This is an arithmetic check and a known example of imperfect model transfer. We did not refit those data. No shear-rate extrapolation or paper-to-parchment calibration was performed.

The authors' liquid balance uses `2 w_f v h` as a volumetric rate. Retain that convention and define nominal demand per millimetre as `q(v) = 2 h w_f(v)`. A cubic millimetre equals a microlitre. The code never converts `w_f` to the width of a dark scan. This matters because the paper calls it a width while using the factor two in the balance. A common rescaling of q and C rescales all volumes and leaves the normalized comparison unchanged.

## Finite supply, an added hypothesis

Let C be the maximum usable liquid charge and V the remaining volume. Define `q0 = q(5) = 0.008080263… µL/mm` and set `C = q0 D`, with D a **nominal** length at full flow. The chosen values 30 and 60 mm are numerical controls bracketing a total path of 40 mm. They are unrelated to the number of letters, words or lines written by any scribe.

Both pens start full and draw a straight, non-overlapping 20 mm path at 5 mm/s. After a five-second lift one is topped up to C. The other retains its remaining ink. No evaporation, absorption during lift, ink redistribution, exterior bead, pressure change or age-dependent optical response is included. Holding the lifted interval at 0.5 or 10 seconds gives the same result by construction. Stroke endings, turns and the transition into wet contact are ignored.

Use `dV/ds = −q(v) f(V)`. For knee K = α C above zero, set `f(V) = min(1,V/K)`. For K = 0 the pen supplies the full demand down to exhaustion and then supplies nothing. We use α = 0, 0.15 and 1. Only the substrate law above comes from Kim et al. No finite-supply law in this section is measured on a bird quill.

For a constant v and a stroke of length s, let nominal demand be Q = q(v) s, initial volume U and plateau P = max(0,U−K).

- K = 0 gives `V = max(0,U−Q)`.
- K > 0 and Q ≤ P give `V = U−Q`.
- Otherwise `V = min(U,K) exp(−(Q−P)/K)`.

In each 0.1 mm bin use the loss in V divided by bin length. A recharge adds C minus the remainder after the first path. Across both paths, volume used plus final volume equals starting volume plus this addition. The comparison with the published stationary blot is separate and does not debit this budget.

## Equal deposits despite a declining supply

Consider α = 1. Use the steady spreading law quasistatically at each local speed. This assumes no lag in the wetting dynamics. The refilled pen starts its second path at C and moves at 5 mm/s. Its remaining amount at distance s is `V_A(s) = C exp(−q0 s/C)`. The first path already consumed `Δ = C (1−exp(−q0 L/C))`, with L = 20 mm. The unreplenished pen can duplicate the entire deposit profile only if its remaining amount is `V_B(s) = V_A(s)−Δ`. Equal derivatives then require

`q(v_B) = q0 V_A/V_B`, hence `v_B = a / (q0 V_A/(2 h V_B) − b)`.

This is a constructed witness, not a claim that writers follow that schedule. Require a positive V_B and 1 ≤ v_B ≤ 10 mm/s everywhere. The latter bounds are numerical restrictions, not historical estimates. The matching speed is decreasing, so checking both endpoints suffices. An initial nominal range of 20 mm runs out of liquid in the proposed match. With 30 mm the required final speed falls below the chosen window. Neither is presented as a successful match.

At D = 60 mm, v_B falls from 3.12004 to 2.50382 mm/s. Integrating the travel time gives

`T_B(s) = [C log(V_B(0)/V_B(s))/(2h) − b s]/a`.

The two second paths take 4.000 and 7.111 seconds and deposit 0.137430 µL each in this example. At unchanged speed the unrefilled pen would deposit 0.098473 µL. [profile.csv](profile.csv) gives the 200 bin averages normalized by q0, along with the matched speed at each midpoint. [cases.csv](cases.csv) contains the six fixed-speed cases. Decimal fields are rounded to eight places **after** the calculations.

An independent forward implementation in [check.js](check.js) uses classical fourth-order Runge–Kutta integration with eight substeps in each of 200 bins. It evaluates the forward differential equation using only the prescribed velocity as a function of distance and the constants. The first stroke is integrated too. Neither the target depletion trajectory nor its bin values are fed into that solver. It reproduces the two profiles to within 10⁻⁹ of q0 in every bin. This checks the algebra and implementation. It does not provide independent data.

### Why the time in contact matters

For α = 1, the fraction remaining after an uninterrupted pass is

`V_end / V_start = exp[−2h(a T + b L)/C]`,

where T is **time spent moving in contact**, L the path length. All local velocities drop out of the integral except through T. This identity relies on the chosen inverse-speed law, with no stationary contact or changes in the other parameters.

Thus a constant 2.81261 mm/s over exactly the same time as the constructed slowing trajectory matches its **total** deposit. The shape differs by up to 0.08188 q0 across bins. Video could measure the time and speed profile. A dry scan does not record them directly. For α = 0 with a sufficient load, even known speeds and identical contact times can still produce the same deposit with different refill histories.

For three identical uninterrupted passes without reloading, a hypothetical proportional supply predicts successive deposited amounts in a geometric sequence with ratio `exp[−2h(a T + b L)/C]`. If supply remains on the plateau it predicts equality. A future physical study would need controlled contact speed and pressure, repeated independent loads, known losses, an evaporative blank, and a positive check that instrument resolution separates the competing predictions. It would have to use separate data to estimate parameters and test these predictions. The current volunteer protocol is unchanged.

### A controlled third path

This diagnostic was specified in [SUITE.md](SUITE.md) after seeing the first pair of results. For both matched examples at D = 60 mm, impose a further 30 mm pass at 5 mm/s on each pen, with no further additions. Equal deposits up to this point leave the difference in charge exactly equal to the earlier refill.

- For constant supply, the remaining nominal ranges are 40 and 20 mm. We deliberately chose a distance between them. The first 10 mm still match. The full extension yields 30 versus 20 inked millimetres.
- For proportional supply, the remaining volumes before the third path are `C exp(−1/3)` and `C [2 exp(−1/3) − 1]`. Both pens transfer the same fraction `1 − exp(−30/60)` of their residual ink. The resulting deposits are 0.136686 and 0.082611 µL. The ratio of the latter to the former is `2 − exp(1/3) = 0.604388`. The relative difference is conditional on the initial load and the constructed match.

The test presumes control of future movement and ink additions. No such intervention can be made on a historical page. A separate prediction for three repeated passes with **no** refills and equal demand is checked in the same script. That prediction uses a different sequence from the paired demonstration.

## Reproduction

From this directory, Node.js 22.22.3 was used with no third-party packages.

```sh
node check.js
node bounds.js
node follow.js
```

The first command validates the two committed CSV files and checks 480 capacity, speed and supply settings, including path splits and mass balances. Those are deterministic software checks, not 480 observations. Regenerate the CSV files only with `node check.js --write`. The second command checks the additional [conservation bound](BORNE.md) against 1,455 integer demand/capacity pairs and 465 possible single-refill windows. Its arithmetic is exact. In the 40 versus 30 example with equal fractional errors e, a refill is forced precisely when `40(1−e) > 30(1+e)`, or e < 1/7. The third command checks the controlled continuation, equalized starting volumes, the short negative control, and the ratios for three equal demands.

### Illustration and short film

[Watch the 30-second film](Ink-and-the-Quill-30s.mp4). It covers the first two paths. The third-path diagnostic is separate. [frames.js](frames.js) evaluates the same model for the three illustrated cases. [figure.py](figure.py) renders an original diagram and an optional silent 30-second English movie. Both show liquid per distance. The inkwell, pen shape, travel during the lift and timing of the fill within that lift are schematic. The visible percentage is the simulated reserve. A pause lasts five simulated seconds. A 20 mm stroke label gives the intended movement even if liquid stops partway. No camera footage, scans or third-party artwork were reused.

With Python 3, NumPy, Matplotlib and FFmpeg with libx264 available, use new output paths. The film has 720 square frames at 24 fps.

```sh
python3 -B figure.py --poster my-deposit.png --film my-quill-film.mp4
```

We rendered the included files with Python 3.14.6, NumPy 2.4.6, Matplotlib 3.11.0 and FFmpeg 8.1.2. The numerical results are the reproducibility target. Rasterized lettering and encoded video bytes may vary. The model has no writer-intention variable. It cannot recover a language, the number of historical refills, a copying strategy or a plaintext.
