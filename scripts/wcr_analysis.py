"""Confirmatory estimator for theory.md v0.4: weighted linear model + restricted wild cluster bootstrap-t (WCR-t).

Pre-registered test: wcr() (CR1 t, Rademacher), B = 9999, p = (count + 1) / (B + 1). wcr3() (CV3 SE) is kept for
the record: on the v0.4 design it did not reduce the simulated size (0.056 vs 0.057 at nominal .05); both tails
over-reject equally (0.055 / 0.055), Mammen weights were worse (0.061) -> report the simulated size instead.

Model (per page row i, cluster = document g):  d_i = beta * X_i + Z_i' gamma + u_i,  weights w_i (= 1/n_ev).
Z holds the intercept and covariates (log n_ev, has_table, log doc pages, dataset dummies, ...).
Test H0: beta = b0 one-sided. Restricted fit imposes beta = b0 (WLS of d - b0*X on Z); bootstrap
d* = restricted fit + v_g * restricted residual, v_g Rademacher per document; each draw refits the full model
and computes the CR1 cluster-robust t. Everything is done through Frisch-Waugh with per-cluster sums, so a draw
costs O(G * p) instead of a refit over all rows (checked against direct refits in self_test()).

Effect on the pp scale = beta * (X85 - X15), percentiles over question-level X (theory.md v0.4).
"""
import numpy as np


def _check_clusters(g, G):
    """Cluster ids must be compact 0..G-1 with every cluster non-empty (G enters CR1 as G / (G - 1))."""
    cnt = np.bincount(g, minlength=G)
    assert len(cnt) == G and cnt.min() > 0, "cluster ids must be compact 0..G-1 and non-empty"


def _count(t_b, t_obs, upper):
    """Bootstrap count for p = (count + 1) / (B + 1); non-finite draws (zero SE) count as exceeding (conservative)."""
    bad = ~np.isfinite(t_b)
    hit = (t_b >= t_obs) if upper else (t_b <= t_obs)
    return int(np.sum(hit & ~bad) + bad.sum())


def weights(rng, B, G, kind="rademacher"):
    """(B, G) wild-bootstrap weights: Rademacher (H1, H1b, H3(b)) or Mammen two-point (E v = 0, E v^2 = E v^3 = 1)."""
    if kind not in ("rademacher", "mammen"):
        raise ValueError(f"unknown wild weight kind: {kind!r}")
    if kind == "rademacher":
        return rng.choice([-1.0, 1.0], size=(B, G))
    s5 = np.sqrt(5.0)
    lo, hi = -(s5 - 1) / 2, (s5 + 1) / 2
    return np.where(rng.random((B, G)) < (s5 + 1) / (2 * s5), lo, hi)


def _wls(Z, y, w):
    ZtW = Z.T * w
    return np.linalg.solve(ZtW @ Z, ZtW @ y)


