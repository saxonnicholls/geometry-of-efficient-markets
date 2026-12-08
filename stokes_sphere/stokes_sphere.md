# Intelligence as a Forest of Minimal Surfaces

**Stokes' Theorem on the High-Dimensional Sphere, the Forward = Backward Equation, and Where the Energy of Training Goes**

Saxon Nicholls · December 2026

*This Markdown file is generated from `stokes_sphere.tex` by `make_md.py`; the PDF is the version of record.*

**Abstract.**

Almost all of a high-dimensional sphere lies within $`d^{-1/2}`$ of any equator. This paper turns that one fact into a working calculus and asks what it says about the cost of training a transformer. On the sphere $`\mathbb{S}^{d-1}(\sqrt d)`$, where normalisation layers put every token, the Laplace–Beltrami operator is *exactly* $`\Delta_{\mathbb{S}}=\mathcal{L}-\tfrac1d\,\mathsf{E}(\mathsf{E}-2)`$: the Ornstein–Uhlenbeck operator plus a single $`1/d`$ correction built from the Euler operator. Everything else follows from that line. Stokes’ theorem on a cap becomes Stein’s lemma with a boundary term; every Taylor series becomes a Stokes integral (the Hermite coefficients of $`f`$ are the Taylor coefficients of its spherical average, and each integration by parts raises the dimension of the sphere by two); a smooth activation at $`d=784`$ is linear to four digits; and the softmax kernel $`e^{\beta u}`$ has a *Poisson$`(\beta^2)`$* spectrum over polynomial degree, so the inverse temperature of an attention head is the square root of the degree it computes. We then write training as a pair of flows — the forward transport of the data and the backward transport of the loss — and show in what sense they coincide when learning is complete: their pairing is conserved in depth; under minimal action the velocity is the gradient of the backward field, every token moves on a great circle at constant speed, and trajectories never cross; with weight decay adjacent layers satisfy $`W_\ell W_\ell^{\!\top}=W_{\ell+1}^{\!\top}W_{\ell+1}`$; and for an attention head forward = backward is detailed balance. The geometric core is a proposition: *self-attention is mean curvature flow*. In the continuum limit one attention step moves the data manifold by half its mean curvature vector, plus a mean-shift term, so the surfaces attention leaves fixed are exactly the minimal submanifolds of the sphere, and the simplest fixed point of $`H`$ heads is the generalised Clifford torus. We catalogue the minimal surfaces of $`\mathbb{R}^5`$ to $`\mathbb{R}^8`$, show that a forest of them is a graph whose nodes are Plücker vectors and whose edges obey a Kirchhoff law, and compute why Simons’ threshold is eight. Because the claim in the title is strong, we are equally explicit about what fails: the five-dimensional peak of the unit ball is an artefact of the unit of length, Simons’ theorem is a statement about codimension one, and the hundred-fold savings quoted for low-dimensional surrogates do not survive contact with an experiment. What survives is an accounting. Training pays three taxes: a *search* tax (polynomial in $`d`$, removable by integration — measured in a single-index model as $`d^{1.7}`$ samples against $`d^{1.1}`$, a factor of $`34`$ in data and $`6`$ in arithmetic at $`d=512`$), a *width* tax (a bounded factor, $`(k+2)/k`$; measured $`1.37`$ on a small transformer), and a *backward* tax (at most three; open). The same transformer, once trained, moves tokens equal distances per block but along a path twice as long as the geodesic, and its heads stay as irreversible as random matrices: it is not at the forward = backward optimum. Fifty-three numerical checks and nine training runs accompany the text.

**Keywords.** concentration of measure; Stokes’ theorem; Stein’s lemma; Pizzetti’s formula; Hermite and Gegenbauer expansions; self-attention; mean curvature flow; minimal submanifolds of spheres; Takahashi’s theorem; Simons cone; renormalisation group; information exponent; optimal transport.

## 1. The orange, and what is claimed

Peel an orange whose peel is a hundredth of its radius. In three dimensions you lose three percent of the fruit. In a thousand dimensions the peel is $`99.99\%`$ of the orange. A recent popular account of this arithmetic[^1] ends on a sentence worth taking literally: *somewhere there is an exact description of the paper in the room — the one that explains why the world we care about is small enough to learn — and nobody has written it down yet*. This paper is an attempt at part of that description, restricted to what can be proved or measured.

The setting is forced rather than chosen. A transformer applies a normalisation before every block, so every token it processes is a point of the sphere $`\mathbb{S}^{d-1}(\sqrt d)`$ of radius $`\sqrt d`$ in $`\mathbb{R}^d`$, with $`d`$ between a few hundred and a few thousand. A $`28\times 28`$ image is a point in $`784`$ dimensions. On such a sphere the geometry of Section 2 is not an approximation scheme one may decline; it is the leading term of everything.

The paper has three parts, and they do not have the same status.

| § | Claim | Status |
|:---|:---|:---|
| 2–4 | The toolkit: $`\Delta_{\mathbb{S}}=\mathcal{L}-\tfrac1d\mathsf{E}(\mathsf{E}-2)`$; Stokes on a cap; Taylor $`\leftrightarrow`$ Stokes; the $`1/d`$ corrections; Poisson$`(\beta^2)`$ degree spectrum of attention | Proved; each formula checked numerically |
| 5 | Forward = backward: conservation of the pairing; minimal-action equations and their Hopf–Lax solution; balancedness; detailed balance | Proved under stated assumptions; the continuum equations are known (optimal control, optimal transport) and are credited |
| 6 | The renormalisation group is the same semigroup | Proved as an identity; its use for compression is standard |
| 7 | Self-attention is mean curvature flow; fixed surfaces are minimal | Proved in the continuum limit for symmetric heads; checked on curves and tori |
| 8–9 | Catalogue of minimal surfaces in $`\mathbb{R}^5`$–$`\mathbb{R}^8`$; the forest as a graph | Classical theorems, assembled; the reading for networks is a hypothesis |
| 10 | Where the energy goes: three taxes | One proved in a model and measured; one bounded; one open |
| Title | A trained network *is* a forest of minimal surfaces | **Hypothesis.** Not proved here. Stated with the tests that would refute it |

The claim hierarchy. The title names the conjecture the paper is organised around, not a theorem it contains.

## 2. One operator

Let $`\mathbb{S}=\mathbb{S}^{d-1}(\sqrt d)\subset\mathbb{R}^d`$ carry its normalised surface measure $`\sigma_d`$. Fix a direction and call $`t=x_1`$ the *height*; the equator is $`t=0`$. Two operators on functions of $`x\in\mathbb{R}^d`$ do all the work: the Ornstein–Uhlenbeck operator and the Euler operator,
``` math
\mathcal{L}=\Delta-x\cdot\nabla,\qquad \mathsf{E}=x\cdot\nabla .
```

**Proposition 2.1** (height density). Under $`\sigma_d`$ the height has density
``` math
p_d(t)=c_d\Bigl(1-\frac{t^2}{d}\Bigr)^{\frac{d-3}{2}},\qquad
c_d=\frac{\Gamma(d/2)}{\sqrt{\pi d}\,\Gamma((d-1)/2)},\qquad |t|<\sqrt d,
```
with variance exactly $`1`$, and
``` math
p_d(t)=\varphi(t)\Bigl[1-\frac{\mathrm{He}_4(t)}{4d}+O(d^{-2})\Bigr],\qquad
\mathrm{He}_4(t)=t^4-6t^2+3,
```
where $`\varphi`$ is the standard normal density.

*Proof.* The first statement is the area of a latitude. For the second, $`\tfrac{d-3}{2}\log(1-t^2/d)=-\tfrac{t^2}{2}+\tfrac{3t^2}{2d}-\tfrac{t^4}{4d}+O(d^{-2})`$ and $`c_d\sqrt{2\pi}=1-\tfrac{3}{4d}+O(d^{-2})`$ by Stirling; the three $`1/d`$ terms assemble into $`-\mathrm{He}_4/4`$. $`\square`$

The leading term is the Poincaré–Borel lemma: one coordinate of a uniform point on $`\mathbb{S}^{d-1}(\sqrt d)`$ is asymptotically standard normal \[17, 35\]. The correction is the useful part: the first departure of the sphere from Gaussian space is a single fourth-order Hermite term of size $`1/(4d)`$. At $`d=784`$ that is $`3\times10^{-4}`$.

**Theorem 2.2** (the operator). For every smooth $`f`$ defined near $`\mathbb{S}`$,
``` math
\tag{1}
\boxed{\;\Delta_{\mathbb{S}}f=\mathcal{L}f-\frac1d\,\mathsf{E}(\mathsf{E}-2)f\;}
```
on $`\mathbb{S}`$, exactly, where $`\Delta_{\mathbb{S}}`$ is the Laplace–Beltrami operator of $`\mathbb{S}^{d-1}(\sqrt d)`$. In particular the right-hand side depends only on the restriction of $`f`$ to $`\mathbb{S}`$. On functions of the height alone,
``` math
\tag{2}
\Delta_{\mathbb{S}}g=\Bigl(1-\frac{t^2}{d}\Bigr)g''-\frac{d-1}{d}\,t\,g'
=\frac{1}{p_d}\frac{d}{dt}\Bigl[\Bigl(1-\frac{t^2}{d}\Bigr)p_d\,g'\Bigr].
```

*Proof.* In polar coordinates $`\Delta=\partial_r^2+\tfrac{d-1}{r}\partial_r+r^{-2}\Delta_{\mathbb{S}^{d-1}(1)}`$, and $`r\partial_r=\mathsf{E}`$, $`r^2\partial_r^2=\mathsf{E}^2-\mathsf{E}`$. On the sphere of radius $`R`$ the Laplace–Beltrami operator is $`R^{-2}\Delta_{\mathbb{S}^{d-1}(1)}`$, so $`\Delta_{\mathbb{S}}=\Delta-R^{-2}\bigl(\mathsf{E}^2+(d-2)\mathsf{E}\bigr)`$. Put $`R^2=d`$ and regroup: $`-\tfrac1d(d-2)\mathsf{E}=-\mathsf{E}+\tfrac2d\mathsf{E}`$. $`\square`$

Equation (1) has no higher-order terms. The whole difference between a sphere in $`784`$ dimensions and Gaussian space is one operator, $`\mathsf{E}(\mathsf{E}-2)`$, divided by $`784`$. It annihilates constants and quadratics, which is why second-order statistics on the sphere are exactly Gaussian.

**Corollary 2.3** (spectrum). A harmonic homogeneous polynomial $`h`$ of degree $`k`$ satisfies $`\Delta_{\mathbb{S}}h=-k\bigl(1+\tfrac{k-2}{d}\bigr)h`$. As $`d\to\infty`$ the eigenvalue tends to $`-k`$, the eigenvalue of $`\mathcal{L}`$ on the Hermite polynomial of degree $`k`$.

*Proof.* $`\Delta h=0`$ and $`\mathsf{E}h=kh`$, so $`\Delta_{\mathbb{S}}h=-kh-\tfrac1d k(k-2)h`$. $`\square`$

### 2.1 Stokes on a cap

On the closed sphere Stokes’ theorem says $`\int_{\mathbb{S}}\Delta_{\mathbb{S}}f\,d\sigma_d=0`$ and nothing more. Its content appears on a region with boundary. Let $`C_a=\{t\ge a\}`$ be a cap.

