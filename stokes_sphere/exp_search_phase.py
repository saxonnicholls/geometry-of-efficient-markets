"""exp_search_phase.py -- where the energy goes, in the one model where it can
be proved: a single-index target of information exponent 3.

    y = h(<w*, x>),  h = He_3/sqrt(6),  x ~ N(0, I_d).

Two ways to find w*:

  (A) online SGD from a random start on the sphere (correlation loss). The
      start sits at overlap m0 ~ d^-1/2 -- on the equator of w* -- where the
      gradient signal is ~ m^2. Theory (Ben Arous-Gheissari-Jagannath):
      ~ d^{k-1} = d^2 samples, almost all of them spent near the equator.

  (B) one Stokes integral first: by Stein's lemma applied twice,
      E[T(y) (x x^T - I)] = E[Hess_x T(h(<w*,x>))] = c_T w* w*^T,
      so the top eigenvector of a sample average -- a matrix, no descent --
      lands off the equator with ~ d samples; the same SGD then finishes.

Output: results_search.json (samples to reach overlap 0.8, per d and replica;
fraction of SGD time spent below overlap 0.1; fitted exponents).

Dependencies: numpy.
"""
import json, sys, time
import numpy as np

SQ6 = np.sqrt(6.0)
h = lambda z: (z ** 3 - 3 * z) / SQ6
dh = lambda z: (3 * z * z - 3) / SQ6

def sgd(w, wstar, rng, eta, max_steps, target=0.8, batch=1):
    """Online spherical SGD, R replicas at once. Returns steps-to-target and
    the number of steps each replica spent with overlap below 0.1."""
    R, d = w.shape
    done = np.full(R, -1); below = np.zeros(R, int)
    m = w @ wstar
    for t in range(1, max_steps + 1):
        x = rng.standard_normal((R, d))
        y = h(x @ wstar)
        z = np.einsum("rd,rd->r", w, x)
        g = (y * dh(z))[:, None] * (x - z[:, None] * w)      # tangential gradient of y h(<w,x>)
        w = w + eta * g
        w /= np.linalg.norm(w, axis=1, keepdims=True)
        if t % 16 == 0:
            m = w @ wstar
            below += 16 * ((m < 0.1) & (done < 0))
            hit = (m >= target) & (done < 0)
            done[hit] = t
            if (done >= 0).all():
                break
    return done, below, w @ wstar

def spectral(wstar, rng, n, R):
    """Top eigenvector of (1/n) sum T(y_i)(x_i x_i^T - I), T(y) = min(y^2, 4) - mean."""
    d = len(wstar); out = np.zeros((R, d))
    for r in range(R):
        x = rng.standard_normal((n, d)); y = h(x @ wstar)
        T = np.minimum(y * y, 4.0); T = T - T.mean()
        M = (x * T[:, None]).T @ x / n                      # the -I term vanishes since mean(T) = 0
        ev, U = np.linalg.eigh(M)
        v = U[:, np.argmax(np.abs(ev))]
        s = np.sign(np.mean(y * h(x @ v)))                  # h is odd: the sign is identifiable
        out[r] = s * v
    return out

def power_iterations(wstar, rng, n, tol=0.02, max_it=500):
    """How many matrix-free power iterations (each one pass over the n samples,
    2 n d multiply-adds) reach the overlap of the exact top eigenvector to within tol.
    Shifted so that the eigenvalue of largest magnitude is the one found."""
    d = len(wstar)
    x = rng.standard_normal((n, d)); y = h(x @ wstar)
    T = np.minimum(y * y, 4.0); T = T - T.mean()
    ev, U = np.linalg.eigh((x * T[:, None]).T @ x / n)
    j = np.argmax(np.abs(ev)); target = abs(U[:, j] @ wstar)
    shift = -ev[0] if ev[j] > 0 else -ev[-1]           # make the wanted eigenvalue dominant
    v = rng.standard_normal(d); v /= np.linalg.norm(v)
    for it in range(1, max_it + 1):
        v = x.T @ (T * (x @ v)) / n + shift * v
        v /= np.linalg.norm(v)
        if abs(v @ wstar) >= target - tol:
            return it, float(target)
    return max_it, float(target)

