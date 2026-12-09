# Intelligence as a Forest of Minimal Surfaces

**Stokes' Theorem on the High-Dimensional Sphere, the Forward = Backward
Equation, and Where the Energy of Training Goes** — Saxon Nicholls, December 2026.

Thesis, in one sentence:

> On the sphere where normalisation puts every token, the Laplacian is exactly
> `L − (1/d)·E(E−2)`; from that one line follow a calculus of functions in high
> dimension, the equations a fully trained network satisfies, and the fact that
> self-attention is mean curvature flow — so what attention leaves fixed is a
> minimal surface.

The title is the conjecture the paper is organised around, not a theorem it
contains. The paper says which parts are proved, which are measured, and which
are hypotheses, and it records the ideas that did not survive.

## What is in the paper

| § | Result | Status |
|---|---|---|
| 2 | `Δ_S = L − (1/d) E(E−2)`, exactly; Stokes on a cap = Stein's lemma with a boundary | proved, checked |
| 3 | Every Taylor series has a Stokes integral: Pizzetti; Hermite = Taylor of the average; each integration by parts raises the sphere's dimension by 2 | proved, checked |
| 4 | A smooth activation at d = 784 is linear to 4 digits; the softmax kernel has a Poisson(β²) degree spectrum | proved, checked |
| 5 | Forward = backward: conserved pairing; `v = −∇λ`, great circles at constant speed, no crossings; `W_l W_lᵀ = W_{l+1}ᵀ W_{l+1}`; detailed balance for a head | proved under stated assumptions |
| 6 | The renormalisation group is the heat semigroup of the same operator | identity |
| 7 | **Self-attention is mean curvature flow** (+ mean shift); fixed surfaces are minimal; H heads → generalised Clifford torus | proved in the continuum limit for symmetric heads, checked |
| 8 | Catalogue of minimal surfaces in R⁵–R⁸; why Simons' threshold is 8; self-intersections and Whitney | classical, assembled |
| 9 | The forest as a graph: Plücker vectors, a Kirchhoff law at junctions, signed-graph orientability | classical, assembled |
| 10 | Where the energy goes: search tax, width tax, backward tax | one measured, one bounded, one open |

## What did not survive

* **"The answer is 5 (or 7) dimensions."** The unit ball's volume peaks at d = 5
  only for radius 1; at radius 2 the peak is at d = 24. It is an artefact of the
  unit of length.
* **"Stay at 7 dimensions and nothing is singular."** Simons' theorem is about
  codimension-one area minimisers. Data manifolds have codimension in the
  thousands, where minimisers can be singular in any dimension.
* **"100–300× cheaper."** Those figures were FLOP counts of a much smaller model,
  with no evidence it computes the same function.
* **Cole–Hopf on the inviscid equation.** There is no heat equation without
  viscosity; the factorisation `ρ = ψ̂ψ` holds for the noisy problem.

## Files

| File | What it is |
|---|---|
| `stokes_sphere.tex`, `.pdf`, `.md` | the paper |
| `stokes_sphere_checks.py` | 53 numerical checks (numpy, scipy) |
| `exp_search_phase.py` | SGD from the equator vs one Stokes integral, single-index model |
| `exp_transformer.py` | character-level transformer on `../papers/*.md`: base / grown / bigram / wd0, and the fixed-point experiments long / kinλ / tied / tiedjfb / masked, and the renormalisation step as `+`-joined flags (rg, K8, jfb, jr1, masked) |
| `make_figures.py` | the six figures |
| `run_experiments.sh`, `requirements.txt` | pinned conda env `stokes-sphere`; runs everything |
| `results_search.json`, `run_*.json` | measured results |

Run: `./run_experiments.sh`. Compile: `tectonic stokes_sphere.tex`.