**Theorem 2.4** (Stokes on a cap). For smooth $`g`$ of the height,
``` math
\tag{3}
\int_{C_a}\Delta_{\mathbb{S}}g\,d\sigma_d=-\Bigl(1-\frac{a^2}{d}\Bigr)p_d(a)\,g'(a),
```
and as $`d\to\infty`$ this becomes Gaussian integration by parts with a boundary term,
``` math
\int_a^\infty\bigl(g''-tg'\bigr)\varphi\,dt=-\varphi(a)\,g'(a).
```
More generally, for a tangent vector field $`V`$ on $`\mathbb{S}`$, $`\int_{C_a}\operatorname{div}V\,d\sigma_d`$ equals the flux of $`V`$ through the latitude $`t=a`$, and in the limit $`\int_{\{x_1\ge a\}}(\operatorname{div}V-x\cdot V)\,d\gamma=-\int_{\{x_1=a\}}V_1\,\varphi(a)\,d\gamma_{d-1}`$.

*Proof.* Integrate the divergence form in (2) from $`a`$ to $`\sqrt d`$; the upper endpoint vanishes. $`\square`$

So *Stein’s lemma is Stokes’ theorem on the sphere, in the limit*. With $`a=-\infty`$ and $`V=g\,e_1`$ one recovers $`\mathbb{E}[g'(Z)]=\mathbb{E}[Zg(Z)]`$ \[51\]; with finite $`a`$ the boundary term is what a truncated or gated network sees.

**Corollary 2.5** (the bulk is at the boundary). The mass of a cap is its boundary density times a Mills ratio: $`\sigma_d(C_a)=p_d(a)\,M_d(a)`$ with $`M_d(a)\to(1-\Phi(a))/\varphi(a)=a^{-1}-a^{-3}+\dots`$. In the limit a fraction $`1-e^{-1}`$ of the cap lies within $`1/a`$ of its edge. The ratio of the area of a hemisphere to the area of its equator is $`\tfrac{\sqrt\pi}{2}\,\Gamma\bigl(\tfrac{d-1}{2}\bigr)/\Gamma\bigl(\tfrac d2\bigr)\sim\sqrt{\pi/(2d)}`$.

At $`d=784`$ the hemisphere holds $`0.04480`$ equators’ worth of area, against $`0.04476`$ from the asymptote. An integral over a region of a high-dimensional sphere is, to leading order, an integral over the boundary of that region. This is the orange again, stated as a tool: *to integrate over a cap, integrate over its rim and multiply by $`1/a`$*.

## 3. Every Taylor series has a Stokes integral

Taylor’s theorem in one variable is repeated integration by parts, and integration by parts is Stokes’ theorem on an interval. In $`d`$ dimensions the same move, made on the sphere, gives three exact statements. Each replaces a derivative *at a point* by an average of a derivative *over a sphere*, and so each also applies to functions that have no Taylor series.

**Theorem 3.1** (Pizzetti on $`\mathbb{S}^{d-1}(\sqrt d)`$). For real-analytic $`f`$, the average of $`f`$ over the sphere of radius $`\sqrt d`$ centred at $`x`$ is
``` math
\int f(x+y)\,d\sigma_d(y)=\sum_{k\ge0}\frac{\Delta^kf(x)}{2^k\,k!}\;
\prod_{j=0}^{k-1}\Bigl(1+\frac{2j}{d}\Bigr)^{-1}
=\Bigl[1-\frac{\Delta^2}{4d}+O(d^{-2})\Bigr]e^{\Delta/2}f(x).
```

*Proof.* By the divergence theorem the derivative in $`r`$ of the spherical mean $`M_rf`$ is $`\tfrac rd`$ times the mean of $`\Delta f`$ over the ball, which gives Darboux’s equation $`(\partial_r^2+\tfrac{d-1}{r}\partial_r)M_rf=M_r\Delta f`$. Solving as a power series in $`r`$ gives Pizzetti’s formula \[42\] $`M_rf=\Gamma(\tfrac d2)\sum_k(\tfrac r2)^{2k}\Delta^kf/(k!\,\Gamma(k+\tfrac d2))`$; set $`r^2=d`$. The product equals $`1-k(k-1)/d+O(d^{-2})`$ and $`\sum_kk(k-1)(\Delta/2)^k/k!=(\Delta/2)^2e^{\Delta/2}`$. $`\square`$

The $`k`$-th term costs one application of Stokes’ theorem. The leading term, $`e^{\Delta/2}f`$, is the Gaussian average $`\mathbb{E}f(x+Z)`$: the heat semigroup at time $`\tfrac12`$. The correction $`-\Delta^2/(4d)`$ is Proposition 2.1 again, since $`\mathbb{E}[g\,\mathrm{He}_4]=\mathbb{E}[g'''']`$.

**Theorem 3.2** (Hermite is Taylor, averaged). Let $`F(a)=\mathbb{E}f(a+Z)`$ be the Gaussian smoothing of $`f`$. Then the Hermite expansion of $`f`$ is the Taylor expansion of $`F`$:
``` math
f(t)=\sum_{k\ge0}a_k\,\mathrm{He}_k(t),\qquad a_k=\frac{F^{(k)}(0)}{k!}=\frac{\mathbb{E}[f^{(k)}(Z)]}{k!},
```
the last form holding whenever $`f^{(k)}`$ exists, and the first for every $`f\in L^2(\varphi)`$.

*Proof.* $`\mathbb{E}[f\,\mathrm{He}_k]=\mathbb{E}[f^{(k)}]`$ by $`k`$ applications of Stein’s lemma, and $`\mathbb{E}[\mathrm{He}_k^2]=k!`$. Differentiating $`F`$ under the integral gives $`F^{(k)}(0)=\mathbb{E}[f\,\mathrm{He}_k]`$ with no smoothness assumed. $`\square`$

The rectifier has no Taylor series at the origin, but $`F(a)=a\Phi(a)+\varphi(a)`$ does: $`F=\tfrac{1}{\sqrt{2\pi}}+\tfrac a2+\tfrac{a^2}{2\sqrt{2\pi}}-\tfrac{a^4}{24\sqrt{2\pi}}+\dots`$, and these are its Hermite coefficients. This is the precise sense in which a non-smooth activation “has a Taylor series in high dimensions”: the network never sees $`f`$, only $`f`$ averaged over the equatorial band.

**Theorem 3.3** (dimension shift). Let $`G_k`$ be the monic zonal harmonic of degree $`k`$ on $`\mathbb{S}^{d-1}(\sqrt d)`$ (a rescaled Gegenbauer polynomial) and $`f=\sum_ka_k^{(d)}G_k`$. Then
``` math
\tag{4}
a_k^{(d)}=\frac{1}{k!}\,
\frac{\mathbb{E}_d\bigl[(1-t^2/d)^k\,f^{(k)}(t)\bigr]}{\mathbb{E}_d\bigl[(1-t^2/d)^k\bigr]},
```
that is, the degree-$`k`$ coefficient on $`\mathbb{S}^{d-1}`$ is the average of the $`k`$-th derivative over the height distribution of $`\mathbb{S}^{d+2k-1}`$ at the same radius.

*Proof.* Rodrigues’ formula: $`G_k\,p_d\propto(d/dt)^k\bigl[(1-t^2/d)^k p_d\bigr]`$. Integrate by parts $`k`$ times and normalise with $`f=G_k`$. $`\square`$

*Each integration by parts raises the dimension of the sphere by two.* As $`d\to\infty`$ the tilt disappears and (4) becomes Theorem 3.2. The basis itself converges with an explicit first correction.

**Proposition 3.4** (zonal harmonics to Hermite).
``` math
G_k=\mathrm{He}_k+\frac1d\Bigl[k(k-1)(k-2)\,\mathrm{He}_{k-2}+\tfrac14k(k-1)(k-2)(k-3)\,\mathrm{He}_{k-4}\Bigr]+O(d^{-2}).
```

*Proof.* First-order perturbation theory for (1). Write $`G_k=\mathrm{He}_k+\tfrac1du`$; then $`(\mathcal{L}+k)u=\bigl(\mathsf{E}(\mathsf{E}-2)-k(k-2)\bigr)\mathrm{He}_k`$. Using $`t\,\mathrm{He}_j=\mathrm{He}_{j+1}+j\mathrm{He}_{j-1}`$ the right side is $`2k(k-1)(k-2)\mathrm{He}_{k-2}+k(k-1)(k-2)(k-3)\mathrm{He}_{k-4}`$, and $`(\mathcal{L}+k)\mathrm{He}_{k-2j}=2j\,\mathrm{He}_{k-2j}`$. $`\square`$

For $`k\le2`$ there is no correction at all. For $`k=3`$ the formula gives $`t^3-3t+6t/d`$ against the exact $`t^3-3dt/(d+2)`$.

<figure data-latex-placement="h">
<img src="figures/fig1_toolkit.png" />
<figcaption>Left: the height density on <math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mrow><msup><mi mathvariant="double-struck">𝕊</mi><mrow><mi>d</mi><mo>−</mo><mn>1</mn></mrow></msup><mo stretchy="false" form="prefix">(</mo><msqrt><mi>d</mi></msqrt><mo stretchy="false" form="postfix">)</mo></mrow><annotation encoding="application/x-tex">\mathbb{S}^{d-1}(\sqrt d)</annotation></semantics></math> against the Gaussian. Centre: <math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mi>d</mi><annotation encoding="application/x-tex">d</annotation></semantics></math> times their difference, collapsing onto <math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mrow><mi>−</mi><msub><mrow><mi mathvariant="normal">H</mi><mi mathvariant="normal">e</mi></mrow><mn>4</mn></msub><mi>φ</mi><mi>/</mi><mn>4</mn></mrow><annotation encoding="application/x-tex">-\mathrm{He}_4\varphi/4</annotation></semantics></math> (Proposition 2.1). Right: the degree spectrum of the attention kernel <math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><msup><mi>e</mi><mrow><mi>β</mi><mi>u</mi></mrow></msup><annotation encoding="application/x-tex">e^{\beta u}</annotation></semantics></math> (Theorem 4.1).</figcaption>
</figure>

| Object | On $`\mathbb{S}^{d-1}(\sqrt d)`$ (exact) | First two terms in $`1/d`$ |
|:---|:---|:---|
| Height density | $`c_d(1-t^2/d)^{(d-3)/2}`$ | $`\varphi\,[1-\mathrm{He}_4/(4d)]`$ |
| Laplacian | $`\Delta_{\mathbb{S}}`$ | $`\mathcal{L}-\tfrac1d\mathsf{E}(\mathsf{E}-2)`$ (exact) |
| Eigenvalue, degree $`k`$ | $`-k(k+d-2)/d`$ | $`-k-k(k-2)/d`$ (exact) |
| Stokes on a cap | flux $`-(1-a^2/d)p_d(a)g'(a)`$ | $`-\varphi(a)g'(a)\,[1-\dots]`$ |
| Average over the sphere | Pizzetti series | $`[1-\Delta^2/(4d)]\,e^{\Delta/2}`$ |
| Zonal basis | Gegenbauer $`G_k`$ | $`\mathrm{He}_k+\tfrac1d[\dots]`$ (Prop. 3.4) |
| Coefficient of degree $`k`$ | $`\tfrac{1}{k!}\mathbb{E}_{d+2k}[f^{(k)}]`$ | $`\tfrac1{k!}\mathbb{E}[f^{(k)}(Z)]`$ |
| Number of harmonics | $`N(d,k)=\binom{d+k-1}{k}-\binom{d+k-3}{k-2}`$ | $`d^k/k!`$ |

The toolkit. Every row is verified in `stokes_sphere_checks.py`.

## 4. Functions in high dimension: degree is cost

### 4.1 A sigmoid at $`d=784`$