def flop_accounting(res):
    """FLOPs, not samples: an SGD step costs ~3d multiply-adds; the Stokes start costs
    (power iterations) x 2 n d, never forming the d x d matrix."""
    rng = np.random.default_rng(11); out = {}
    for d in res["dims"]:
        wstar = np.zeros(d); wstar[0] = 1.0
        its = [power_iterations(wstar, rng, 8 * d)[0] for _ in range(8)]
        A = res["medA"][res["dims"].index(d)] * 3 * d
        sgdB = res["medB"][res["dims"].index(d)] - 8 * d
        B = float(np.median(its)) * 2 * 8 * d * d + sgdB * 3 * d
        out[d] = {"power_its": float(np.median(its)), "flopsA": A, "flopsB": B, "ratio": A / B}
        print(f"d={d:4d}  power iterations {np.median(its):.0f}; FLOPs: SGD {A:.2e}, Stokes start + SGD {B:.2e}, ratio {A/B:.1f}")
    return out

def main():
    rng = np.random.default_rng(3)
    R = 16
    dims = [32, 64, 128, 256, 512]
    res = {"dims": dims, "R": R, "A": {}, "B": {}}
    for d in dims:
        wstar = np.zeros(d); wstar[0] = 1.0
        eta = 0.5 * d ** -1.5                               # the largest stable scaling for k = 3
        # (A) the typical random start: overlap exactly d^-1/2 (one standard deviation,
        # positive side), random in the other d-1 directions
        w0 = rng.standard_normal((R, d)); w0[:, 0] = 0.0
        w0 *= np.sqrt(1 - 1.0 / d) / np.linalg.norm(w0, axis=1, keepdims=True); w0[:, 0] = d ** -0.5
        t0 = time.time()
        doneA, below, mA = sgd(w0.copy(), wstar, rng, eta, max_steps=400 * d * d)
        # (B) spectral start with n = 8 d samples, then the same SGD
        n_spec = 8 * d
        ws = spectral(wstar, rng, n_spec, R)
        m_spec = ws @ wstar
        doneB, _, mB = sgd(ws.copy(), wstar, rng, eta, max_steps=400 * d * d)
        res["A"][d] = {"steps": doneA.tolist(), "below01": below.tolist(), "m0": (w0 @ wstar).tolist()}
        res["B"][d] = {"n_spec": n_spec, "m_spec": m_spec.tolist(), "sgd_steps": doneB.tolist()}
        okA = doneA[doneA > 0]; okB = doneB[doneB >= 0]
        print(f"d={d:4d}  A: median {np.median(okA):9.0f} samples ({len(okA)}/{R} converged), "
              f"{np.median(below[doneA>0]/okA):.2f} of them below overlap 0.1 | "
              f"B: spectral overlap {np.median(np.abs(m_spec)):.2f}, total "
              f"{n_spec + np.median(okB):7.0f} samples ({len(okB)}/{R})  [{time.time()-t0:.0f}s]", flush=True)
    medA = [float(np.median([s for s in res["A"][d]["steps"] if s > 0])) for d in dims]
    medB = [float(res["B"][d]["n_spec"] + np.median([s for s in res["B"][d]["sgd_steps"] if s >= 0])) for d in dims]
    res["expA"] = float(np.polyfit(np.log(dims), np.log(medA), 1)[0])
    res["expB"] = float(np.polyfit(np.log(dims), np.log(medB), 1)[0])
    res["medA"], res["medB"] = medA, medB
    print(f"fitted exponents: SGD from the equator d^{res['expA']:.2f}; Stokes start + SGD d^{res['expB']:.2f}")
    print("sample ratio A/B:", [round(a / b, 1) for a, b in zip(medA, medB)])
    res["flops"] = flop_accounting(res)
    fr = [res["flops"][d]["ratio"] for d in dims]
    res["expFlopRatio"] = float(np.polyfit(np.log(dims), np.log(fr), 1)[0])
    json.dump(res, open("results_search.json", "w"), indent=1)

if __name__ == "__main__":
    main()
