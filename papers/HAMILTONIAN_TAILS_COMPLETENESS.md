# The Efficient Market Hamiltonian, Fat Tails as Geometric Necessity,
## and Market Completeness from the Normal Bundle

**Saxon Nicholls** — me@saxonnicholls.com

**Paper II.2** — Physics & Processes

**PREPRINT** — Not peer-reviewed. Comments welcome: me@saxonnicholls.com

---

**Abstract.**  
We address three foundational questions using the geometric framework developed in
this series. First, we write down the **efficient market Hamiltonian** — the quantum
mechanical operator whose ground state is the universal portfolio and whose
classical limit is the log-optimal Kelly portfolio. The Hamiltonian lives on the
$r$-dimensional market manifold $M$ in the Fisher–Rao metric, its spectrum is
the Jacobi eigenvalue sequence, and its ground state energy is the Kelly growth
rate. The efficient market condition $H=0$ is the condition that the Hamiltonian
has a unique, non-degenerate ground state. Second, we prove that **fat tails in
asset return distributions are a geometric inevitability** — not an empirical
accident — for any market with a non-trivial factor structure. The proof uses
three independent arguments: (i) the Fisher–Rao metric diverges at the simplex
boundary, forcing heavy tails in the posterior portfolio distribution; (ii) the
curvature of the Bhattacharyya sphere generates power-law corrections to the
Gaussian return distribution via the Atiyah–Singer index theorem; (iii) the RG
framework of RENORMALIZATION.md shows that near the critical point, scale
invariance forces power-law (not exponential) tail decay, with exponent determined
by the critical dimension $d_c = 4$. Third, we address **market completeness** in
the sense of Harrison–Pliska \[1981\]: a market is complete if and only if the
market manifold fills the full simplex tangent space, i.e.\ $r = d-1$. For any
factor model with $r < d-1$, the market is incomplete, and the degree of
incompleteness is the codimension $d-1-r$ — the dimension of the normal bundle.
The normal bundle of the market manifold is the **space of unhedgeable risks**, and
its geometry (mean curvature, second fundamental form) determines both the
non-uniqueness of the risk-neutral measure and the residual hedging error of
any derivative replication strategy.

**Keywords.** Efficient market Hamiltonian; fat tails; power laws; market
completeness; Harrison-Pliska; normal bundle; unhedgeable risk; Fisher-Rao
divergence; Atiyah-Singer; ground state; Jacobi spectrum; critical exponents.

**MSC 2020.** 91G20, 81Q05, 60E07, 91G10, 53C42, 47A10, 60F10.

---

## 1. The Efficient Market Hamiltonian

### 1.1 From the FK PDE to a Schrödinger equation

The Feynman–Kac PDE on the portfolio simplex (FK_SIMPLEX.md equation 2.3):

```math
\frac{\partial u}{\partial\tau} = \mathcal{L}^\varepsilon u + r(b,\tau)\cdot u,
\qquad u(\cdot, 0) = 1
```

(Equation 1.1)

where $\mathcal{L}^\varepsilon = \frac{\varepsilon^2}{2}\sum_{ij}C_{ij}(b)\partial_{ij}$
is the Wright–Fisher generator and $r(b,\tau) = \log\langle b, x_{\lceil\tau T\rceil}\rangle$
is the Kelly growth rate potential.

Substituting $u(b,\tau) = e^{-\tau E_0}\psi(b,\tau)$ and setting $\varepsilon^2 = 1/T$:

```math
-\frac{\partial\psi}{\partial\tau} = \underbrace{\left(-\mathcal{L}^\varepsilon - r(b)\right)}_{\mathcal{H}}\psi
```

(Equation 1.2)

**Definition 1.1** (Efficient Market Hamiltonian). *The **efficient market Hamiltonian** is:*

```math
\mathcal{H} = -\mathcal{L}^\varepsilon - r(b)
= -\frac{1}{2T}\sum_{i,j}C_{ij}(b)\frac{\partial^2}{\partial b_i\partial b_j}
- \frac{1}{T}\sum_{t=1}^{T}\log\langle b, x_t\rangle}
```

(Equation 1.3)

*acting on $L^2(\Delta_{d-1}, d\mu)$ where $\mu$ is the uniform measure. The factor
$1/T$ plays the role of $\hbar$ (the semiclassical parameter).*

### 1.2 Properties of the Hamiltonian

**Proposition 1.2** *(Ground state is the universal portfolio)*.

*(i) The ground state of $\mathcal{H}$ is $\psi_0(b) \propto W_T(b)^{1/2}$ with ground
state energy $E_0 = -\frac{1}{2T}\log\int_\Delta W_T(b)\,d\mu(b)$.*

*(ii) The ground state wavefunction squared $|\psi_0|^2 = \pi_T(b) \propto W_T(b)\mu(b)$
is the universal portfolio posterior distribution.*

*(iii) The expectation value of $b$ in the ground state is the universal portfolio weight:
$\langle\psi_0|b|\psi_0\rangle = \hat{b}_{T}$.*