Take two points $`x,x'\in\mathbb{S}`$ with $`\langle x,x'\rangle=d\rho`$, and a random direction $`w`$. The pre-activations $`z=\langle w,x\rangle`$, $`z'=\langle w,x'\rangle`$ are, to the accuracy of Proposition 2.1, jointly normal with correlation $`\rho`$, and for any activation $`s=\sum_ka_k\mathrm{He}_k`$,
``` math
\tag{5}
\mathbb{E}\bigl[s(z)s(z')\bigr]=\sum_{k\ge0}c_k^2\,\rho^k,\qquad c_k^2=k!\,a_k^2 .
```
This is the dual activation of \[16\]; by Schoenberg’s theorem \[46\] every rotation-invariant kernel on the sphere has this form. Two unrelated images have $`\rho\approx d^{-1/2}=0.036`$, so the term of degree $`k`$ is suppressed by $`d^{-k/2}`$: for $`\tanh`$ at $`\rho=784^{-1/2}`$ the linear term carries $`0.99993`$ of the kernel (check 11b). *Between typical points, every smooth activation in $`784`$ dimensions is linear to four digits.* The expansion parameter of the Taylor series is not small because the function is flat. It is small because the sphere is high-dimensional.

### 4.2 Why the cheap approximation is not enough

The degree-$`k`$ harmonics on $`\mathbb{S}^{d-1}`$ span a space of dimension $`N(d,k)\sim d^k/k!`$. In $`784`$ dimensions there are $`1.586\times10^{10}`$ polynomials of degree four. A method that uses a fixed kernel (5) can fit the component of degree $`k`$ only with about $`d^k`$ samples \[25\]; with $`n=d^{k+\delta}`$ samples it learns exactly the projection onto degree $`\le k`$ and nothing above. So the asymptotic expansion that makes a single neuron trivial is the same expansion that makes a fixed feature map useless beyond low degree. The work of training is to rotate the weights until the directions that matter are no longer typical, that is, until $`\rho`$ is of order one along them and the series (5) no longer truncates. Section 10 prices that rotation.

### 4.3 The degree of an attention head

An attention head weights key $`y`$ for query $`x`$ by $`\exp(\beta u)`$, where $`u=\langle x,By\rangle/\sqrt{d}`$ is, for unrelated tokens, a standard normal variable, and $`\beta`$ is the standard deviation of the logits.

**Theorem 4.1** (Poisson spectrum). In the Gaussian limit $`e^{\beta u}=e^{\beta^2/2}\sum_k\beta^k\mathrm{He}_k(u)/k!`$, and the share of the squared norm of the kernel carried by degree $`k`$ is
``` math
\pi_k=e^{-\beta^2}\frac{\beta^{2k}}{k!},
```
a Poisson distribution with mean $`\beta^2`$. On $`\mathbb{S}^{d-1}(\sqrt d)`$ the same shares are obtained from (4) and converge to $`\pi_k`$ at rate $`1/d`$.

*Proof.* $`e^{\beta u-\beta^2/2}`$ is the generating function of $`\mathrm{He}_k/k!`$, and $`\mathbb{E}[\mathrm{He}_k^2]=k!`$. $`\square`$

*The inverse temperature of a head is the square root of the polynomial degree it computes.* A head with logit standard deviation $`\beta=1`$ is ninety-nine percent contained in degree $`\le4`$; at $`\beta=2`$, degree $`\le9`$; at $`\beta=4`$, degree $`\le25`$ (check 10c: the 99th percentile is $`\beta^2+2.33\beta`$). Linear attention is the truncation at degree one and is accurate exactly when $`\beta^2\ll1`$. This is the statement of *An Approach to the Simplex Transformer* that few random features suffice only for narrow heads, in closed form: the number of features needed is $`\sum_{k\le\beta^2+2.33\beta}N(d_h,k)`$, which is polynomial in the head dimension $`d_h`$ with exponent $`\approx\beta^2`$. We measure $`\beta^2`$ for trained heads in Section 10.

## 5. The forward = backward equation

### 5.1 Two flows and one conservation law

Read depth as time. A residual network with normalisation moves each token on the sphere by $`\dot x=v_\theta(x,t)`$, $`t\in[0,L]`$, with $`v`$ tangent to $`\mathbb{S}`$ \[9, 23\]. Let $`\rho_t`$ be the distribution of tokens at depth $`t`$ and let the loss be $`\mathcal L=\int\ell\,d\rho_L`$. Two fields are transported:
``` math
\begin{aligned}
\text{forward:}\quad&\partial_t\rho_t+\operatorname{div}(\rho_tv)=0,&\rho_0&=\text{data},\qquad(6)\\
\text{backward:}\quad&\partial_t\lambda_t+\langle v,\nabla\lambda_t\rangle=0,&\lambda_L&=\ell.\qquad(7)
\end{aligned}
```
The first is conservation of mass, which is Stokes’ theorem on the closed sphere. The second says that $`\lambda_t(x)`$ is the loss eventually incurred by a token now at $`x`$; its gradient is what back-propagation computes.

**Theorem 5.1** (forward and backward are adjoint). For every $`t\in[0,L]`$,
``` math
\int\lambda_t\,d\rho_t=\mathcal L ,
```
and for a variation $`\delta v`$ of the velocity field,
``` math
\tag{8}
\delta\mathcal L=\int_0^L\!\!\int_{\mathbb{S}}\rho_t\,\bigl\langle\nabla\lambda_t,\delta v_t\bigr\rangle\,d\sigma\,dt .
```

*Proof.* $`\tfrac{d}{dt}\int\lambda\rho=\int(\partial_t\lambda)\rho-\int\lambda\,\operatorname{div}(\rho v)
=\int\rho(\partial_t\lambda+\langle v,\nabla\lambda\rangle)=0`$, the middle step being Stokes’ theorem with no boundary. For (8) perturb (6) and integrate $`\tfrac{d}{dt}\int\lambda\,\delta\rho`$ in the same way. $`\square`$

The gradient of the loss with respect to any parameter is the pairing of the forward density with the backward gradient (check 14 confirms (8), with its sign, against finite differences on $`\mathbb{S}^2`$). This is the first and weakest sense of forward = backward: it holds for every network, trained or not. It already locates the difficulty. At initialisation $`\rho_t`$ is spread over the equatorial band of every direction and $`\nabla\lambda_t`$ has size $`d^{-1/2}`$ along each of them, so the integrand in (8) is small everywhere.

### 5.2 Fully learnt

If nothing constrains $`v`$, stationarity of (8) forces $`\rho_t\nabla\lambda_t=0`$: the backward field is flat on the support of the data. That is true but empty. The informative condition appears when transport is paid for. Add to the loss the kinetic energy $`\tfrac12\int_0^L\!\int\rho_t|v|^2`$, the continuum form of weight decay on a residual branch and the Benamou–Brenier action \[5\].

**Theorem 5.2** (the forward = backward system). At a stationary point of the loss plus the kinetic energy, $`\int\ell\,d\rho_L+\tfrac12\int_0^L\!\int\rho_t|v|^2`$, over all tangent velocity fields,
``` math
\tag{9}
v=-\nabla\lambda,\qquad
\partial_t\rho-\operatorname{div}(\rho\,\nabla\lambda)=0,\qquad
\partial_t\lambda-\tfrac12|\nabla\lambda|^2=0,
```
with $`\rho_0`$ the data and $`\lambda_L=\ell`$.

*Proof.* With the kinetic term the costate equation acquires a source, $`\partial_t\lambda+\langle v,\nabla\lambda\rangle=-\tfrac12|v|^2`$, and stationarity in $`v`$ reads $`\rho(v+\nabla\lambda)=0`$. Substitute. $`\square`$

This system is not new: it is the optimality system of optimal transport with a terminal cost and of first-order mean-field games \[31, 54\], and its relevance to deep learning was identified in \[20, 38\]. What the sphere adds is that it can be solved.

**Corollary 5.3** (solution). On $`\mathbb{S}`$ with geodesic distance $`\operatorname{dist}`$, the viscosity solution of the third equation in (9) is the Hopf–Lax formula
``` math
\lambda_t(x)=\min_{y\in\mathbb{S}}\Bigl[\ell(y)+\frac{\operatorname{dist}(x,y)^2}{2(L-t)}\Bigr],
```
and consequently, at the optimum:

1.  every token travels along a great circle at constant speed from its input to its output;

2.  the kinetic energy $`\int\rho_t|v|^2`$ is the same at every depth: each layer does equal work;

3.  the velocity field is a gradient, so its Jacobian is symmetric;

4.  two tokens that start at different points do not meet before the last layer.

*Proof.* Hopf–Lax is standard for Hamiltonian $`\tfrac12|p|^2`$ on a complete Riemannian manifold (check 13 verifies it on the circle). Characteristics are geodesics traversed at speed $`|\nabla\lambda|`$, constant along each; (ii) follows by integrating over tokens; (iii) is $`v=-\nabla\lambda`$; (iv) is the non-crossing property of displacement interpolation \[54; Ch. 8\]. $`\square`$

These are four measurable predictions about a trained network, and Section 10 measures three of them. They are predictions for a network at a minimum of loss plus transport cost; a network that is merely trained need not satisfy them, and the measured gap is the interesting quantity.

### 5.3 The viscous case is linear, and diagonal

Real training is noisy. Replace deterministic transport by a diffusion with noise level $`\nu`$. The Hopf–Cole substitution $`\lambda=-2\nu\log\psi`$ turns the Hamilton–Jacobi equation into a backward heat equation, and the optimal density factorises \[36\]:
``` math
\tag{10}
\rho_t=\hat\psi_t\,\psi_t,\qquad
\partial_t\hat\psi=\nu\Delta_{\mathbb{S}}\hat\psi,\qquad -\partial_t\psi=\nu\Delta_{\mathbb{S}}\psi .
```
*The distribution of tokens at any depth is a product of one function that has diffused forward from the data and one that has diffused backward from the loss.* This is the second and sharper sense of forward = backward. By Theorem 2.2 both factors evolve under $`\mathcal{L}-\tfrac1d\mathsf{E}(\mathsf{E}-2)`$, which is diagonal in harmonic degree: the component of degree $`k`$ decays at rate $`\nu k(1+\tfrac{k-2}{d})`$ in each direction of time. In high dimension the equilibrium equations of training are linear and are solved by reading off Table 2. The naive version of this argument, applying Hopf–Cole to the inviscid equation (9) and concluding that the solution is a Gaussian ground state, is wrong: without viscosity there is no heat equation, and the ground state of the heat equation on a closed sphere is the constant.

### 5.4 Discrete layers: balancedness

The same statement has an exact form for weight matrices.

**Proposition 5.4** (balanced layers). Let $`f=W_m\cdots W_1`$ with any loss and weight decay $`\gamma>0`$. Under gradient flow, $`\tfrac{d}{dt}\bigl(W_\ell W_\ell^{\!\top}-W_{\ell+1}^{\!\top}W_{\ell+1}\bigr)
=-2\gamma\bigl(W_\ell W_\ell^{\!\top}-W_{\ell+1}^{\!\top}W_{\ell+1}\bigr)`$. Hence at any stationary point, and exponentially fast along the whole trajectory,
``` math
W_\ell W_\ell^{\!\top}=W_{\ell+1}^{\!\top}W_{\ell+1}.
```
For a rectifier network the same holds neuron by neuron: the squared norm of the weights into a unit equals that of the weights out of it.

*Proof.* $`W_{\ell+1}^{\!\top}\nabla_{W_{\ell+1}}\mathcal L=(\nabla_{W_\ell}\mathcal L)W_\ell^{\!\top}`$, because both sides are the gradient with respect to the product $`W_{\ell+1}W_\ell`$ transported to the intermediate space; so the loss terms cancel in the derivative \[2, 19\], leaving the decay. $`\square`$

The left side is the covariance a layer *writes*; the right side is the covariance the next layer *reads*. Without weight decay the difference is conserved, a Noether charge of the rescaling symmetry; with it, the charge decays to zero (check 15: from $`2.34`$ to $`10^{-13}`$). The self-duality observed at the last layer of trained classifiers, where the classifier’s weights equal the class means \[41\], is the instance $`\ell=m-1`$.

