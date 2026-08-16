# The Covariance Matrix Is a Chart

**Working paper — status: empirics complete, tex in progress.**

Thesis, in one sentence:

> Covariance is the symmetric, instantaneous, flat, second-order truncation of a
> four-part geometric object — metric, shape, skew tensor, flux tensor — and each
> adjective names a theorem about what it cannot see.

## The six jobs of the covariance matrix — and their geometric owners

Σ is not one object. It holds down six different jobs, does all of them
adequately and none of them correctly. The programme: give each job to the
object that owns it; Σ is recovered as the flat/symmetric/instantaneous shadow
of each one.

| # | Job Σ does today | The geometric object that owns it | What the upgrade sees that Σ cannot | Estimable how | Anchor papers |
|---|---|---|---|---|---|
| 1 | **Ruler** for portfolio risk (w′Σw) | Fisher–Rao metric + induced metric on the market manifold | Position-dependence: the risk of a *move* depends on where you stand (1/bᵢ divergence near the simplex boundary) | Closed form (data-free) + Gram matrix in chart | CONVEX_INFORMATION, geometry_markets |
| 2 | **Pairwise dependence** | Level-2 path signature: symmetric part ≈ Σ, antisymmetric part = Lévy area | Lead–lag and rotational flow — the *order* of events; E[A] = 0 under time-reversibility, so A is a per-pair arrow of time | Directly from paths (cheap) | palindromic_limit; this paper (E1) |
| 3 | **Dimension counting** (PCA) | Laplace–Beltrami spectrum of M via diffusion maps; heat-trace dimension d(τ) | Nonlinear factors; a *scale-indexed* dimension instead of one number | Graph Laplacian on return data | path_dimension, rg_markets; this paper (E2) |
| 4 | **Higher-order dependence** (ad hoc coskewness) | Amari–Chentsov tensor — the third cumulant *is* the e/m dual-connection asymmetry | A principled home for skew: the canonical tensor after the metric | Third cross-moments in exponential coordinates | duality_sphere |
| 5 | **Dependence stability** / systemic risk | Curvature: second fundamental form II and mean curvature H on M; Ollivier–Ricci on the asset graph | Fragility as a local invariant; the market's *type*; the front-runnable drift ½H | State-dependent betas; correlation-network Ricci | three_types, MINIMAL_SURFACE, CLASSIFICATION |
| 6 | **Dynamics of risk itself** (rolling Σ) | Geometry of the space of covariance matrices: SPD cone, affine-invariant / Bures–Wasserstein metric | Covariance paths as geodesics; Karcher-mean shrinkage; principled filtering | Closed-form SPD metrics | STOCHASTIC_CONTROL_KALMAN |

Three failure regimes anchor the critique: **concentration** (the Fisher–Rao
ruler diverges near the faces; Euclidean Σ-math is blind), **horizon** (Σ is
per-unit-time; the terminal geometry collapses — measured below), and
**crisis** ("correlations go to 1" is the coordinate shadow of the manifold
degenerating — the geometric event, not its linear-algebraic echo, is the
information).

## Empirical results (all reproducible from this directory)

* **E1 — the antisymmetric completion is measurably zero.** Lévy-area tensor on
  9 sector ETFs, 24 years daily: 0/36 pairs significant (max |Z| = 1.89).
  FX, 14 pairs: minute scale 0/91 (max |Z| = 0.96), daily 0/91 (max |Z| = 1.94).
  The return layer is palindromically flat across two asset classes and three
  orders of magnitude of timescale — covariance's missing half has already been
  collected by arbitrage; the market's documented irreversibility (GBM rejected
  at Z ≈ 8.3 in the monograph) lives in the volatility layer. A calibrated null
  (estimator validated: exact antisymmetry under time reversal, 5e−15).
* **E2 — the dimension flow.** FF25 daily panel, 1926–2026: participation-ratio
  effective dimension falls monotonically with aggregation horizon:
  1.78 (daily) → 1.51 (weekly) → 1.39 (monthly) → 1.33 (six-month). The
  horizon-collapse theorem of Part I, visible in a century of real returns. No
  single matrix carries this; the *family* Σ(τ) does.
* **E3 — crisis geometry.** Rolling 1-year effective dimension over the
  century: median 1.53, minimum 1.10 — dated 2012-02, the peak of the
  risk-on/risk-off correlation regime (not 2008): the geometry dates the most
  one-dimensional market of the century differently than the headlines do.
* **E4 — the counterexample, honest version.** Two simulated markets (latitude
  vs great circle), ambient increment covariances identical to 7×10⁻⁴
  (diagonals 0.4992/0.4992/0 in both): the latitude leaks predictable drift
  0.2882 (theory: ½cot 60° = 0.2887), the equator leaks 0.0000. Identical
  covariance, 29%-of-vol predictable drift. The whole paper in two numbers.

## Files

| File | Role |
|---|---|
| `empirics.py` | E1 (sectors), E2, E3, E4 |
| `empirics2.py` | FX minute/daily Lévy contrast; honest E4 |
| `results.json`, `results2.json` | all numbers quoted above |
| `results_arrays*.npz` | arrays for the figures |
| `covariance_chart.tex` | the paper (in progress) |

## Paper plan

1. Introduction: the six-jobs table; the thesis sentence; epistemic status of Σ
   (Job 1 illegitimate — Čencov; Job 2+ legitimate but incomplete — silent on
   the second fundamental form).
2. What Σ is (tangent Gram matrix in a chart) and cannot be (any second-order
   invariant): the latitude/great-circle counterexample in full (E4).
3. The three failure regimes with measurements (concentration; horizon = E2;
   crisis = E3).
4. Covariance's missing half: the Lévy tensor, the reversibility theorem, and
   the double null as a finding (E1).
5. The replacement stack and the new invariants (‖H‖, index, sign of K,
   Willmore) with estimators and error-bar honesty (Marchenko–Pastur transfers,
   second derivatives are harder — own it).
6. Ghost rotations (compressed): pricing tilts = exact + harmonic; b₁ counts
   locally-invisible EMM ambiguity; the Lévy tensor as its detector.
7. Meta-geometry: Σ-dynamics on the SPD cone.
8. Predictions and falsifiers: bimodal |A|² (Simons gap), slope-1 H-pricing,
   dimension-flow monotonicity.