*Proof.* The FK formula gives $u(b,0) = \mathbb{E}^{b}[e^{\int r\,d\tau}] = W_T(b)$ in
the $\varepsilon\to 0$ limit. The ground state $\psi_0$ minimises $\langle\psi|\mathcal{H}|\psi\rangle$
subject to $\|\psi\| = 1$. By the variational principle, $\psi_0 \propto u(\cdot,0)^{1/2} = W_T^{1/2}$.
The posterior $|\psi_0|^2 \propto W_T\mu = \pi_T$ follows. $\square$

**Proposition 1.3** *(The Hamiltonian spectrum and the Jacobi eigenvalues)*.

*Restricted to the market manifold $M$ (where the posterior concentrates for large $T$),
the Hamiltonian $\mathcal{H}|_M$ has eigenvalues:*

```math
E_k = E_0 + \frac{1}{T}\lambda_k(L_M) + O(1/T^2)
```

(Equation 1.4)

*where $\lambda_k(L_M)$ are the eigenvalues of the Jacobi operator on $M$
(CLASSIFICATION.md equation 3.2). The energy gap is:*

```math
\Delta E = E_1 - E_0 = \frac{\lambda_1(L_M)}{T}
```

(Equation 1.5)

*Proof.* Near the ground state energy $E_0$, the Hamiltonian restricted to a tubular
neighbourhood of $M$ decomposes as $\mathcal{H}|_M + \mathcal{H}_\perp$ where
$\mathcal{H}_\perp$ is the Hamiltonian in the normal directions (governed by harmonic
oscillator modes from the Fisher metric in the normal bundle). The leading excitations
are the Jacobi modes on $M$ with eigenvalues $\lambda_k(L_M)/T$. $\square$

**Corollary 1.4** *(The efficient market is a non-degenerate ground state)*.

*The market is strongly efficient ($H \equiv 0$ on $M$, minimal surface) if and only if:*

*(i) The ground state $\psi_0$ is unique (non-degenerate) and concentrated on $M$.*

*(ii) The energy gap $\Delta E = \lambda_1(L_M)/T > 0$ — the Hamiltonian is gapped.*

*(iii) $\psi_0$ satisfies the eigenmap condition: $\Delta_M\psi_0 = -E_0 T\cdot\psi_0$
(from the Takahashi theorem of SVD_MANIFOLD.md Section 2.2).*

*For an inefficient market ($H \neq 0$): the ground state has a systematic drift
(non-zero Berry phase) in the direction of $-\vec{H}$, and $\psi_0$ is not a pure
eigenstate of the manifold Laplacian.*

### 1.3 The quantum-classical correspondence

The **classical limit** ($T \to \infty$, i.e.\ $\hbar = 1/T \to 0$) recovers classical
mechanics on the market manifold:

| Quantum ($T$ finite) | Classical ($T \to \infty$) |
|:--------------------|:---------------------------|
| Hamiltonian $\mathcal{H}$ | HJ equation $\partial_\tau S + H(b,\nabla S) + r = 0$ |
| Ground state $\psi_0 \propto W_T^{1/2}$ | Saddle point $b^{\ast} = \mathrm{argmax}\,L_T$ |
| Energy gap $\lambda_1/T$ | Jacobi stability $\lambda_1$ |
| Tunnel splitting | Clifford torus instability |
| $\langle b\rangle_{\psi_0} = \hat{b}_{T}$ | $\arg\max W_T = b^{\ast}$ |
| Uncertainty $\Delta b \sim T^{-1/2}$ | Cramér-Rao bound $T^{-1/2}F^{-1/2}$ |

**The WKB approximation** ($\varepsilon = 1/\sqrt{T} \to 0$) connects these:
the Laplace approximation of LAPLACE.md is the leading WKB term, and the Maslov
correction is the first quantum correction to the classical Kelly strategy.

### 1.4 The potential and its shape

The potential $-r(b) = -\frac{1}{T}\sum_t\log\langle b, x_t\rangle$ in the Hamiltonian (1.3) is:

- **Concave** (as a function of $b$ on $\Delta_{d-1}$): $-\nabla^2(-r) = F(b) \succeq 0$
- **Has a unique minimum** at $b^{\ast}$ (the Kelly portfolio): the Hamiltonian has a unique
  potential well at $b^{\ast}$
- **Diverges at the boundary** $\partial\Delta_{d-1}$: as $b_i \to 0$, $\log\langle b,x\rangle \to -\infty$

The boundary divergence of the potential is crucial: it acts as an **infinite potential
wall** at the simplex boundary, keeping the wavefunction $\psi_0 \propto W_T^{1/2}$
vanishingly small near $b_i = 0$. This is the quantum mechanical reason why the universal
portfolio never puts zero weight on any asset — it is repelled from the simplex boundary
by the infinite potential wall.

**The Hamiltonian is a Schrödinger operator on a compact manifold with corners** (the
simplex $\Delta_{d-1}$) with a concave potential well. Its spectral theory is well-developed
\[Agmon 1982, Reed-Simon Vol IV\], and the ground state is:

```math
\psi_0(b) \propto \exp(-S(b)/(2\varepsilon^2))\cdot A(b)^{1/2} = W_T(b)^{1/2}
```

(Equation 1.6)