def wcr(d, x, Z, w, g, b0, upper, V, return_t=False):
    """One-sided WCR-t p-value for H0: beta = b0 (upper=True: alternative beta > b0).

    d, x, w: (n,); Z: (n, p) including an intercept column; g: (n,) cluster ids 0..G-1; V: (B, G) of +-1.
    Returns (p_value, beta_hat, t_obs). Zero cluster-robust SE -> p = 1 (test undefined, never reject).
    """
    G = V.shape[1]
    _check_clusters(g, G)
    agg = lambda v: np.bincount(g, v, G)
    ZtWZ_inv = np.linalg.inv((Z.T * w) @ Z)
    xt = x - Z @ (ZtWZ_inv @ ((Z.T * w) @ x))           # x residualised on Z (W-metric)
    sxx = (w * xt * xt).sum()
    if sxx <= 0:
        return 1.0, float("nan"), float("nan")
    beta = (w * xt * d).sum() / sxx
    e = d - b0 * x - Z @ (ZtWZ_inv @ ((Z.T * w) @ (d - b0 * x)))   # restricted residual (orthogonal to Z)
    Q = agg(w * xt * e)                                   # (G,)
    T = agg(w * xt * xt)                                  # (G,)
    A = np.stack([agg(w * Z[:, j] * e) for j in range(Z.shape[1])], 1)        # (G, p)
    C = np.stack([agg(w * xt * Z[:, j]) for j in range(Z.shape[1])], 1)       # (G, p)
    cf = G / (G - 1)

    def tstats(Vm):
        db = (Vm @ Q) / sxx                               # beta* - b0
        delta = (Vm @ A) @ ZtWZ_inv.T                     # (B, p): projection of v*e on Z
        score = Vm * Q - delta @ C.T - db[:, None] * T    # (B, G) cluster scores of x~ * u*
        se = np.sqrt(cf * (score * score).sum(1)) / sxx
        with np.errstate(invalid="ignore", divide="ignore"):
            return db / se

    # observed t (around b0) uses the unrestricted residual; equivalently the draw with all v = 1 plus the shift
    u = d - beta * x - Z @ (ZtWZ_inv @ ((Z.T * w) @ (d - beta * x)))
    se_obs = np.sqrt(cf * (agg(w * xt * u) ** 2).sum()) / sxx
    if not se_obs > 0:
        return 1.0, float(beta), float("nan")
    t_obs = (beta - b0) / se_obs
    t_b = np.concatenate([tstats(V[i:i + 2000]) for i in range(0, len(V), 2000)])
    if return_t:
        return t_obs, t_b
    k = _count(t_b, t_obs, upper)
    return float((k + 1) / (len(t_b) + 1)), float(beta), float(t_obs)   # (count + 1) / (B + 1)


def wcr3(d, x, Z, w, g, b0, upper, V, return_t=False):
    """WCR3 (MacKinnon, Nielsen & Webb 2023): restricted wild cluster bootstrap with the CV3 (leave-one-cluster-out
    jackknife) SE, var = (G-1)/G * sum_g (beta_(g) - beta)^2. Same arguments / return as wcr().
    Each draw: beta* and all beta*_(g) from per-cluster sums S_g = D_g' W_g y*_g, so no refits are needed."""
    G = V.shape[1]
    _check_clusters(g, G)
    D = np.column_stack([x, Z])
    n, p = D.shape
    A = (D.T * w) @ D
    Ag = np.zeros((G, p, p))
    np.add.at(Ag, g, w[:, None, None] * D[:, :, None] * D[:, None, :])
    m = np.linalg.inv(A[None] - Ag)[:, 0, :]                    # (G, p): row 0 of (A - A_g)^-1
    a0 = np.linalg.inv(A)[0]                                    # (p,)
    gam = _wls(Z, d - b0 * x, w)
    yr = b0 * x + Z @ gam
    e = d - yr
    Sr = np.stack([np.bincount(g, w * D[:, j] * yr, G) for j in range(p)], 1)   # (G, p)
    Se = np.stack([np.bincount(g, w * D[:, j] * e, G) for j in range(p)], 1)

    def tstats(Vm):
        S = Sr[None] + Vm[:, :, None] * Se[None]                # (B, G, p)
        St = S.sum(1)                                           # (B, p)
        beta = St @ a0
        bg = np.einsum("gj,bgj->bg", m, St[:, None, :] - S)     # leave-one-cluster-out betas
        se = np.sqrt((G - 1) / G * ((bg - beta[:, None]) ** 2).sum(1))
        with np.errstate(invalid="ignore", divide="ignore"):
            return beta, (beta - b0) / se

    beta_obs, t_obs = tstats(np.ones((1, G)))
    beta_obs, t_obs = float(beta_obs[0]), float(t_obs[0])
    t_b = np.concatenate([tstats(V[i:i + 1000])[1] for i in range(0, len(V), 1000)])
    if return_t:
        return t_obs, t_b
    if not np.isfinite(t_obs):
        return 1.0, beta_obs, t_obs
    k = _count(t_b, t_obs, upper)
    return float((k + 1) / (len(t_b) + 1)), beta_obs, t_obs