### 5.5 Attention: forward = backward is detailed balance

For tokens $`x_1,\dots,x_N`$ a head forms $`W_{ij}=\exp(\beta\langle x_i,Bx_j\rangle)`$, $`A=D^{-1}W`$ with $`D=\operatorname{diag}(W\mathbf 1)`$, and outputs $`Av`$. The forward pass applies $`A`$ to values; the backward pass applies $`A^{\!\top}`$ to gradients.

**Proposition 5.5**. $`DA=A^{\!\top}D`$ if and only if $`W`$ is symmetric, which holds for all token configurations if and only if $`B=B^{\!\top}`$. In that case $`A^{\!\top}=DAD^{-1}`$: the backward operator is the forward operator in the stationary measure of the attention chain.

An attention head is a Markov chain on tokens, and for a head forward = backward is reversibility. The antisymmetric part of $`B=Q^{\!\top}K`$ is the head’s arrow of time. This connects to the Lévy-area tensor of *The Covariance Matrix Is a Chart*, which vanishes exactly for reversible processes. Causal language models are not reversible and should not be expected to become so; the prediction is narrower and is tested in Section 10: the antisymmetric share of $`B`$ measures how much of a head is doing directed, order-dependent work.

## 6. Renormalisation: the same semigroup

A renormalisation group is a semigroup of coarse-grainings together with the list of how fast each observable decays under it. On the sphere that semigroup is the heat flow $`e^{\tau\Delta_{\mathbb{S}}}`$, and Corollary 2.3 is the list:
``` math
e^{\tau\Delta_{\mathbb{S}}}h_k=e^{-\tau k(1+\frac{k-2}{d})}h_k .
```
Degree is scaling dimension. Constants are conserved; the linear component (degree one) is the most relevant direction; high degrees are irrelevant and die first. In the limit this is Mehler’s formula: the noise operator $`T_\rho f(x)=\mathbb{E}f(\rho x+\sqrt{1-\rho^2}Z)`$ satisfies $`T_\rho\mathrm{He}_k=\rho^k\mathrm{He}_k`$ (check 12b). The following are the same statement.

- **A random layer.** By (5) a wide layer maps correlation $`\rho`$ to $`\kappa(\rho)=\sum c_k^2\rho^k`$. Iterating $`\kappa`$ over depth is a renormalisation recursion with fixed points and a relevance exponent $`\kappa'(1)`$; its critical surface is the “edge of chaos” at which deep networks are initialised \[43, 47\].

- **Diffusion models.** Adding noise applies $`T_\rho`$ and removes degrees from the top down; the learned reverse process restores them. This is Polchinski’s exact renormalisation equation \[12\].

- **The forward = backward factors.** $`\hat\psi`$ and $`\psi`$ in (10) are the data and the loss, each coarse-grained from its own end.

- **Markets.** In *The Renormalization Group of a Market* the Gaussian law is the fixed point of time aggregation and excess kurtosis is the leading irrelevant coupling. Here the Gaussian measure is the fixed point of $`d\to\infty`$ and the leading irrelevant coupling is $`\mathrm{He}_4/(4d)`$.

What the renormalisation group does *not* give is the training itself. In physics the coarse-graining is known in advance because the symmetries are. A network has to discover which directions are relevant, and before it has done so the flow above is isotropic and says only that everything looks linear (Section 4). After training, the picture is useful and standard: directions along which the loss is invariant are irrelevant operators, and pruning, low-rank adaptation \[30\], distillation and quantisation are ways of integrating them out. The question of energy is therefore a question about discovery, and Section 10 treats it as one.

## 7. Self-attention is mean curvature flow

This section contains the result on which the title rests.

Let tokens be samples from a density $`\rho`$ on a smooth $`m`$-dimensional submanifold $`M`$ of the unit sphere $`\mathbb{S}^{d-1}`$ (unit radius is convenient here; rescale at the end). Take a head with $`Q^{\!\top}K=\beta I`$ and value matrix $`V=I`$, followed by projection back to the sphere, which is what the normalisation does.

**Theorem 7.1** (attention is mean curvature flow plus mean shift). As the number of tokens tends to infinity and then $`\beta\to\infty`$, the attention update of a token at $`x\in M`$ is
``` math
\tag{11}
\frac{\int_M e^{\beta\langle x,y\rangle}\,y\,\rho(y)\,dy}{\int_M e^{\beta\langle x,y\rangle}\rho(y)\,dy}-x
=\frac1\beta\Bigl[\tfrac12\vec{H}(x)+\nabla_M\log\rho(x)\Bigr]+O(\beta^{-2}),
```
where $`\vec{H}=\Delta_Mx`$ is the mean curvature vector of $`M`$ in $`\mathbb{R}^d`$. After projection to the sphere the normal component of the motion is $`\tfrac1{2\beta}\vec{H}_{\mathbb{S}}`$, where $`\vec{H}_{\mathbb{S}}`$ is the mean curvature vector of $`M`$ *within* the sphere.

*Proof.* On the unit sphere $`e^{\beta\langle x,y\rangle}=e^{\beta}e^{-\beta|x-y|^2/2}`$, a Gaussian kernel of variance $`\varepsilon=1/\beta`$ in the ambient distance. For such a kernel and any smooth $`f`$ on $`M`$, $`K_\varepsilon(f\rho)/K_\varepsilon\rho=f+\varepsilon\bigl(\tfrac12\Delta_Mf+\langle\nabla f,\nabla\log\rho\rangle\bigr)+O(\varepsilon^2)`$ \[3, 11\]; the curvature corrections to the kernel cancel in the ratio at this order. Apply this to the coordinate functions $`f=x`$ and use Beltrami’s formula $`\Delta_Mx=\vec{H}`$. Finally $`\vec{H}=\vec{H}_{\mathbb{S}}-m\,x`$, and the radial part $`-mx`$ is removed by the projection. $`\square`$

**Corollary 7.2** (what attention leaves fixed). A submanifold of the sphere is carried into itself by self-attention, to leading order, if and only if it is a minimal submanifold of the sphere. It is fixed pointwise if in addition the tokens are uniformly distributed on it.

So the two terms of (11) have different jobs. The tangential term, $`\nabla\log\rho/\beta`$, is mean shift: it moves tokens along the manifold towards where tokens already are, and is the clustering studied in \[23, 24\]. The normal term, $`\vec{H}/(2\beta)`$, moves the manifold itself, and it moves it the way a soap film moves: down the gradient of area. Attention does not merely resemble an energy-minimising physical process. In this limit it *is* the area-decreasing flow, with $`1/(2\beta)`$ as the time step.

Checks 21a–c verify (11) directly by applying the attention formula to points on a curve or surface: a latitude circle at height $`h`$ on $`\mathbb{S}^2`$ moves by $`h/(2\beta\sqrt{1-h^2})`$, its geodesic curvature over $`2\beta`$, and a great circle does not move ($`5\times10^{-17}`$); in $`\mathbb{S}^3`$ the Clifford torus is fixed to $`10^{-15}`$ while the torus with radii $`(0.6,0.8)`$ moves by $`4.870\times10^{-4}`$ against the predicted $`H/(2\beta)=4.861\times10^{-4}`$; a non-uniform density on a great circle drifts by $`\nabla\log\rho/\beta`$ to four digits.

<figure data-latex-placement="h">
<img src="figures/fig2_mcf.png" style="width:80.0%" />
<figcaption>One attention step applied to points on a surface in the sphere (<math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mrow><mi>β</mi><mo>=</mo><mn>600</mn></mrow><annotation encoding="application/x-tex">\beta=600</annotation></semantics></math>). Left: the normal displacement, times <math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mrow><mn>2</mn><mi>β</mi></mrow><annotation encoding="application/x-tex">2\beta</annotation></semantics></math>, against the mean curvature of the surface, for sixteen tori in <math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><msup><mi mathvariant="double-struck">𝕊</mi><mn>3</mn></msup><annotation encoding="application/x-tex">\mathbb{S}^3</annotation></semantics></math> and twelve latitude circles in <math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><msup><mi mathvariant="double-struck">𝕊</mi><mn>2</mn></msup><annotation encoding="application/x-tex">\mathbb{S}^2</annotation></semantics></math>; the dashed line is Theorem 7.1. Right: among tori, only the Clifford torus is left in place.</figcaption>
</figure>

### 7.1 Heads are charts

A head with symmetric $`B=\beta P`$, $`P`$ a projection onto a subspace $`E_h`$, measures distance only within $`E_h`$. Its kernel sees the shadow of the data on $`E_h`$, and Theorem 7.1 applies to the shadow: *each head flows its own projection of the data manifold by mean curvature*. Several heads with orthogonal subspaces have a simple common fixed point.

**Proposition 7.3** (the multi-head fixed point). Let $`\mathbb{R}^d=E_1\oplus\dots\oplus E_H`$ and let $`M=\mathbb{S}^{p_1}(r_1)\times\dots\times\mathbb{S}^{p_H}(r_H)`$ with $`\mathbb{S}^{p_h}(r_h)`$ a great sphere of a $`(p_h+1)`$-dimensional subspace of $`E_h`$ and $`\sum r_h^2=1`$. Then $`M`$ is minimal in the unit sphere if and only if
``` math
r_h^2=\frac{p_h}{m},\qquad m=\sum_hp_h .
```

*Proof.* By Takahashi’s theorem (Theorem 7.4 below) minimality is $`\Delta_Mx=-mx`$. On the factor $`h`$ the coordinates are linear functions on a sphere of radius $`r_h`$, with eigenvalue $`p_h/r_h^2`$. $`\square`$

The condition $`r_h^2\propto p_h`$ says that every coordinate carries the same variance, which is what a normalisation layer enforces on average. The generalised Clifford torus is therefore the natural candidate for what $`H`$ heads hold when nothing else is asked of them: a product of great spheres, one per head, with radii fixed by dimension counting. Section 8 lists its low-dimensional members.

### 7.2 Minimal means spectral

**Theorem 7.4** (Takahashi \[52\]). An isometric immersion $`x:M^m\to\mathbb{S}^{n}(1)`$ is minimal if and only if its coordinate functions are eigenfunctions of the Laplacian of $`M`$ with eigenvalue $`m`$: $`\Delta_Mx=-mx`$.

The consequence for representation learning is immediate and, I think, under-used. *A representation that is a minimal surface in the sphere is an embedding of the data by Laplace eigenfunctions*, all with the same eigenvalue. Laplacian eigenmaps, diffusion maps and the spectral form of contrastive learning construct such embeddings on purpose; Theorem 7.1 says attention flows towards one. Conversely, the feature maps of Section 4 are minimal surfaces already: the degree-$`k`$ harmonics embed $`\mathbb{S}^n`$ of radius $`\sqrt{k(k+n-1)/n}`$ minimally into a sphere of dimension $`N(n+1,k)-1`$ \[18\]. For $`n=2`$, $`k=2`$ this is the Veronese surface in $`\mathbb{S}^4`$, at radius $`\sqrt3`$ (check 20d). A polynomial feature map of fixed degree is a soap film.

### 7.3 The world-sheet

Put Sections 5 and 7 together. Follow the data manifold through depth: $`(x,t)\mapsto\Phi_t(x)`$ sweeps out an $`(m+1)`$-dimensional sheet. Along depth, forward = backward makes each fibre a geodesic (Corollary 5.3). Across the data, attention applies $`\tfrac12\Delta_M`$ to the position (Theorem 7.1). A map that is harmonic in both directions and isometric is, by the theorem of Eells and Sampson \[21\], a minimal immersion. That is the precise form of the conjecture in the title.