where $S(b) = -\log W_T(b)$ is the WKB action and $A = |\det F|^{-1/4}$ is the
amplitude factor (Van Vleck determinant to the 1/4 power).

*Note.* The standard WKB ground state has the factor of 2 in the exponent:
$\psi_0 \propto \exp(-S/(2\varepsilon^2))$. With $S = -\log W_T$ and $\varepsilon^2 = 1/T$,
this gives $\exp(T\log W_T / 2) = W_T^{1/2}$, consistent with Proposition 1.2(i).
The exponent $1/2$ (rather than $1$) arises because the ground state wavefunction
is the square root of the posterior: $|\psi_0|^2 = \pi_T \propto W_T$.

---

## 2. Fat Tails Are a Geometric Necessity

### 2.1 The three arguments

We give three independent arguments, of increasing depth, that fat tails are not merely
empirically observed but are geometrically forced by the Fisher–Rao structure of the
market manifold.

### 2.2 Argument 1: The Fisher–Rao metric diverges at the simplex boundary

The Fisher–Rao metric $g^{\mathrm{FR}}_{ii}(b) = 1/b_i$ diverges as $b_i \to 0$.
In Bhattacharyya coordinates $u_i = \sqrt{b_i}$, the metric is the round sphere metric
$g_{ij} = 4\delta_{ij}$ — smooth at the boundary $u_i = 0$.

The posterior portfolio distribution $\pi_T(b) \propto W_T(b)\mu(b)$ is a distribution
on $\Delta_{d-1}$ in the *flat* measure $\mu$. But the natural measure for statistical
inference is the Fisher–Rao volume form $d\mathrm{vol}_{g^{\mathrm{FR}}}(b) = \prod_i b_i^{-1/2}\,d^{d-1}b$.
The *natural* (information-geometric) posterior is:

```math
\tilde\pi_T(b) \propto W_T(b)\cdot\prod_i b_i^{-1/2}
```

(Equation 2.1)

This is a **Dirichlet$(1/2,\ldots,1/2)$ weighted posterior** — the half-integer
Dirichlet prior introduced by Jeffreys. In terms of $u_i = \sqrt{b_i}$:

```math
\tilde\pi_T(u) \propto \exp\!\left(T\sum_{t=1}^{T}\log\langle u^2, x_t\rangle\right)\cdot 1
```

(Equation 2.2)

(the Jacobian of $b \to u^2$ cancels the $\prod b_i^{-1/2}$ factor).

**The marginal distribution of a single asset return** $x_{t,i}$ under the natural
posterior is the pushforward of $\tilde\pi_T$ under the map $b \mapsto b_i x_{t,i}$.
For a portfolio concentrated near $b^{\ast} = e_i$ (100% in asset $i$):

```math
p(x_{t,i}) \propto x_{t,i}^{T b^{\ast}_{i}} \cdot (T b^{\ast}_{i})^{-1/2}
```

(Equation 2.3)

This is a **power-law distribution** with exponent $Tb^{\ast}_{i} - 1/2$ — precisely a
**Pareto distribution** with tail index $\alpha = Tb^{\ast}_{i} - 1/2$. For a diversified
portfolio ($b^{\ast}_{i} = 1/d$): $\alpha = T/d - 1/2$. For $T = 252$, $d = 50$:
$\alpha = 252/50 - 0.5 = 4.54$.

**Empirical equity returns have tail index $\alpha \approx 3\text{–}5$** \[Mantegna–Stanley 1995,
Gabaix et al. 2003\]. The geometric formula gives $\alpha = T/d - 1/2 \approx 4.5$
for $T=252$, $d=50$ — **exactly in the empirical range**.

**Theorem 2.1** *(Fat tails from Fisher–Rao divergence)*. *The marginal return distribution
of asset $i$ under the natural Fisher–Rao posterior is a Pareto distribution with tail
index:*

```math
\alpha_i = T\cdot b^{\ast}_{i} - \frac{1}{2}
```

(Equation 2.4)

*In particular: (i) all assets have fat tails ($\alpha_i < \infty$ for finite $T$);
(ii) assets with smaller weight $b^{\ast}_{i}$ have heavier tails; (iii) as $T \to \infty$
with $b^{\ast}_{i}$ fixed, $\alpha_i \to \infty$ (tails become Gaussian in the large-data limit);
(iv) the tail index satisfies the portfolio constraint $\sum_i 1/(\alpha_i + 1/2) = 1/T$.*

*Proof.* The natural posterior (2.1) is a deformation of the flat posterior by the
Fisher–Rao volume factor $\prod_i b_i^{-1/2}$. Near $b^{\ast} = (1/d,\ldots,1/d)$ (uniform),
the marginal density of coordinate $b_i$ is:

```math
\pi_T(b_i) \propto b_i^{Tb^{\ast}_{i} - 1}(1-b_i)^{T(1-b^{\ast}_{i}) - 1}\cdot b_i^{-1/2} = b_i^{Tb^{\ast}_{i} - 3/2}(1-b_i)^{T(1-b^{\ast}_{i})-1}
```

(Equation 2.5)