def wcr_mean(y, w, g, mu0, upper, V):
    """One-sided WCR-t p-value for a weighted mean (intercept-only model; H3(b) paired difference).
    H0: mean = mu0; restricted draws y* = mu0 + v_g (y - mu0); CR1 SE. Returns (p_value, mean_hat, t_obs)."""
    G = V.shape[1]
    _check_clusters(g, G)
    W = w.sum()
    Wg = np.bincount(g, w, G)
    mu = (w * y).sum() / W
    cf = G / (G - 1)
    se_obs = np.sqrt(cf * (np.bincount(g, w * (y - mu), G) ** 2).sum()) / W
    if not se_obs > 0:
        return 1.0, float(mu), float("nan")
    t_obs = (mu - mu0) / se_obs
    E = np.bincount(g, w * (y - mu0), G)
    dm = (V @ E) / W                                       # mu* - mu0
    score = V * E - dm[:, None] * Wg                       # per-cluster sums of w * (y* - mu*)
    with np.errstate(invalid="ignore", divide="ignore"):
        t_b = dm / (np.sqrt(cf * (score * score).sum(1)) / W)
    k = _count(t_b, t_obs, upper)
    return float((k + 1) / (len(t_b) + 1)), float(mu), float(t_obs)


def collapse_questions(d, x, Z, w, g, q):
    """Page rows -> question rows (mean d over a question's pages; X, Z, cluster constant within a question).
    With page weights 1/n_ev this gives identical estimates and WCR p-values (adviser 2026-12-01)."""
    nq = int(q.max()) + 1
    cnt = np.bincount(q, minlength=nq)
    first = np.full(nq, -1)
    first[q[::-1]] = np.arange(len(q))[::-1]
    return (np.bincount(q, d, nq) / cnt, x[first], Z[first], np.ones(nq), g[first])


def cr1_se(d, x, Z, w, g):
    """Unrestricted beta and its CR1 SE (for reporting only)."""
    G = int(g.max()) + 1
    D = np.column_stack([x, Z])
    theta = _wls(D, d, w)
    u = d - D @ theta
    bread = np.linalg.inv((D.T * w) @ D)
    S = np.stack([np.bincount(g, w * D[:, j] * u, G) for j in range(D.shape[1])], 1)
    V = G / (G - 1) * bread @ (S.T @ S) @ bread
    return theta, np.sqrt(np.diag(V))


def confirmatory_test(d, x, Z, w, g, span, sesoi=0.05, B=9999, seed=0):
    """Effect (pp) = beta * span; p_sup for H0 effect <= 0; p_fal for H0 effect >= sesoi."""
    G = int(g.max()) + 1
    V = np.random.default_rng(seed).choice([-1.0, 1.0], size=(B, G))
    p_sup, beta, _ = wcr(d, x, Z, w, g, 0.0, True, V)
    p_fal, _, _ = wcr(d, x, Z, w, g, sesoi / span, False, V)
    return {"effect": beta * span, "beta": beta, "p_sup": p_sup, "p_fal": p_fal}


def decide(p_sup, p_fal, alpha_holm, alpha_fal=0.05):
    """Four pre-registered outcomes (theory.md v0.4)."""
    sup = alpha_holm is not None and p_sup < alpha_holm   # None: Holm stopped before this test
    fal = p_fal < alpha_fal
    if sup and fal:
        return "positive but below SESOI"
    if sup:
        return "supported"
    if fal:
        return "falsified"
    return "inconclusive"


def decide_h3(p_sup_a, p_sup_b, p_fal_a, p_fal_b, alpha_holm, alpha_fal_each=0.025):
    """H3 (theory.md): p_sup(H3) = max(p_sup(a), p_sup(b)) enters Holm with H1 / H1b (intersection-union test);
    falsified = (a) p_fal < .025 or (b) lower-tail p < .025. Same four outcomes as decide()."""
    sup = alpha_holm is not None and max(p_sup_a, p_sup_b) < alpha_holm   # None: Holm stopped earlier
    fal = (p_fal_a < alpha_fal_each) or (p_fal_b < alpha_fal_each)
    if sup and fal:
        return "positive but below SESOI"
    if sup:
        return "supported"
    if fal:
        return "falsified"
    return "inconclusive"


def holm(pvals, alpha=0.05):
    """Holm step-down over a dict {name: p}; returns {name: threshold applied, or None once the procedure stopped}."""
    out, stopped = {}, False
    for i, (name, p) in enumerate(sorted(pvals.items(), key=lambda kv: kv[1])):
        thr = alpha / (len(pvals) - i)
        out[name] = None if stopped else thr
        stopped = stopped or p >= thr
    return out