**Hypothesis 7.5** (forest of minimal surfaces). At a minimum of loss plus transport cost, the residual stream of a transformer, restricted to the subspace read by each head, is close to a minimal submanifold of the sphere, and the world-sheet swept through depth is close to a harmonic map. Departures from minimality are carried by the antisymmetric parts of the heads (Proposition 5.5), by non-uniform density (the mean-shift term), and by the feed-forward blocks.

It is a hypothesis because real heads are not symmetric, values are not the identity, $`\beta`$ is finite, and the feed-forward blocks are not a diffusion. It is testable because Theorem 7.4 gives a scalar test: regress $`\Delta_Mx`$ on $`x`$ over the token cloud, using the graph Laplacian of the attention matrix itself, and measure the residual.

## 8. A catalogue: minimal surfaces in $`\mathbb{R}^5`$ to $`\mathbb{R}^8`$

If representations are assembled from minimal submanifolds of spheres, it is worth knowing what there is to assemble from. In low ambient dimension the list is short and almost every entry is an explicit harmonic map. Table 3 gives the closed minimal submanifolds of $`\mathbb{S}^{N-1}\subset\mathbb{R}^N`$ for $`N=5,\dots,8`$ that are known in closed form, with $`m`$ the dimension, $`|A|^2`$ the squared norm of the second fundamental form, and the area for Clifford hypersurfaces relative to the great sphere of the same dimension.

| In | Surface | $`m`$ | $`|A|^2`$ | Given by | As a feature map |
|:---|:---|:---|:---|:---|:---|
| all | Great sphere $`\mathbb{S}^m`$ | any | $`0`$ | linear functions | a linear projection |
| $`\mathbb{R}^5`$ | Clifford $`\mathbb{S}^1\!\times\mathbb{S}^2`$ | 3 | 3 | linear on each factor; area $`1.540`$ | two normalised blocks |
|  | Veronese $`\mathbb{RP}^2`$ \[18\] | 2 | $`4/3`$ | quadratic harmonics of $`\mathbb{S}^2(\sqrt3)`$ | $`x\mapsto xx^{\!\top}-\tfrac13I`$ |
|  | Cartan isoparametric \[7\] | 3 | 6 | level set of Cartan’s cubic | tube around the Veronese |
| $`\mathbb{R}^6`$ | Clifford $`\mathbb{S}^1\!\times\mathbb{S}^3`$, $`\mathbb{S}^2\!\times\mathbb{S}^2`$ | 4 | 4 | linear; areas $`1.530`$, $`1.500`$ | two blocks |
|  | $`\mathbb{S}^1\!\times\mathbb{S}^1\!\times\mathbb{S}^1`$, radii $`3^{-1/2}`$ | 3 | — | linear; codimension 2 | three phases |
|  | Harvey–Lawson torus \[27\] | 2 | — | flat, Legendrian in $`\mathbb{S}^5`$ | three phases, one constraint |
|  | Isoparametric, 4 curvatures | 4 | 12 | level set of a quartic | — |
| $`\mathbb{R}^7`$ | Clifford $`\mathbb{S}^1\!\times\mathbb{S}^4`$, $`\mathbb{S}^2\!\times\mathbb{S}^3`$ | 5 | 5 | linear; areas $`1.526`$, $`1.487`$ | two blocks |
|  | Borůvka sphere \[18\] | 2 | — | cubic harmonics of $`\mathbb{S}^2(\sqrt6)`$ | cubic features |
| $`\mathbb{R}^8`$ | Clifford $`\mathbb{S}^1\!\times\mathbb{S}^5`$, $`\mathbb{S}^2\!\times\mathbb{S}^4`$, $`\mathbb{S}^3\!\times\mathbb{S}^3`$ | 6 | 6 | linear; areas $`1.524`$, $`1.481`$, $`1.473`$ | two blocks; **cones stable** |
|  | Cartan $`SU(3)/T^2`$ \[7\] | 6 | 12 | level set of a cubic | tube around $`\mathbb{CP}^2`$ |
|  | Veronese $`\mathbb{CP}^2`$ | 4 | — | quadratic (Hermitian) | $`z\mapsto zz^{*}-\tfrac13I`$ |
|  | Isoparametric, 4 and 6 curvatures \[40\] | 6 | 18, 30 | level sets, degree 4 and 6 | — |

Closed minimal submanifolds of $`\mathbb{S}^{N-1}\subset\mathbb{R}^N`$, $`N=5`$ to $`8`$, known in closed form. Every surface minimal in a smaller sphere also appears, totally geodesically, in each larger one, as do Lawson’s embedded surfaces of every genus in $`\mathbb{S}^3`$ \[33\] and Hsiang’s non-equatorial embedded hyperspheres \[29\]. For a minimal isoparametric hypersurface with $`g`$ principal curvatures $`|A|^2=(g-1)m`$, and $`g\in\{1,2,3,4,6\}`$ \[40\]. Clifford entries are verified in check 20.

Three facts organise the table.

##### The gap.

By Simons’ inequality \[49\] a closed minimal hypersurface of $`\mathbb{S}^{m+1}`$ with $`|A|^2\le m`$ is either a great sphere ($`|A|^2=0`$) or has $`|A|^2\equiv m`$, and the second case is exactly the Clifford hypersurfaces \[8\]. Nothing lies between flat and Clifford. For the conjecture of this paper that is a sharp prediction: representations held by pairs of heads should be bimodal in bending, not spread over a continuum.

##### Why eight.

The cone over a minimal hypersurface $`M^m\subset\mathbb{S}^{m+1}`$ with constant $`|A|^2`$ is stable if and only if $`|A|^2\le(m-1)^2/4`$. For a Clifford hypersurface $`|A|^2=m`$, and
``` math
m\le\frac{(m-1)^2}{4}\iff m^2-6m+1\ge0\iff m\ge3+2\sqrt2=5.83 .
```
So the first stable singular cones have $`m=6`$ and live in $`\mathbb{R}^8`$ (check 20c). In $`\mathbb{R}^8`$ the cones over $`\mathbb{S}^3\times\mathbb{S}^3`$ and $`\mathbb{S}^2\times\mathbb{S}^4`$ are area-minimising \[6, 34\]; the cone over $`\mathbb{S}^1\times\mathbb{S}^5`$ is stable but not minimising. In $`\mathbb{R}^7`$ and below every area-minimising hypersurface is smooth \[49\].

##### What this does and does not say about networks.

It is tempting to read the last paragraph as a design rule: keep representations at seven dimensions or fewer and their decision surfaces cannot develop singularities. The inference fails, and it is worth saying exactly why.

**Objection 1** (the seven-dimensional bet). Simons’ theorem concerns *hypersurfaces*: area-minimisers of codimension one in an ambient space of dimension at most seven. A seven-dimensional data manifold in a $`4096`$-dimensional residual stream has codimension $`4089`$. In codimension two and higher, area-minimising surfaces can be singular in every dimension: every complex subvariety of $`\mathbb C^n`$ is area-minimising \[22\], so the two planes $`\{zw=0\}`$ in $`\mathbb C^2=\mathbb{R}^4`$ minimise area and cross, and the special Lagrangian cone over the Harvey–Lawson torus is a three-dimensional area-minimiser in $`\mathbb{R}^6`$ with a singular point \[27\]. Dimension eight is a threshold for decision boundaries in an eight-dimensional feature space. It is not a threshold for the intrinsic dimension of data.

**Objection 2** (the five-dimensional bet). The unit ball has maximal volume in dimension five ($`8\pi^2/15=5.264`$) and the unit sphere maximal area in dimension seven ($`16\pi^3/15=33.07`$). Neither is a property of dimension. The volume of a ball of radius $`R`$ peaks near $`d=2\pi R^2`$: at $`d=5`$ for $`R=1`$, at $`d=24`$ for $`R=2`$, at $`d=56`$ for $`R=3`$ (check 17). Comparing volumes across dimensions compares quantities with different units; the peak moves with the choice of unit.

What replaces the two bets is a pair of dimension counts that do follow from the toolkit.

**Heuristic 8.1** (affordable dimension). With $`n`$ samples, structure of degree $`k`$ can be resolved in at most $`r`$ dimensions where $`N(r,k)\approx n`$, that is $`r\approx(k!\,n)^{1/k}`$. For $`n=6\times10^4`$ and $`k=4`$ this is $`r\approx35`$; for $`k=5`$, $`r\approx24`$; for $`n=1.3\times10^6`$, $`k=5`$, $`r\approx43`$.

This is the sample-complexity statement of Section 4 read backwards. It has a free parameter and is offered as an order of magnitude. Measured intrinsic dimensions of image datasets and of deep representations are in the tens \[1, 44\], not five to seven; the frequently observed value near nine at the last layer of a ten-class classifier is the dimension $`K-1`$ of the simplex spanned by $`K`$ class means \[41\], not a volume peak.

**Heuristic 8.2** (width). For attention and read-out, which are linear, to act on functions of degree $`\le k`$ of an $`m`$-dimensional spherical representation, those functions must be coordinates. The number required is $`\sum_{j\le k}N(m+1,j)=\binom{m+k}{k}+\binom{m+k-1}{k-1}`$: for $`m=20`$, $`k=3`$ it is $`2002`$; for $`m=30`$, $`k=3`$, $`5952`$.

On this reading the width of a transformer is not the dimension of its data. It is the dimension of the harmonic feature space of a representation of dimension twenty to thirty at cubic degree: the dimension in which the relevant Veronese-type surface is a soap film.

### 8.1 Self-intersections

**Proposition 8.3** (room). Two generic $`m`$-dimensional sheets in $`\mathbb{R}^d`$ meet in a set of dimension $`2m-d`$, and not at all when $`d>2m`$. Every $`m`$-dimensional manifold embeds in $`\mathbb{R}^{2m}`$ and immerses in $`\mathbb{R}^{2m-1}`$ \[55\]; a generic linear projection to $`\mathbb{R}^{2m+1}`$ is an embedding.

Low dimensions force self-intersection; high dimensions have room to avoid it (check 22d). For a network this gives self-intersections a meaning. In a residual stream of width $`d>2m`$ a crossing of the data manifold with itself is not generic, so where one occurs it was put there: two different inputs have been given the same representation. There are two reasons to do that. One is an invariance, an identification the task requires, and it is the mechanism of compression. The other is a collision: one vector standing for two meanings, distinguished only by the tangent direction through the point, that is, by context. A token with several senses is a self-intersection of the embedding layer, and attention resolves it by moving the token along one sheet or the other. Three further remarks.

- A transverse crossing is never area-minimising in codimension one: cutting and regluing along the crossing reduces area. So for a *decision boundary*, crossings are a sign of a surface that is stationary but not minimal in area.

- In the forward = backward optimum trajectories do not cross before the last layer (Corollary 5.3(iv)). Crossings in depth therefore measure distance from that optimum.

- The count $`d\ge2m+1`$ is a lower bound on width that involves no degree: twenty to forty intrinsic dimensions need forty-one to eighty-one. Everything above that is paid for linear readability (Heuristic 8.2).

## 9. The forest as a graph

A single smooth sheet cannot cover data that falls into separate regions without stretching thin necks between them. The remedy is the one differential geometry has always used, an atlas: several sheets, each simple, with rules for how they meet. The question is whether those rules are finite and combinatorial. They are, in two different ways, depending on whether sheets overlap or abut.

### 9.1 Nodes: orientation as a vector of determinants

