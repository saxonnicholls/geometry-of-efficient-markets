# There Are Only Three Efficient Markets

The capstone paper of the *Geometry of Efficient Markets* programme, written
as a single self-contained, rigorous, spoon-fed argument:

1. **The arena is forced** — Čencov's theorem makes the Fisher–Rao metric the
   only admissible geometry on portfolios; the square-root map turns the
   simplex into a round sphere.
2. **Efficiency is minimality** — the drift lemma: an intrinsically driftless
   market on a curved manifold shows a predictable, front-runnable drift equal
   to half its mean curvature. Efficiency for observers forces H ≡ 0.
3. **The classification** — Almgren (genus 0 → equator), Brendle (genus 1 →
   Clifford torus, the Lawson conjecture), Lawson (genus ≥ 2 exist) and
   Gauss–Bonnet make the trichotomy exhaustive: **spherical, flat, hyperbolic.
   CAPM, two-sector rotation, chaos. There is no fourth type.**

Sharpened by Simons' gap theorem (no interpolation between Types I and II),
Marques–Neves (the types are strictly ordered by information area,
4π < 2π² < everything else), and Urbano (ordered by fragility: index 1, 5, ≥6).

## Files

| File | Role |
|---|---|
| `three_types.tex` / `three_types.pdf` | the paper (compile: `tectonic three_types.tex`) |
| `three_types_checks.py` | numerical verification of every checkable claim (20 checks, numpy only) |
| `make_figures.py` | generates all figures into `figures/` (numpy + matplotlib) |
| `figures/` | the six figures used by the paper |

## Reproduce

```sh
python three_types_checks.py   # 20 PASS lines
python make_figures.py         # regenerates figures/
tectonic three_types.tex       # compiles the PDF
```