def self_test(seed=1):
    """Compare the fast bootstrap t against direct WLS refits with CR1 SEs."""
    rng = np.random.default_rng(seed)
    G, n = 30, 400
    g = rng.integers(0, G, n)
    g[:G] = np.arange(G)
    x = rng.normal(size=n)
    Z = np.column_stack([np.ones(n), rng.normal(size=n), rng.normal(size=G)[g], (g % 3 == 0).astype(float)])
    w = rng.uniform(0.2, 1, n)
    d = 0.3 * x + Z @ np.array([0.1, 0.5, -0.2, 0.3]) + rng.normal(size=G)[g] + rng.normal(size=n)
    b0 = 0.1
    V = rng.choice([-1.0, 1.0], size=(5, G))
    # direct
    D = np.column_stack([x, Z])
    gam = _wls(Z, d - b0 * x, w)
    yr = b0 * x + Z @ gam
    e = d - yr
    direct = []
    for v in V:
        ys = yr + v[g] * e
        theta, se = cr1_se(ys, x, Z, w, g)
        direct.append((theta[0] - b0) / se[0])
    theta, se = cr1_se(d, x, Z, w, g)
    t_obs_direct = (theta[0] - b0) / se[0]
    # fast
    _, beta, _ = wcr(d, x, Z, w, g, b0, True, V)
    t_obs, t_b = wcr(d, x, Z, w, g, b0, True, V, return_t=True)
    assert abs(beta - theta[0]) < 1e-10, (beta, theta[0])
    assert abs(t_obs - t_obs_direct) < 1e-8, (t_obs, t_obs_direct)
    assert np.allclose(t_b, direct, atol=1e-8), (t_b, direct)
    return float(np.max(np.abs(t_b - np.array(direct))))


def self_test_wcr3(seed=2):
    """WCR3 bootstrap t's vs direct leave-one-cluster-out refits; page vs question-level equivalence for wcr()."""
    rng = np.random.default_rng(seed)
    G, nq = 25, 120
    gq = rng.integers(0, G, nq); gq[:G] = np.arange(G)
    neq = rng.integers(1, 6, nq)
    q = np.repeat(np.arange(nq), neq)
    g = gq[q]
    xq = rng.normal(size=nq)
    Zq = np.column_stack([np.ones(nq), np.log(neq), rng.normal(size=G)[gq], (gq % 2).astype(float)])
    x, Z, w = xq[q], Zq[q], 1.0 / neq[q]
    d = rng.choice([-1.0, 0.0, 1.0], size=len(q), p=[.15, .7, .15]) + 0.1 * x
    b0 = 0.05
    V = rng.choice([-1.0, 1.0], size=(4, G))
    t_obs, t_b = wcr3(d, x, Z, w, g, b0, True, V, return_t=True)
    D = np.column_stack([x, Z])
    gam = _wls(Z, d - b0 * x, w)
    yr = b0 * x + Z @ gam
    e = d - yr
    direct = []
    for v in np.vstack([np.ones(G), V]):
        ys = yr + v[g] * e
        beta = _wls(D, ys, w)[0]
        bg = np.array([_wls(D[g != k], ys[g != k], w[g != k])[0] for k in range(G)])
        direct.append((beta - b0) / np.sqrt((G - 1) / G * ((bg - beta) ** 2).sum()))
    assert abs(t_obs - direct[0]) < 1e-8 and np.allclose(t_b, direct[1:], atol=1e-8), (t_obs, t_b, direct)
    V2 = rng.choice([-1.0, 1.0], size=(199, G))
    pg = wcr(d, x, Z, w, g, b0, True, V2)[0], wcr3(d, x, Z, w, g, b0, True, V2)[0]
    pq = wcr(*collapse_questions(d, x, Z, w, g, q)[:4], gq, b0, True, V2)[0], \
        wcr3(*collapse_questions(d, x, Z, w, g, q)[:4], gq, b0, True, V2)[0]
    assert pg == pq, (pg, pq)
    return max(abs(a - b) for a, b in zip(t_b, direct[1:])), pg


if __name__ == "__main__":
    print("self-test CR1:", self_test())
    print("self-test WCR3 + collapse:", self_test_wcr3())