An oriented $`m`$-dimensional sheet in $`\mathbb{R}^d`$ has, at each point, a tangent plane with orthonormal frame $`U\in\mathbb{R}^{d\times m}`$. Its *Plücker vector* $`\xi\in\Lambda^m\mathbb{R}^d`$ has as components the $`\binom dm`$ minors of order $`m`$ of $`U`$. It is a unit vector, it changes sign with orientation, and for two sheets
``` math
\langle\xi_1,\xi_2\rangle=\det\bigl(U_1^{\!\top}U_2\bigr)=\prod_{i=1}^m\cos\theta_i,
```
the product of the cosines of the principal angles (Cauchy–Binet; check 22a). This is the object geometric measure theory integrates: a surface is a field of unit simple $`m`$-vectors, and Stokes’ theorem is the statement $`\langle\partial T,\omega\rangle=\langle T,d\omega\rangle`$.

### 9.2 Sheets that abut: a Kirchhoff law

Suppose sheets $`i=1,\dots,q`$ with weights $`w_i`$ meet along a common $`(m-1)`$-dimensional edge with unit tangent $`(m-1)`$-vector $`\eta`$, and let $`\nu_i`$ be the unit vector tangent to sheet $`i`$ pointing away from the edge, so that $`\xi_i=\eta\wedge\nu_i`$.

**Proposition 9.1** (balance). The configuration is stationary for weighted area if and only if
``` math
\sum_{i=1}^qw_i\,\nu_i=0,\qquad\text{equivalently}\qquad\sum_{i=1}^qw_i\,\xi_i=0 .
```

*Proof.* The first variation of area of each sheet under a vector field $`X`$ is $`-\int\langle\vec{H},X\rangle+\int_{\text{edge}}\langle\nu_i,X\rangle`$ by Stokes’ theorem; the sheets are minimal, so only the edge terms remain. $`\square`$

The second form is linear in the node vectors: *the weighted sum of the Plücker vectors around every edge is zero*. This is Kirchhoff’s current law, and it makes the forest a stressed framework in the sense of Maxwell: the graph whose nodes are sheets and whose hyperedges are junctions carries an equilibrium stress. With equal weights three sheets must meet at $`120^\circ`$.

That the number of junction types is *finite* is a theorem in the one case that has been fully classified. For two-dimensional area-minimising films in $`\mathbb{R}^3`$, Taylor \[53\] proved Plateau’s laws: there are exactly two kinds of singularity, three sheets along a curve at $`120^\circ`$ and four such curves at a point at $`\arccos(-\tfrac13)=109.47^\circ`$. More generally the cone over the codimension-two skeleton of a regular simplex is minimising in every dimension \[32\], so $`j+1`$ cells meeting like the faces of a $`j`$-simplex is always an admissible junction, and the graph dual to a generic forest is then a simplicial complex. A complete classification beyond dimension two is open. One caution on orientation: a triple junction of sheets of multiplicity one cannot have $`\partial T=0`$ with integer coefficients, which is why soap films are modelled with coefficients modulo three or as unoriented varifolds. Each sheet has an orientation; the forest as a whole need not.

### 9.3 Sheets that overlap: a signed graph

If instead the sheets are charts that overlap on open sets, as in a mixture of local models with soft gating, the graph is the nerve of the cover and each edge carries the transition map between two charts, an element $`g_{ij}`$ of the orthogonal group $`O(m)`$ after orthonormalisation.

**Proposition 9.2** (orientability is balance). Label each edge with $`\operatorname{sign}\det g_{ij}`$. The atlas is orientable if and only if this signed graph is balanced: the product of signs around every cycle is $`+1`$. Equivalently, the nodes can be two-coloured so that every edge sign is the product of its endpoint colours \[26\], which is decidable in linear time.

So the question “does each sheet have an orientation, and how many ways can they connect?” has a clean answer. Each node carries a sign; each edge carries a sign; consistency is a two-colouring problem; and the obstruction, when there is one, is an odd cycle, the Möbius band (check 22c). Keeping the full transition $`g_{ij}`$ rather than its sign gives more: the product of the $`g_{ij}`$ around a cycle is the holonomy of the atlas, a discrete curvature, and the associated operator is the connection Laplacian of vector diffusion maps \[50\].

For multi-head attention the dictionary is direct. Heads are nodes. The Plücker vector of head $`h`$ is that of its read subspace. The inner product $`\det(U_h^{\!\top}U_{h'})`$ is the edge weight; heads whose subspaces coincide to within the fluctuation scale $`d_h^{-1/2}`$ are the same node and can be merged. Whether trained heads satisfy a balance law of the form of Proposition 9.1 is, as far as I know, unmeasured.

## 10. Where the energy goes

The toolkit does not make training cheap. It says where the cost is. Read through Sections 4–7, training pays three separate taxes, and they are very different in size.

| Tax | What is paid for | Size | Status here |
|:---|:---|:---|:---|
| Search | finding directions that start on the equator, where the signal is $`d^{-(k-1)/2}`$ | polynomial in $`d`$ | proved in a model; measured |
| Width | running at full width before the data can use it | at most $`(k+2)/k`$ | bounded; measured $`1.37`$ |
| Backward | a second pass that at the optimum repeats the first | at most $`3`$ | open |

The three taxes.

### 10.1 The search tax

Take the simplest target that is not linear: $`y=h(\langle w^*,x\rangle)`$ with $`x`$ Gaussian in $`\mathbb{R}^d`$ and $`w^*`$ an unknown unit vector. Let $`k`$ be the degree of the first non-zero Hermite coefficient of $`h`$, its *information exponent*. A random initial $`w`$ has overlap $`m=\langle w,w^*\rangle\approx d^{-1/2}`$: it starts on the equator of the one direction that matters. By Theorem 3.2 the population gradient is proportional to $`m^{k-1}`$, so the overlap obeys $`\dot m\propto m^{k-1}`$ from $`m_0=d^{-1/2}`$ and the time to leave the equator is $`d^{(k-2)/2}`$ in units where one step moves $`m`$ by its noise (check 18). The theorem of Ben Arous, Gheissari and Jagannath \[4\] makes this exact: online SGD needs of order $`d^{k-1}`$ samples for $`k\ge3`$, and nearly all of them are spent near the equator. This is concentration of measure, priced.

The same toolkit removes the tax. Apply Stein’s lemma twice, that is, Stokes’ theorem twice. For any function $`T`$ of the label,
``` math
\tag{12}
\mathbb{E}\bigl[T(y)\,(xx^{\!\top}-I)\bigr]=\mathbb{E}\bigl[\nabla_x^2\,T(h(\langle w^*,x\rangle))\bigr]
=\mathbb{E}\bigl[(T\circ h)''(z)\bigr]\;w^*w^{*\top}.
```
The left side is a sample average. The right side is a rank-one matrix whose eigenvector is the answer. This is the principal Hessian direction of K.-C. Li \[37\], whose title already calls it an application of Stein’s lemma, and with $`T(y)=y^2`$ it is the spectral method of phase retrieval \[39\]. Its content in the present language: *the Hessian averaged over the sphere sees a direction that the gradient at a point on the equator does not*. A degree-three feature is invisible to first-order search at the start and visible to a second-order integral from the start, because $`T(y)=y^2`$ has a component of degree two even when $`h`$ has none.

##### Experiment.

$`h=\mathrm{He}_3/\sqrt6`$, so $`k=3`$. Method A: online spherical SGD from overlap exactly $`d^{-1/2}`$, step size $`\tfrac12d^{-3/2}`$. Method B: the top eigenvector of (12) from $`8d`$ samples with $`T(y)=\min(y^2,4)`$, then the same SGD. Sixteen replicas per dimension; we report the median number of samples to reach overlap $`0.8`$.

| $`d`$ | A: SGD | B: integral, then SGD | samples saved | power its. | FLOPs saved |
|---:|---:|---:|---:|---:|---:|
| 32 | 1 912 | 368 | $`5.2\times`$ | 4 | $`2.7\times`$ |
| 64 | 7 256 | 672 | $`10.8\times`$ | 4 | $`4.8\times`$ |
| 128 | 13 152 | 1 536 | $`8.6\times`$ | 8 | $`2.3\times`$ |
| 256 | 53 272 | 3 440 | $`15.5\times`$ | 9 | $`3.9\times`$ |
| 512 | 271 928 | 8 064 | $`33.7\times`$ | 14 | $`6.2\times`$ |
| fit | $`d^{1.72}`$ | $`d^{1.13}`$ |  |  |  |

The search tax, measured: samples to reach overlap $`0.8`$. A is SGD from the equator; B is one Stokes integral followed by the same SGD. All sixteen replicas converged in every cell. The eigenvector found by the integral has overlap $`0.71`$–$`0.75`$ with $`w^*`$ in every dimension. FLOPs count $`3d`$ per SGD step and $`2nd`$ per matrix-free power iteration.

<figure data-latex-placement="h">
<img src="figures/fig3_search.png" style="width:78.0%" />
<figcaption>Samples to reach overlap <math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>0.8</mn><annotation encoding="application/x-tex">0.8</annotation></semantics></math> on a single-index target of information exponent three. Small dots are individual replicas of method A.</figcaption>
</figure>

Three honest remarks. First, the measured exponent of plain SGD is $`1.72`$, below the asymptotic $`2`$; at these sizes and this step size the run is not yet in the asymptotic regime. Second, the saving in *samples* is a factor of $`34`$ at $`d=512`$ and grows like $`d^{0.6}`$, but the saving in *arithmetic* is a factor of $`6`$, because the integral re-reads its $`8d`$ samples once per power iteration. Energy is arithmetic, so six is the number that matters, and it too grows with $`d`$. Third, this is a model with one hidden direction and Gaussian inputs. What transfers is the mechanism. Every known way of beating the $`d^{k-1}`$ law is a transformation that lowers the information exponent: smoothing the loss over a neighbourhood on the weight sphere \[13\], which is a Pizzetti average in weight space (Theorem 3.1); re-using a batch \[15\]; or transforming the labels, whose best achievable exponent is at most two for almost every target \[14\]. In each case the reduction is one more integration by parts. *Where a feature can be reached by integrating, do not search for it.*

### 10.2 The width tax

If with $`n`$ samples only $`r(n)\approx(k!\,n)^{1/k}`$ dimensions can be resolved (Heuristic 8.1), a network of full width $`d`$ is over-wide for most of training. How much could be saved by growing the width as it becomes affordable?

**Proposition 10.1** (what growth can save). If the cost of a step is proportional to the square of the width, and the useful width after $`n`$ samples is $`r(n)\propto n^{1/k}`$, then training at width $`r(n)`$ throughout costs a fraction $`k/(k+2)`$ of training at the final width throughout. The saving is a factor $`(k+2)/k`$: $`2`$ for $`k=2`$, $`1.5`$ for $`k=4`$, and never more than $`3`$.

*Proof.* $`\int_0^Nn^{2/k}\,dn=\tfrac{k}{k+2}\,N^{1+2/k}`$ (check 19). $`\square`$

The bound is small because most samples are consumed late, when the width must already be large. This is a deflationary result and I think a correct one: it agrees with the reported gains of progressive growth in practice, which are tens of percent \[10, 48\], not orders of magnitude.

##### Experiment.

A character-level transformer (four blocks, four heads, width $`128`$, context $`64`$, every token projected to $`\mathbb{S}^{127}(\sqrt{128})`$ before each block) is trained on the $`2.9`$ MB text of the companion monograph. The baseline runs at full width for $`2000`$ steps. The grown network spends $`10\%`$ of the same FLOP budget at width $`32`$, $`20\%`$ at width $`64`$ and $`70\%`$ at width $`128`$, with a growth map that preserves the function exactly (to $`10^{-6}`$): new coordinates start at zero, nothing writes to them, and everything reads from them, so the gradient into the new write-weights is non-zero. A third variant adds to the network a fixed table of bigram log-probabilities, obtained by counting: the degree-one statistics of the corpus, supplied without descent.

