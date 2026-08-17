# The Geometry of Automated Market Making

The bonding curve as a designed market manifold, and loss-versus-rebalancing
as the rebalancing premium. The constructive companion to *The Covariance
Matrix Is a Chart*: an AMM is the one place where the market manifold is
chosen rather than inferred, and this paper prices the choice.

## The three results

| # | Result | Where |
|---|--------|-------|
| 1 | **Anatomy** — the LP position is HODL minus an option strip in density `\|V''(K)\|`; for the constant-product pool, `√k/(2K^{3/2})`. Impermanent loss is the strip's payoff; index replication is a purchase. | Thm 2.2 |
| 2 | **The identity** — for every geometric-mean pool of weight `w`, the LVR rate of Milionis–Moallemi–Roughgarden–Zhang equals Fernholz's excess growth rate `γ* = ½w(1−w)σ²`, exactly — and pathwise: `V_CRP(t) = V_LP(t)·exp(∫γ*)` on every realisation. The AMM manufactures the rebalancing premium of stochastic portfolio theory and donates it to arbitrageurs. | Thm 3.1 |
| 3 | **The flat direction** — a constant-product pool of a token and its exact inverse has identically constant value `2√(kc)`: zero IL, zero LVR. With basis `ε` the value is exactly `2√(kc)·p^{−ε/2}` — the residual risk is the basis, in closed form. | Thm 6.1 |

Between the theorems: the LVR budget from realized 2020–2024 volatilities
(BTC 5.3%/yr of pool value, ETH 8.9%, ETH/BTC 2.8%, EUR/USD-vol stable pair
0.04%) with break-even daily turnover at the 1/5/30 bp fee tiers — why
stable pools clear at 1 bp and DOGE pools cannot clear at 30.

## Files

- `amm_geometry.tex` / `amm_geometry.pdf` — the paper (12 pp)
- `amm_checks.py` — verification suite, 8/8 (value law 1e−12; the identity
  simulated at two weights, 0.04492 vs γ*=0.045; strip replication 4.3e−6;
  inverse-pair pin 1e−9 and the closed-form 3.9% basis deviation)
- `empirics_amm.py` → `results_amm.json` — the budget table from
  `data/processed/` daily closes (crypto 2015–2024, FX spot 2015–2023)
- `make_figures.py` → `figures/fig{1_anatomy,2_identity,3_inverse,4_budget}.pdf`

Run with numpy + pandas (conda env `uniswap-v3`); compile with `tectonic`.