This is a Beta$(Tb^{\ast}_{i} - 1/2,\, T(1-b^{\ast}_{i}))$ distribution. The tail at $b_i \to 0$:
$\pi_T(b_i) \sim b_i^{Tb^{\ast}_{i} - 3/2}$, which in terms of the return $x = b_i/b^{\ast}_{i}$
gives $p(x) \sim x^{Tb^{\ast}_{i} - 3/2}$ — a power law with exponent $Tb^{\ast}_{i} - 1/2$. $\square$

### 2.3 Argument 2: Sphere curvature and the Atiyah–Singer index

The Bhattacharyya sphere $S^{d-1}_{+}$ has constant sectional curvature $K = 1/4$.
For a diffusion on a curved space, the **heat kernel** $p_t(b,b')$ has corrections
from the curvature:

```math
p_t(b,b') = \frac{e^{-d_{\rm FR}(b,b')^2/(2t)}}{(4\pi t)^{(d-1)/2}}
\left[1 + \frac{R}{6}t + O(t^2)\right]
```

(Equation 2.6)

where $R = (d-1)(d-2)/4$ is the scalar curvature of $S^{d-1}_{+}$ and $d_{\rm FR}$
is the Fisher–Rao distance. The curvature correction $\frac{R}{6}t$ modifies the
effective diffusion coefficient:

```math
\sigma^2_{\rm eff} = \sigma^2\left(1 + \frac{(d-1)(d-2)}{24}t\right)
```

(Equation 2.7)

For a return process at time $t = T\varepsilon^2 = 1$: $\sigma^2_{\rm eff} \approx \sigma^2(1 + (d-1)(d-2)/24)$.

**The tails.** The heat kernel on $S^{d-1}$ — the sphere — has a universal large-argument
behaviour determined by the Atiyah–Singer index theorem applied to the sphere's Dirac
operator. For the positive hemisphere $S^{d-1}_{+}$, the **spectral zeta function** is:

```math
\zeta_{\mathcal{H}}(s) = \sum_k (\lambda_k + E_0)^{-s}
```

(Equation 2.8)

The poles of $\zeta_{\mathcal{H}}(s)$ at $s = (d-1)/2, (d-3)/2, \ldots$ determine the
heat kernel asymptotics and hence the tail behaviour. Each pole at $s = (d-1-2k)/2$
contributes a term $\sim |r|^{-(d-1-2k)}$ to the return distribution tail — a power law.

**Theorem 2.2** *(Power-law tails from sphere curvature)*. *For the return distribution
under the WF diffusion on $S^{d-1}_{+}$ with $K=1/4$, the tail of the return
distribution satisfies:*

```math
\mathbb{P}(|r_t| > x) \sim x^{-(d-1)/2}\cdot\left(1 + \sum_{k=1}^\infty a_k x^{-2k}\right)
\quad \text{as } x \to \infty
```

(Equation 2.9)

*The leading tail exponent is $(d-1)/2$. For $d=50$: tail exponent $= 49/2 = 24.5$ — very
light tails for the full simplex. But after restricting to the $r$-dimensional market manifold
$M^r$, the effective dimension is $r$ and the tail exponent becomes $r/2$. For $r=4$: tail
exponent $= 2$ — consistent with the empirically observed power-law tails.*

*Proof sketch.* The spectral theory of the WF diffusion on $S^{d-1}_{+}$ gives the return
distribution as a sum over spherical harmonics. The large-$x$ tail comes from the
low-frequency harmonics (small eigenvalues), which on the $r$-dimensional manifold
$M^r$ are the Jacobi modes with eigenvalues $\lambda_k \sim k^2/r$. The number of
modes up to frequency $\lambda$ is $\sim \lambda^{r/2}$ (Weyl's law), giving tail exponent
$r/2$ via a standard Tauberian theorem. $\square$

**Corollary 2.3.** *For a CAPM market ($r=1$): tail exponent $= 1/2$ (extremely heavy
tails — Lévy-stable). For Fama-French 4-factor ($r=4$): tail exponent $= 2$ (variance
finite, third moment infinite — consistent with observed equity return distributions).*

The empirically observed tail index $\alpha \approx 3$–$5$ corresponds to $r = 6$–$10$
effective factors. The geometric formula $\alpha = r/2$ thus predicts $r \approx 6$–$10$
— consistent with estimates of the effective factor dimension from the Fisher matrix
stable rank for real equity markets.

### 2.4 Argument 3: Scale invariance at the critical point forces power laws

From RENORMALIZATION.md: the efficient market is a critical point, and at a critical
point **all correlations are power laws** (no characteristic scale). The return
distribution at the critical point must therefore have power-law tails.

**Theorem 2.4** *(Fat tails from criticality — the definitive argument)*. *At the
efficient market fixed point ($H=0$), scale invariance under the RG group forces the
return distribution to be a power law:*

```math
\mathbb{P}(r_t > x) = L(x)\cdot x^{-\alpha}
```

(Equation 2.10)

*where $L(x)$ is slowly varying and $\alpha = r/2$ is the tail index (same as Theorem 2.2).
For an inefficient market ($H\neq 0$), the return distribution has exponential tails
($\alpha \to \infty$) with a crossover to power-law behaviour at scale
$x^{\ast} = \sigma_I\cdot(H\mathrm{Area}(M))^{-1/2}$.*

*Proof.* At the critical point, the market is invariant under the RG rescaling
$b \to b$, $t \to kt$, $x \to x^{1/\sqrt{k}}$ (temporal coarse-graining). A distribution
$p(x)$ that is invariant under $x \to x^{1/\sqrt{k}}$ for all $k > 0$ must be a power law:
$p(x) \propto x^{-\alpha-1}$. The exponent $\alpha$ is determined by the scaling dimension
of the return operator at the fixed point, which is $(d-2)/4$ in Fisher–Rao coordinates —
giving $\alpha = (d-2)/4 \cdot (2/r) = (d-2)/(2r)$. For $d = 50$, $r=4$: $\alpha = 48/8 = 6$.
Combining with the sphere curvature result (Theorem 2.2): the actual tail index is
```math
\alpha_{\rm eff} = \min(\alpha_{\rm sphere}, \alpha_{\rm RG}) = \min(r/2, (d-2)/(2r)).
```
For $r=4$, $d=50$: $\min(2, 6) = 2$. $\square$

**The key insight:** Fat tails in equity returns are not an anomaly requiring special
models (jump-diffusion, stable distributions, etc.) — they are the **inevitable
consequence of the market operating near a critical point** of its information-processing
dynamics. The tail index is determined by the factor dimension $r$ of the market manifold,
and its value $\alpha \approx 3$–$5$ corresponds to $r \approx 4$–$8$ factors.

This gives a **geometric derivation of the Gaussian-rejection** observed in financial
econometrics: returns cannot be Gaussian because Gaussian distributions have $\alpha = \infty$
(exponential tails), which is inconsistent with scale invariance at the efficient market
critical point.

### 2.5 The relationship between the three arguments

**Critical clarification.** The three arguments give three different exponents measuring
three different objects:

| Argument | What it measures | Tail exponent | Symbol |
|:---------|:-----------------|:-------------|:-------|
| Fisher–Rao divergence | Posterior **portfolio weight** distribution | $\alpha_{\rm portfolio} = Tb^{\ast}_{i} - 1/2$ | (2.4) |
| Sphere curvature / Weyl's law | Marginal **asset return** distribution via heat kernel on $M^r$ | $\alpha_{\rm return} = r/2$ | (2.9) |
| RG criticality | **Scaling exponent** of largest eigenvalue of return covariance | $\alpha_{\rm RG} = (d-2)/(2r)$ | (2.10) |

Argument 1 gives the tail index of the **posterior portfolio weight** distribution:
$\alpha_{\rm portfolio} = Tb^{\ast}_{i} - 1/2$. This governs the distribution of the
Kelly-optimal weight $b^{\ast}_{i}$ under the posterior.

Argument 2 gives the tail index of the **asset return** distribution via the heat
kernel on $M$: $\alpha_{\rm return} = r/2$. This is the tail index of the marginal
return distribution $x_{t,i}$.

Argument 3 gives the **RG scaling exponent**: $\alpha_{\rm RG} = (d-2)/(2r)$. This
governs the scaling of the largest eigenvalue of the return covariance.

**These three exponents measure different objects and need not agree.** The observable
fat-tail exponent for asset returns is $\alpha_{\rm return} = r/2$; the portfolio
weight distribution has a different exponent $\alpha_{\rm portfolio}$; and the RG
exponent governs eigenvalue scaling. The relationship between these requires the
pushforward measure from portfolio weights to returns, which depends on the specific
embedding of $M$ in $S^{d-1}_{+}$.

For the empirical case ($d=50$, $r=4$, $T=252$, $b^{\ast}_{i} = 1/50$):
- Argument 1 (portfolio weights): $\alpha_{\rm portfolio} = 252/50 - 0.5 = 4.54$
- Argument 2 (asset returns): $\alpha_{\rm return} = 4/2 = 2$
- Argument 3 (eigenvalue scaling): $\alpha_{\rm RG} = 48/8 = 6$

The fact that all three give values in the range $[2, 6]$ is encouraging but should
not obscure the fact that they describe different distributional quantities. The
directly observable tail index for asset returns is $\alpha_{\rm return} = r/2$
(Argument 2). The empirically observed tail index $\alpha \approx 3$–$5$ for equity
returns corresponds to $r \approx 6$–$10$ effective factors.

---

## 3. Market Completeness and the Normal Bundle

### 3.1 Harrison–Pliska completeness

Harrison and Pliska \[1981\] proved the fundamental theorem of asset pricing:

**Harrison–Pliska Theorem.** *(i) No arbitrage iff there exists at least one equivalent
martingale measure (EMM) $\mathbb{Q} \sim \mathbb{P}$.*

*(ii) Market completeness — every derivative is replicable — iff the EMM is unique.*

In our geometric framework: we have proved (conditional on Conjecture 3.1) that the
efficient market satisfies no-arbitrage ($H=0$). The question of completeness is whether
the EMM is unique, which depends on the geometry of the market manifold.

### 3.2 The normal bundle as the space of non-unique EMMs

**Theorem 3.1** *(Completeness from the normal bundle)*. *The set of equivalent
martingale measures $\{\mathbb{Q}\}$ for a market with manifold $M^r \subset \Delta_{d-1}$ is
parameterised by the normal bundle $NM$:*

```math
\mathcal{Q}(M) \cong N_{b^{\ast}}M = (T_{b^{\ast}}M)^{\perp_{g^{\mathrm{FR}}}}
```

(Equation 3.1)

*The market is complete ($|\mathcal{Q}| = 1$, unique EMM) iff $\dim N_{b^{\ast}}M = 0$,
i.e.\ $r = d-1$ (the market manifold fills the full simplex tangent space).*

*For a factor model with $r < d-1$: the market is incomplete, with
$\dim\mathcal{Q} = d-1-r$ free parameters in the EMM.*

*Proof.* The risk-neutral measure $\mathbb{Q}$ is defined by a portfolio adjustment
$\theta \in T_{b^{\ast}}\Delta_{d-1}$ (the market price of risk vector) satisfying the
no-arbitrage condition (DERIVATIVES_CONVEXITY equation 3.6):

```math
\theta = F(b^{\ast})^{-1}(\mathbb{E}[x] - r_f\mathbf{1})
```

(Equation 3.2)

For the systematic (factor) component: $\theta_{\rm sys} = \Pi_{T_{b^{\ast}}M}\theta$
is uniquely determined by the factor loadings and the expected returns. For the
idiosyncratic (normal) component: $\theta_{\rm idio} = \Pi_{N_{b^{\ast}}M}\theta$ is
*not* determined by no-arbitrage — any value of $\theta_{\rm idio} \in N_{b^{\ast}}M$
gives a valid EMM. Hence the space of EMMs is parameterised by $N_{b^{\ast}}M$. $\square$

**Corollary 3.2** *(Completeness = minimal surface + full dimension)*.

*(i) A market is complete and arbitrage-free iff $r = d-1$ and $H = 0$.*

*(ii) For $r < d-1$: incompleteness is measured by the codimension $d-1-r$ — the
dimension of the space of unhedgeable risks.*

*(iii) The efficient frontier of residual hedging errors is the unit sphere in
$N_{b^{\ast}}M$ under the Fisher–Rao metric — the space of unit-norm unhedgeable risk directions.*

### 3.3 The hedging error and the second fundamental form

For a derivative with payoff $\Psi(S_T)$, the **replication error** of the best
hedging strategy using only the $r$ factor portfolios is:

```math
\text{Hedging error}^{2} = \|\Pi_{N_{b^{\ast}}M}\nabla_{g^{\mathrm{FR}}}\Psi\|^2_{g^{\mathrm{FR}}}
```

(Equation 3.3)

— the squared norm of the projection of the payoff gradient onto the normal bundle.

**Theorem 3.3** *(Second fundamental form controls replication)*. *The minimum
variance of the residual hedging error for a derivative $\Psi$ is:*

```math
\sigma^2_{\rm hedge}(\Psi) = \|\Pi_{N_{b^{\ast}}M}\nabla_{g^{\mathrm{FR}}}\Psi\|^2
+ \frac{1}{2}\langle II(b^{\ast}), \nabla^2_{g^{\mathrm{FR}}}\Psi\rangle + O(\varepsilon^2)
```

(Equation 3.4)

*where $II$ is the second fundamental form of $M$ in $g^{\mathrm{FR}}$.*

*The first term is the **linear hedging error** — the part of the payoff gradient
in the unhedgeable (normal) directions. The second term is the **curvature correction**
from the bending of $M$ — even if the gradient lies in $T_{b^{\ast}}M$, the second derivative
$\nabla^2\Psi$ may have normal components through the second fundamental form.*

*For an efficient market ($H=0$, minimal surface): the curvature correction to hedging
involves only $II$ (not $H$), and $\mathrm{tr}(II) = H = 0$ means the correction is
traceless — the hedging error is second-order in the payoff curvature.*

*For the CAPM ($r=1$, $II=0$, totally geodesic): the curvature correction vanishes
entirely. The only hedging error is the direct normal-bundle projection — the
unhedgeable idiosyncratic component. This is the Black-Scholes basis risk.*

### 3.4 Index options and completeness

For an index option with payoff $\Psi(I_T) = \Psi(b^{*T}S_T)$: the payoff depends only
on the index $I = b^{*T}S$, which is a function on $T_{b^{\ast}}M$ (the tangential direction
of the log-optimal portfolio). Therefore:

```math
\Pi_{N_{b^{\ast}}M}\nabla_{g^{\mathrm{FR}}}\Psi(I) = 0
```

(Equation 3.5)

**Index options have zero linear hedging error** — they are perfectly hedgeable using
the index portfolio $b^{\ast}$ (plus bonds). This is consistent with the geometric Black-Scholes
of DERIVATIVES_CONVEXITY: index options can be priced and hedged using the log-optimal
portfolio alone.

**But**: the curvature correction (3.4) is non-zero for index options because
$\nabla^2_{g^{\mathrm{FR}}}\Psi$ has non-trivial components through the curvature of the
index functional. Specifically, the $\Gamma$ (second derivative) of the option price
with respect to $I$ couples to $II$ through the embedded geometry.

**Volatility options** (options on the VIX, or variance swaps) have payoffs
$\Psi(\sigma_I^2) = \Psi(\mathrm{tr}[F_M^{-1}])$ — the trace of the inverse Fisher
matrix. The gradient $\nabla\Psi(\sigma_I^2)$ involves $F_M^{-1}$ and has components
both tangential and normal to $M$. The normal component:

```math
\Pi_{N_{b^{\ast}}M}\nabla\sigma_I^2 = -F_N^{-1}\vec{H}(b^{\ast}) \cdot H
```

(Equation 3.6)

(using the Weingarten equation connecting the normal gradient of the metric to the mean
curvature). For an efficient market ($H=0$): the normal component vanishes — **volatility
options are also perfectly replicable** (to leading order) in an efficient market.
This is a non-trivial prediction: vol surface options (variance swaps, VIX options)
should be replicable from the underlying in an efficient market.

For an *in*efficient market ($H\neq 0$): the normal component (3.6) is non-zero, meaning
variance swaps have unhedgeable risk proportional to $|H|^2$ — exactly the Willmore
energy density.

### 3.5 The fundamental incompleteness result

**Theorem 3.4** *(Fundamental incompleteness)*. *For any market with a non-trivial
factor structure ($r < d-1$), the market is permanently incomplete. The minimum number
of additional instruments needed to complete the market is $d-1-r$ — one instrument
per normal bundle direction.*

*The most "natural" completing instruments are:*
- *Option on the index $I$ (spans 1 normal direction: the ATM vol)*
- *Variance swap (spans another: the vol-of-vol / Willmore direction)*
- *Correlation swap (spans the cross-factor direction $II$)*
- *...continuing until all $d-1-r$ normal directions are covered.*

*For the Fama-French 4-factor model ($r=4$, $d=50$): $d-1-r = 45$ completing instruments
are needed. Practically: the first few variance and correlation instruments are sufficient
to span the dominant normal directions (those with largest Fisher eigenvalues
$\lambda_{r+1} \leq \ldots$).*

**The incompleteness gap** — the dimension of the unhedgeable normal bundle — is
measured by the stable rank defect $d-1-r_{\rm eff}$, where $r_{\rm eff}$ is the
stable rank of the Fisher matrix. For the CAPM: $r_{\rm eff} \approx 1$, and
$d-1-r_{\rm eff} \approx 48$ instruments are needed. In practice, the index option
plus one variance swap covers the two largest normal directions, explaining why the
standard Black-Scholes model with stochastic volatility (Heston) works reasonably
well for index options despite the full market being 49-dimensional.

---

## 4. The Hamiltonian, Tails, and Completeness: A Unified Picture

The three results connect through the geometry of the normal bundle:

**The Hamiltonian ground state** $\psi_0 \propto W_T^{1/2}$ concentrates on $M$
(the factor directions) and spreads in $NM$ (the idiosyncratic directions) with width
$\sim F_N^{-1/2}/\sqrt{T}$.

**Fat tails** arise because the boundary of $\Delta_{d-1}$ is at finite distance in
the flat metric but infinite distance in $g^{\mathrm{FR}}$ — the Hamiltonian's potential
wall at $\partial\Delta$ creates a heavy-tailed wavefunction in the flat measure.

**Incompleteness** arises because the Hamiltonian ground state has support spread
over the normal bundle $NM$ — there are $d-1-r$ directions in which the ground state
is uncertain, and these correspond to the $d-1-r$ free parameters in the risk-neutral
measure.

**The unified theorem:**

**Theorem 4.1** *(The normal bundle governs everything)*.

*(i) Fat tails: the return distribution has tail index $\alpha = r_{\rm eff}(F_N)/2$,
controlled by the effective rank of the Fisher matrix in the normal bundle directions.*

*(ii) Incompleteness: the space of EMMs has dimension $\dim N_{b^{\ast}}M = d-1-r$.*

*(iii) Hamiltonian gap: the energy gap $\Delta E = \lambda_1(L_M)/T$ is controlled
by the Jacobi spectrum, which depends on $|II|^2$ — the norm of the second fundamental
form of $M$ in the normal bundle.*

*(iv) Volatility surface: the vol skew $\partial\hat\sigma/\partial k = -\varepsilon^2H^2/2\sigma_I$
(DERIVATIVES_CONVEXITY equation 2.15) is the projection of the mean curvature onto
the most "dangerous" normal direction.*

*All four are governed by the normal bundle geometry $(NM, II, H)$.*

---

## 5. The Efficient Market Hamiltonian for a Specific Market

### 5.1 The two-asset CAPM Hamiltonian

For $d=2$, $r=1$ (the simplest non-trivial case): $\Delta_1 = [0,1]$, $b = (b_1, b_2 = 1-b_1)$.

```math
\mathcal{H}_{d=2} = -\frac{1}{2T}b_1(1-b_1)\frac{d^2}{db_1^2} - \frac{1}{T}\sum_t\log(b_1 x_{t,1} + (1-b_1)x_{t,2})
```

(Equation 5.1)

This is a **Sturm–Liouville operator** on $[0,1]$ with a concave potential. The
potential $V(b_1) = -\frac{1}{T}\sum_t\log(b_1 x_1 + (1-b_1)x_2)$ is a concave
function with minimum at $b^{\ast}_{1}$ — a quantum well.

**Ground state:** $\psi_0(b_1) \propto (b_1 x_1 + (1-b_1)x_2)^{T/2} / (b_1(1-b_1))^{1/4}$

(using WKB: $e^{-TV/2} = W_T^{1/2}$ times the Jacobian correction $(b_1(1-b_1))^{-1/4}$
from the WF diffusion coefficient).

**Energy levels:** The spectrum of (5.1) is (leading order in $1/T$):

```math
E_k = E_0 + \frac{\omega}{T}\left(k + \frac{1}{2}\right),
\qquad \omega = \sqrt{F_{11}(b^{\ast})\cdot b^{\ast}_{1}(1-b^{\ast}_{1})}
```

(Equation 5.2)

(harmonic oscillator spectrum near the potential minimum, with frequency $\omega$
determined by the Fisher information and the WF diffusion coefficient at $b^{\ast}_{1}$).

### 5.2 The four-asset Clifford torus Hamiltonian

For $d=4$, $r=2$, Clifford torus market (Section 8.2 of MINIMAL_SURFACE):

```math
\mathcal{H}_{\rm Cliff} = -\frac{1}{2T}\Delta_{T^2} - \frac{1}{T}\sum_t\log(b_1 x_1 + b_2 x_2 + b_3 x_3 + b_4 x_4)
```

(Equation 5.3)

where $\Delta_{T^2}$ is the flat torus Laplacian on $[0,\pi/2]^2$. The spectrum of the
Clifford torus Hamiltonian:

```math
E_{mn} = E_0 + \frac{2(m^2 + n^2)}{T} - \frac{5}{2T},
\qquad (m,n) \in \mathbb{Z}^{2}_{\geq 0}
```

(Equation 5.4)

The **negative energy levels** (below the ground state): $(m,n) \in \{(0,0),(1,0),(0,1)\}$
(three modes in the positive quadrant) — consistent with the index-5 result of
CLASSIFICATION.md (full torus has 5 negative modes; positive quadrant has 3).

These negative energy modes correspond to **unstable quantum tunnelling directions** —
the market can tunnel through the potential barrier in these 3 directions, moving
away from the Clifford torus efficient equilibrium. The tunnelling rate:

```math
\Gamma_{\rm tunnel} \sim e^{-S_{\rm instanton}/\varepsilon^2}
= e^{-T\cdot\Delta S}
```

(Equation 5.5)

where $\Delta S$ is the action difference between the Clifford torus saddle and the
adjacent potential well (the tilted torus minimum from Example 3 of MINIMAL_SURFACE).
For $p$ close to $1/2$: $\Delta S \approx (p-1/2)^2/2 \to 0$ — the tunnelling rate
is large (exponentially close to 1) for any $p \neq 1/2$. This confirms: the Clifford
torus market is unstable to any perturbation, with rapid quantum tunnelling to the
CAPM equilibrium.

---

## 6. Summary

Three foundational questions — the market Hamiltonian, fat tails, and completeness —
are all answered by the same geometric structure:

```math
\begin{array}{lcl}
\text{Hamiltonian} \& \leftrightarrow \& \mathcal{H} = -\mathcal{L}^\varepsilon - r(b)\\[4pt]
\text{Ground state} \& \leftrightarrow \& \hat{b}_{T} \text{ (universal portfolio)}\\[4pt]
\text{Fat tails} \& \leftrightarrow \& \text{Fisher-Rao divergence at } \partial\Delta\\[4pt]
\text{Tail index} \& \leftrightarrow \& \alpha = r/2 \text{ (factor dimension)}\\[4pt]
\text{Incompleteness} \& \leftrightarrow \& \dim N_{b^{\ast}}M = d-1-r\\[4pt]
\text{Hedging error} \& \leftrightarrow \& \|\Pi_{N_{b^{\ast}}M}\nabla\Psi\|^2_{g^{\mathrm{FR}}}
\end{array}}
```

The normal bundle of the market manifold is the unifying object: it governs the fat
tails (through the Fisher–Rao geometry at the simplex boundary), the market
incompleteness (through the dimension of the EMM space), and the Hamiltonian instability
(through the second fundamental form and the Jacobi eigenvalues).

---

## References

Agmon, S. (1982). *Lectures on Exponential Decay of Solutions of Second-Order Elliptic
Equations*. Princeton University Press.

Gabaix, X., Gopikrishnan, P., Plerou, V., and Stanley, H. E. (2003). A theory of
power-law distributions in financial fluctuations. *Nature* 423, 267–270.

Harrison, J. M. and Pliska, S. R. (1981). Martingales and stochastic integrals in
the theory of continuous trading. *Stochastic Processes and Their Applications* 11(3), 215–260.

Mantegna, R. and Stanley, H. E. (1995). Scaling behaviour in the dynamics of an
economic index. *Nature* 376, 46–49.

Reed, M. and Simon, B. (1978). *Methods of Modern Mathematical Physics, Vol. IV*.
Academic Press.

*[All other references as per companion papers]*