<table>
<caption>Three schedules at one FLOP budget. Loss in nats per character; the last column is the fraction of the budget at which the schedule reaches the baseline’s final loss.</caption>
<tbody>
<tr>
<td style="text-align: left;"></td>
<td colspan="4" style="text-align: center;">validation loss at budget fraction</td>
<td style="text-align: center;">budget to reach</td>
</tr>
<tr>
<td style="text-align: left;">Schedule</td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>0.1</mn><annotation encoding="application/x-tex">0.1</annotation></semantics></math></td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>0.3</mn><annotation encoding="application/x-tex">0.3</annotation></semantics></math></td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>0.5</mn><annotation encoding="application/x-tex">0.5</annotation></semantics></math></td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>1.0</mn><annotation encoding="application/x-tex">1.0</annotation></semantics></math></td>
<td style="text-align: center;">baseline’s final</td>
</tr>
<tr>
<td style="text-align: left;">Full width from step 0 (3 seeds)</td>
<td style="text-align: center;">2.602</td>
<td style="text-align: center;">1.951</td>
<td style="text-align: center;">1.721</td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mrow><mn>1.517</mn><mo>±</mo><mn>0.006</mn></mrow><annotation encoding="application/x-tex">1.517\pm0.006</annotation></semantics></math></td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>1.00</mn><annotation encoding="application/x-tex">1.00</annotation></semantics></math></td>
</tr>
<tr>
<td style="text-align: left;">Coarse-to-fine width (3 seeds)</td>
<td style="text-align: center;">2.014</td>
<td style="text-align: center;">1.638</td>
<td style="text-align: center;">1.604</td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mrow><mn>1.462</mn><mo>±</mo><mn>0.006</mn></mrow><annotation encoding="application/x-tex">1.462\pm0.006</annotation></semantics></math></td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>0.72</mn><annotation encoding="application/x-tex">0.72</annotation></semantics></math>–<math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>0.75</mn><annotation encoding="application/x-tex">0.75</annotation></semantics></math></td>
</tr>
<tr>
<td style="text-align: left;">Bigram table added (2 seeds)</td>
<td style="text-align: center;">2.560</td>
<td style="text-align: center;">1.889</td>
<td style="text-align: center;">1.676</td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mrow><mn>1.497</mn><mo>±</mo><mn>0.001</mn></mrow><annotation encoding="application/x-tex">1.497\pm0.001</annotation></semantics></math></td>
<td style="text-align: center;"><math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>0.89</mn><annotation encoding="application/x-tex">0.89</annotation></semantics></math>–<math display="inline" xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mn>0.91</mn><annotation encoding="application/x-tex">0.91</annotation></semantics></math></td>
</tr>
</tbody>
</table>

<figure data-latex-placement="h">
<img src="figures/fig4_transformer.png" />
<figcaption>Left: validation loss against FLOPs (bands: range over seeds). Centre: geodesic distance a token moves in each block. Right: every head of the three baseline runs, before and after training.</figcaption>
</figure>

Growth reaches the baseline’s final loss with $`73\%`$ of the budget, a saving of a factor $`1.37`$, and at equal budget is better by $`0.055`$ nats, nine standard deviations of the seed-to-seed spread. That is inside the bound of Proposition 10.1 and of the size the literature reports. Two cautions. The baseline is short and uses a constant learning rate; a tuned schedule might narrow the gap. And at this scale the FLOP saving is not a wall-clock saving: the grown run took $`1172`$ seconds against $`737`$, because at width $`32`$ a step is dominated by overhead rather than arithmetic.

The bigram table saves about ten percent. Supplying the lowest-degree statistics for free helps early ($`1.889`$ against $`1.951`$ at $`30\%`$) and barely at the end. On real text the search tax on *low* degrees is small: the network learns them in the first few percent of training anyway. Whatever the equator tax of language is, it is paid on features further up.

### 10.3 What the trained network looks like

The same runs test the predictions of Sections 4 and 5. Results are means over the three baseline seeds.

| Quantity | Initialisation | Trained | Prediction at the optimum |
|:---|:---|:---|:---|
| Geodesic step per block (radians) | $`0.14,0.14,0.14,0.14`$ | $`0.71,0.61,0.65,0.72`$ | equal |
| coefficient of variation | $`0.02`$ | $`0.07`$  ($`0.10`$ without weight decay) | $`0`$ |
| Path length / end-to-end distance | $`2.01`$ | $`2.04`$ | $`1`$ |
| Logit variance $`\beta^2`$, block 1 | $`0.95`$ | $`0.3`$–$`1.0`$ | — |
| Logit variance $`\beta^2`$, blocks 2–4 | $`0.95`$ | $`20`$–$`100`$ | — |
| Antisymmetric share of $`Q^{\!\top}K`$ | $`0.50`$ | $`0.49`$  (range $`0.46`$–$`0.51`$) | $`0`$ for a reversible head |
| Participation dimension by depth | $`25,25,25,25,25`$ | $`24,12,20,31,21`$ | — |

Diagnostics of the width-$`128`$ baseline.

- **Equal work per block: approximately yes.** The four blocks move a token by nearly the same angle, to within seven percent, and slightly more evenly with weight decay than without ($`0.07`$ against $`0.10`$; one seed, so weak).

- **Straight paths: no.** The path through depth is twice as long as the great circle joining its ends. A ratio of exactly $`2`$ is what four mutually orthogonal steps of equal length give ($`\sqrt4`$), and it is the same before and after training. The blocks move tokens in orthogonal directions, as concentration of measure says generic updates will. In transport terms the network spends $`2.04^2\approx4`$ times the minimal kinetic energy for the displacement it achieves. The trained network is not at the forward = backward optimum of Theorem 5.2; nothing in its loss asked it to be.

- **The degree of a head.** Heads in the first block keep $`\beta^2\le1`$: by Theorem 4.1 they are polynomials of degree at most four and linear attention would serve. Heads in blocks two to four reach logit variances of $`20`$ to $`100`$. That is far outside the low-degree regime, and squarely inside the large-$`\beta`$ regime in which Theorem 7.1 is an expansion. The two halves of this paper apply to different layers of the same network.

- **Reversibility: no.** The antisymmetric share of every head’s kernel stays at one half, the value for a random matrix. In a causal model the heads do not drift towards detailed balance. By Proposition 5.5 the forward and backward operators of these heads are genuinely different, and Theorem 7.1 describes only the symmetric half of each.

- **Dimension.** The participation dimension of the residual stream is in the tens: it halves in the first block and peaks before the last. It is neither five to seven nor the width.

### 10.4 The backward tax

The backward pass costs about twice the forward pass, so it is two thirds of training. Section 5 says that at the optimum it carries no new information: the velocity is the gradient of the backward field, the Jacobian is symmetric, and adjacent layers are balanced. Local learning rules built on this idea exist \[28, 45\]. They have not matched back-propagation at scale, and the measurements above explain part of why: a trained causal transformer is far from the symmetric, reversible state those rules assume. A factor of three is the most that could be won here, and this paper does not win it.

### 10.5 What is not claimed

One can replace a transformer block by a small number of low-dimensional autoencoding charts and count parameters and FLOPs. The count comes out twenty times smaller in parameters and, with sparse routing, hundreds of times smaller in FLOPs. That is arithmetic about a different and much smaller model. It says nothing about whether the small model computes the same function, and I know of no measurement that it does. The dimension usually proposed for the charts, seven, rests on the two arguments dismissed in Section 8. No such figure is reported here.

### 10.6 A programme

Ranked by how much evidence stands behind each.

1.  **Integrate before descending.** Before any gradient step, compute the second-order Stein statistics of the corpus that are available in closed form or by power iteration, and initialise the embedding and the read subspace of each head from their leading eigenvectors. Proved in the single-index model; a factor of six in arithmetic at $`d=512`$ there; untested on a language model beyond the bigram result above, which is discouraging for the lowest degree.

2.  **Grow the width with the data.** Measured here at $`1.37`$; bounded by $`(k+2)/k`$.

3.  **Schedule the degree.** A head’s degree is $`\beta^2`$. Train early blocks with linear attention (they stay at $`\beta^2\le1`$ anyway) and let $`\beta`$ rise only where logit variance grows. Untested.

4.  **Merge heads by Plücker overlap.** When $`\det(U_h^{\!\top}U_{h'})`$ for two heads’ read subspaces exceeds the fluctuation level, they are one node of the graph of Section 9. Untested.

5.  **Pay for transport.** Add the kinetic energy of Theorem 5.2 to the loss. The measured path is twice the geodesic; a network trained to shorten it would need fewer blocks for the same displacement. Untested, and the most direct test of the forward = backward equation.

None of these is a hundred-fold saving. On the evidence in this paper the honest estimate for the total is a small integer factor, obtained by stacking the three taxes, with the search tax the only one that can grow with scale.

## 11. Objections, predictions, open questions

The claim in the title is stronger than what has been proved, so this section attacks it.

**Objection 3** (real heads are not symmetric). Theorem 7.1 assumes $`Q^{\!\top}K`$ symmetric and $`V=I`$. Trained heads in a causal model are neither (Section 10 measures an antisymmetric share of one half, unchanged by training). *Reply.* Conceded, and it limits the theorem to the symmetric part of a head. A general head with kernel $`e^{\beta\langle x,By\rangle}`$ decomposes as a reversible chain plus a rotation; the theorem describes the first and Proposition 5.5 names the second. The right statement for a causal model is that the symmetric part of each head is an area-decreasing flow, and the antisymmetric part is where direction in the sequence lives. That is a weaker claim than the title.

**Objection 4** (the limit $`\beta\to\infty`$ is the wrong one). Theorem 4.1 treats $`\beta^2`$ of order one, and the expansion (11) is in $`1/\beta`$. They cannot both describe a head. *Reply.* They describe different heads. In the experiment of Section 10 the first block keeps $`\beta^2\le1`$ and the later blocks reach $`20`$ to $`100`$. The expansion parameter of (11) is the kernel width relative to the curvature scale of the data manifold; whether a given head is in that regime is measurable, and for the later blocks of this model the logit variance says it is.

**Objection 5** (the feed-forward blocks are two thirds of the parameters). Nothing in the mean-curvature picture describes them. *Reply.* Correct. In the transport picture of Section 5 they are the part of the velocity field that acts on each token separately, and by (5) their kernel is $`\sum c_k^2\rho^k`$: they raise degree, attention lowers curvature. A theory of the two together is not in this paper.

**Objection 6** (the equator tax is a property of a toy model). The $`d^{k-1}`$ law is proved for a single hidden direction and isotropic Gaussian inputs. Language is neither. *Reply.* This is the most serious objection to Section 10, and the experiment agrees with it: on text the low-degree part is learned in the first few percent of training and supplying it for free changes nothing at the end. The transferable content is the mechanism, not the exponent: a feature that is invisible to low-degree statistics costs polynomially more to find than one that is visible, and the remedy is to change what is visible.

**Objection 7** (minimal is not the same as useful). A great sphere is minimal and carries no information about the task. *Reply.* Yes. Minimality is the condition for being a fixed point of attention, not for solving the problem; the task enters as the boundary condition, $`\lambda_L=\ell`$, exactly as a wire frame determines a soap film. The hypothesis is that the trained network is the film spanned by the task, not that it is any minimal surface.

### 11.1 Predictions

Each of the following is a measurement that could come out the other way.

1.  **Takahashi residual.** For a trained head with nearly symmetric kernel, the regression of $`(I-A)x`$ on $`x`$ over a token cloud has a small residual in the head’s read subspace, and the residual decreases during training.

2.  **Bimodal bending.** By Simons’ gap, pairs of heads sharing a representation have $`|A|^2`$ clustered near $`0`$ and near $`m`$, not spread between.

3.  **Variance proportional to dimension.** The energy each head’s read subspace carries is proportional to its effective dimension (Proposition 7.3).

4.  **Degree follows temperature.** A head’s function is approximable by polynomial features of degree about $`\beta^2+2.33\beta`$ and no lower, with $`\beta^2`$ the measured logit variance (Theorem 4.1).

5.  **Equal work and straight paths** improve with transport regularisation: the coefficient of variation of the per-block geodesic step, and the ratio of path length to end-to-end distance, both fall towards their optimal values $`0`$ and $`1`$ as the weight on kinetic energy is raised (Corollary 5.3).

6.  **Balance.** $`W_\ell W_\ell^{\!\top}-W_{\ell+1}^{\!\top}W_{\ell+1}`$ across each linear interface decays at rate $`2\gamma`$ in training time (Proposition 5.4).

7.  **Integration beats descent where it applies.** Any feature that a second-order Stein statistic can see is found with $`O(d)`$ samples by an eigenvector computation, and SGD from that start has no search phase.

**Open Questions 11.1**. (i) Is there a version of Theorem 7.1 for non-symmetric kernels, in which the antisymmetric part appears as a drift along the manifold, a magnetic term? (ii) Which closed minimal submanifolds of the sphere are *stable* fixed points of the attention flow with mean shift? Great spheres are unstable under mean shift (tokens cluster); is the Clifford product stable for $`H\ge2`$? (iii) What is the classification of stationary junctions of three-dimensional sheets, and does it bound the number of ways heads can share a subspace? (iv) Can the degree of a head, $`\beta^2`$, be scheduled rather than learned, growing with the affordable dimension (Heuristic 8.1)? (v) The forward = backward optimum has a symmetric Jacobian. Is there a training rule that uses this, in the manner of equilibrium propagation \[45\] or the forward-forward algorithm \[28\], without their loss of accuracy? (vi) Does the equator tax have a measurable analogue in language models, in the form of features whose first appearance in training is delayed polynomially in width?

## Appendix A. Reproducibility

All code is in the directory of this paper.

- `stokes_sphere_checks.py` — 53 checks, `numpy` and `scipy` only; runs in about a minute. Each numbered check verifies one formula of the text against an independent computation (quadrature, finite differences, or direct simulation).

- `exp_search_phase.py` — the single-index experiment of Section 10; its output is `results_search.json`.

- `exp_transformer.py` (arguments: mode, seed, steps) — the character-level transformer; modes `base`, `grown`, `bigram`, `wd0`; one JSON file per run.

- `make_figures.py` — the four figures.

- `run_experiments.sh` — creates the pinned conda environment (`requirements.txt`) and runs everything.

The checks, grouped by section: height density and its correction (1); the operator identity on a non-zonal function (2); Stokes on a cap and its Gaussian limit (3); hemisphere, Mills ratio, boundary localisation (4); zonal harmonics to Hermite with the first correction (5); Pizzetti and its limit (6); Hermite as Taylor, for the rectifier (7); the dimension shift (8); dimension counts (9); the Poisson spectrum of attention, in the limit and at finite $`d`$ (10); the dual activation (11); spectrum and Mehler (12); Hopf–Lax (13); the adjoint gradient formula on $`\mathbb{S}^2`$ (14); balancedness (15); Takahashi on the Clifford torus (16); the moving volume peak (17); the search-phase ordinary differential equation (18); the width bound (19); the catalogue: Clifford hypersurfaces, Simons’ threshold, Veronese (20); attention as mean curvature flow on circles and tori (21); Plücker vectors, Plateau balance, signed graphs, generic intersections (22).

[^1]: Dr Swarnendu AI, *Almost All of High-Dimensional Space Is Empty*, Medium, December 2026.

## References

\[1\] A. Ansuini, A. Laio, J. Macke, D. Zoccolan. Intrinsic dimension of data representations in deep neural networks. *NeurIPS* 2019.

\[2\] S. Arora, N. Cohen, E. Hazan. On the optimization of deep networks: implicit acceleration by overparameterization. *ICML* 2018.

\[3\] M. Belkin, P. Niyogi. Laplacian eigenmaps for dimensionality reduction and data representation. *Neural Computation* 15 (2003).

\[4\] G. Ben Arous, R. Gheissari, A. Jagannath. Online stochastic gradient descent on non-convex losses from high-dimensional inference. *JMLR* 22 (2021).

\[5\] J.-D. Benamou, Y. Brenier. A computational fluid mechanics solution to the Monge–Kantorovich mass transfer problem. *Numer. Math.* 84 (2000).

\[6\] E. Bombieri, E. De Giorgi, E. Giusti. Minimal cones and the Bernstein problem. *Invent. Math.* 7 (1969).

\[7\] É. Cartan. Sur des familles remarquables d’hypersurfaces isoparamétriques dans les espaces sphériques. *Math. Z.* 45 (1939).

\[8\] S. S. Chern, M. do Carmo, S. Kobayashi. Minimal submanifolds of a sphere with second fundamental form of constant length. In *Functional Analysis and Related Fields*, Springer 1970.

\[9\] R. T. Q. Chen, Y. Rubanova, J. Bettencourt, D. Duvenaud. Neural ordinary differential equations. *NeurIPS* 2018.

\[10\] T. Chen, I. Goodfellow, J. Shlens. Net2Net: accelerating learning via knowledge transfer. *ICLR* 2016.

\[11\] R. Coifman, S. Lafon. Diffusion maps. *Appl. Comput. Harmon. Anal.* 21 (2006).

\[12\] J. Cotler, S. Rezchikov. Renormalizing diffusion models. arXiv:2308.12355 (2023).

\[13\] A. Damian, E. Nichani, R. Ge, J. D. Lee. Smoothing the landscape boosts the signal for SGD. *NeurIPS* 2023.

\[14\] A. Damian, L. Pillaud-Vivien, J. D. Lee, J. Bruna. Computational-statistical gaps in Gaussian single-index models. *COLT* 2024.

\[15\] Y. Dandi, E. Troiani, L. Arnaboldi, L. Pesce, L. Zdeborová, F. Krzakala. The benefits of reusing batches for gradient descent in two-layer networks. *ICML* 2024.

\[16\] A. Daniely, R. Frostig, Y. Singer. Toward deeper understanding of neural networks: the power of initialization and a dual view on expressivity. *NeurIPS* 2016.

\[17\] P. Diaconis, D. Freedman. A dozen de Finetti-style results in search of a theory. *Ann. Inst. H. Poincaré* 23 (1987).

\[18\] M. do Carmo, N. Wallach. Minimal immersions of spheres into spheres. *Ann. of Math.* 93 (1971).

\[19\] S. Du, W. Hu, J. D. Lee. Algorithmic regularization in learning deep homogeneous models: layers are automatically balanced. *NeurIPS* 2018.

\[20\] W. E, J. Han, Q. Li. A mean-field optimal control formulation of deep learning. *Res. Math. Sci.* 6 (2019).

\[21\] J. Eells, J. H. Sampson. Harmonic mappings of Riemannian manifolds. *Amer. J. Math.* 86 (1964).

\[22\] H. Federer. *Geometric Measure Theory*. Springer 1969.

\[23\] B. Geshkovski, C. Letrouit, Y. Polyanskiy, P. Rigollet. A mathematical perspective on transformers. *Bull. Amer. Math. Soc.* 62 (2025).

\[24\] B. Geshkovski, C. Letrouit, Y. Polyanskiy, P. Rigollet. The emergence of clusters in self-attention dynamics. *NeurIPS* 2023.

\[25\] B. Ghorbani, S. Mei, T. Misiakiewicz, A. Montanari. Linearized two-layers neural networks in high dimension. *Ann. Statist.* 49 (2021).

\[26\] F. Harary. On the notion of balance of a signed graph. *Michigan Math. J.* 2 (1953).

\[27\] R. Harvey, H. B. Lawson. Calibrated geometries. *Acta Math.* 148 (1982).

\[28\] G. Hinton. The forward-forward algorithm: some preliminary investigations. arXiv:2212.13345 (2022).

\[29\] W.-Y. Hsiang. Minimal cones and the spherical Bernstein problem, I. *Ann. of Math.* 118 (1983).

\[30\] E. Hu et al. LoRA: low-rank adaptation of large language models. *ICLR* 2022.

\[31\] J.-M. Lasry, P.-L. Lions. Mean field games. *Jpn. J. Math.* 2 (2007).

\[32\] G. Lawlor, F. Morgan. Paired calibrations applied to soap films, immiscible fluids, and surfaces or networks minimizing other norms. *Pacific J. Math.* 166 (1994).

\[33\] H. B. Lawson. Complete minimal surfaces in $`S^3`$. *Ann. of Math.* 92 (1970).

\[34\] H. B. Lawson. The equivariant Plateau problem and interior regularity. *Trans. Amer. Math. Soc.* 173 (1972).

\[35\] M. Ledoux. *The Concentration of Measure Phenomenon*. AMS 2001.

\[36\] C. Léonard. A survey of the Schrödinger problem and some of its connections with optimal transport. *Discrete Contin. Dyn. Syst.* 34 (2014).

\[37\] K.-C. Li. On principal Hessian directions for data visualization and dimension reduction: another application of Stein’s lemma. *J. Amer. Statist. Assoc.* 87 (1992).

\[38\] Q. Li, L. Chen, C. Tai, W. E. Maximum principle based algorithms for deep learning. *JMLR* 18 (2018).

\[39\] M. Mondelli, A. Montanari. Fundamental limits of weak recovery with applications to phase retrieval. *Found. Comput. Math.* 19 (2019).

\[40\] H. F. Münzner. Isoparametrische Hyperflächen in Sphären. *Math. Ann.* 251 (1980).

\[41\] V. Papyan, X. Y. Han, D. Donoho. Prevalence of neural collapse during the terminal phase of deep learning training. *PNAS* 117 (2020).

\[42\] P. Pizzetti. Sulla media dei valori che una funzione dei punti dello spazio assume alla superficie di una sfera. *Rend. Lincei* 18 (1909).

\[43\] B. Poole, S. Lahiri, M. Raghu, J. Sohl-Dickstein, S. Ganguli. Exponential expressivity in deep neural networks through transient chaos. *NeurIPS* 2016.

\[44\] P. Pope, C. Zhu, A. Abdelkader, M. Goldblum, T. Goldstein. The intrinsic dimension of images and its impact on learning. *ICLR* 2021.

\[45\] B. Scellier, Y. Bengio. Equilibrium propagation: bridging the gap between energy-based models and backpropagation. *Front. Comput. Neurosci.* 11 (2017).

\[46\] I. J. Schoenberg. Positive definite functions on spheres. *Duke Math. J.* 9 (1942).

\[47\] S. Schoenholz, J. Gilmer, S. Ganguli, J. Sohl-Dickstein. Deep information propagation. *ICLR* 2017.

\[48\] S. Shen, P. Walsh, K. Keutzer, J. Dodge, M. Peters, I. Beltagy. Staged training for transformer language models. *ICML* 2022.

\[49\] J. Simons. Minimal varieties in Riemannian manifolds. *Ann. of Math.* 88 (1968).

\[50\] A. Singer, H.-T. Wu. Vector diffusion maps and the connection Laplacian. *Comm. Pure Appl. Math.* 65 (2012).

\[51\] C. Stein. Estimation of the mean of a multivariate normal distribution. *Ann. Statist.* 9 (1981).

\[52\] T. Takahashi. Minimal immersions of Riemannian manifolds. *J. Math. Soc. Japan* 18 (1966).

\[53\] J. E. Taylor. The structure of singularities in soap-bubble-like and soap-film-like minimal surfaces. *Ann. of Math.* 103 (1976).

\[54\] C. Villani. *Optimal Transport: Old and New*. Springer 2009.

\[55\] H. Whitney. The self-intersections of a smooth $`n`$-manifold in $`2n`$-space. *Ann. of Math.* 45 (1944).
