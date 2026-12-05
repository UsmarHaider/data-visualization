"""
edalib — Week 8's toolkit: the wide file, the hole you filled, and the leak.

Built on Week 3's `vizlib` the same way `tslib` (Week 4), `geolib` (Week 5)
and `dashlib` (Week 7) are, so anything drawn here inherits the course
palette and the export rules by construction. Nothing earlier was rewritten.
This file adds only what goes wrong once the file is **wider than you can
read** and you start *fitting* things to it rather than only drawing it.

Weeks 1-7 asked whether your picture told the truth about your data. This
week asks whether your *data* still tells the truth about the world after
you processed it — and the four failures that only exist once it does not:

1.  **The hole you filled changed the answer.** An empty cell is not a
    missing value at random; it is usually missing *because* of what it
    would have said. Fill it with the column mean and you have invented
    rows that agree with each other more than the real ones do, which
    shrinks the spread and flattens every correlation that column was in.
    `missingness_report()` tests whether the blanks depend on another
    column; `imputation_effect()` prices each strategy in means, spreads
    and correlations before you commit to one.

2.  **One number hid two opposite stories.** Week 7's reversal was a rate
    that rose while every group fell. Its correlation twin is a pooled `r`
    with one sign and a within-group `r` with the other, which is the same
    confounding seen through a scatter plot. `pooled_vs_within()` measures
    it and sets `reversal=True`.

3.  **PCA answered a question about your units.** PCA maximises variance,
    and variance has units, so the column measured in the largest numbers
    becomes PC1 on its own and the result is a fact about your spreadsheet.
    `scale_sensitivity()` runs it both ways and prints the two answers side
    by side. Then `variance_vs_signal()` makes the harder point: even
    correctly scaled, the widest-spreading column need not be the useful one.

4.  **The score was about your own test set.** Every step that *learns*
    something — an imputer's mean, a scaler's sd, a selector's shortlist,
    PCA's axes — must learn it from the training rows only. Fit it on
    everything first and the number you report is partly a measurement of
    your own answer key. `honest_vs_leaked()` runs the same model both ways
    and returns the gap, which is the only honest way to see a leak: you
    cannot spot it by reading the code, because leaked code looks tidier.

`pca_fit()` is a six-line PCA in plain numpy, so Parts B-D need no
scikit-learn; `has_sklearn()` says whether the optional parts are available.
Nobody is blocked on an install, for the same reason `tslib` shipped its own
treemap and `geolib` needs no GIS stack.

    python3 edalib.py        # self-tests on made-up numbers
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import vizlib
from vizlib import PALETTE

__all__ = [
    # the audit
    "audit_frame", "code_scan", "missingness_report", "duplicate_report",
    "twin_columns", "constant_columns",
    # the statistics
    "stat_table", "centre_advice", "outlier_fences",
    # what one number hides
    "pooled_vs_within", "imputation_effect",
    # reduction
    "pca_fit", "scale_sensitivity", "scree", "loading_table",
    "variance_vs_signal", "honest_vs_leaked", "distance_fidelity",
    "has_sklearn",
]

#: Values an instrument or a form writes when it has nothing to report.
#: A value that cannot occur in the real world is a code, not a measurement.
SENTINELS = (-9999, -999, -99, -9, -1, 999, 9999, 99999)


def has_sklearn() -> bool:
    """True if scikit-learn is importable. Only Part E's helpers need it."""
    try:
        import sklearn  # noqa: F401
        return True
    except Exception:
        return False


def _numeric(df, cols=None):
    if cols is not None:
        return list(cols)
    return list(df.select_dtypes("number").columns)


# ===================================================== 1. the audit ======

def audit_frame(df: pd.DataFrame, key: str | None = None) -> pd.DataFrame:
    """One row per column: dtype, blanks, distinct values, range, flags.

    This is `df.info()` and `df.describe()` in one table you can sort, plus
    the three flags that matter on a wide file: constant, text-that-should-
    be-numeric, and a numeric range that contains an impossible value.
    """
    rows = []
    for c in df.columns:
        s = df[c]
        n_miss = int(s.isna().sum())
        nu = int(s.nunique(dropna=True))
        num = pd.to_numeric(s, errors="coerce")
        numeric_like = num.notna().sum() >= 0.98 * s.notna().sum() and s.notna().any()
        rows.append({
            "column": c,
            "dtype": str(s.dtype),
            "n": int(s.notna().sum()),
            "missing": n_miss,
            "missing_pct": round(n_miss / len(df) * 100, 2) if len(df) else 0.0,
            "distinct": nu,
            "min": num.min() if numeric_like else "",
            "max": num.max() if numeric_like else "",
            "constant": nu <= 1,
            "text_but_numeric": s.dtype == object and numeric_like,
            "has_negative": bool(numeric_like and (num < 0).any()),
        })
    out = pd.DataFrame(rows).set_index("column")
    if key is not None:
        out.attrs["key_unique"] = bool(df[key].is_unique)
        out.attrs["key_duplicates"] = int(df[key].duplicated().sum())
    return out


def code_scan(df: pd.DataFrame, cols=None, codes=SENTINELS) -> pd.DataFrame:
    """Which columns contain operator codes, which code, and how many rows.

    A code is a sentinel the instrument writes instead of a measurement, so
    it is reported per (column, value) pair and never averaged. Judgement is
    still yours: `-1` in a temperature column may be a Tuesday in January.
    """
    rows = []
    for c in _numeric(df, cols):
        s = pd.to_numeric(df[c], errors="coerce")
        for v in codes:
            n = int((s == v).sum())
            if n:
                rows.append({"column": c, "code": v, "rows": n,
                             "pct": round(n / len(df) * 100, 3),
                             "share_of_column": round(n / max(1, s.notna().sum()) * 100, 2)})
    return pd.DataFrame(rows, columns=["column", "code", "rows", "pct",
                                       "share_of_column"])


def missingness_report(df: pd.DataFrame, cols=None, against=None,
                       min_d: float = 0.20) -> pd.DataFrame:
    """Per column with blanks: how many, and whether the blanks depend on
    another column — which is the difference between MCAR and MNAR.

    For every candidate column it compares its mean over the rows where the
    target is missing against the rows where it is present, as a standardised
    difference `d`. A `d` above `min_d` on any column means the blanks are
    **not** at random, so mean-imputing the target will bias it. `mechanism`
    says which column carries the strongest dependence.
    """
    cand = _numeric(df, against)
    rows = []
    for c in (_numeric(df, cols) + [x for x in df.columns
                                    if df[x].dtype == object]
              if cols is None else list(cols)):
        s = df[c]
        n_miss = int(s.isna().sum())
        if not n_miss or n_miss == len(df):
            continue
        miss = s.isna()
        best, best_d = "", 0.0
        for o in cand:
            if o == c:
                continue
            v = pd.to_numeric(df[o], errors="coerce")
            a, b = v[miss], v[~miss]
            if a.notna().sum() < 20 or b.notna().sum() < 20:
                continue
            sd = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
            if not np.isfinite(sd) or sd == 0:
                continue
            d = (a.mean() - b.mean()) / sd
            if abs(d) > abs(best_d):
                best, best_d = o, d
        rows.append({
            "column": c, "missing": n_miss,
            "missing_pct": round(n_miss / len(df) * 100, 2),
            "depends_most_on": best, "d": round(float(best_d), 3),
            "mechanism": ("not MCAR" if abs(best_d) >= min_d else
                          "consistent with MCAR"),
        })
    out = pd.DataFrame(rows, columns=["column", "missing", "missing_pct",
                                      "depends_most_on", "d", "mechanism"])
    return out.sort_values("missing", ascending=False).reset_index(drop=True)


def duplicate_report(df: pd.DataFrame, key: str) -> dict:
    """Exact duplicate rows, repeated keys, and whether the repeats agree.

    Three different findings with three different fixes: a byte-identical row
    is a re-submission and one copy is dropped; a repeated key whose rows
    *disagree* needs a stated rule (keep the latest, keep the completest);
    and `conflict_columns` names the columns the repeats disagree in, which
    is usually how you work out which rule is right.
    """
    exact = int(df.duplicated().sum())
    dup_mask = df[key].duplicated(keep=False)
    dups = df[dup_mask]
    conflict, cols = 0, {}
    for _, g in dups.groupby(key, sort=False):
        if len(g.drop_duplicates()) > 1:
            conflict += 1
            for c in df.columns:
                if g[c].nunique(dropna=False) > 1:
                    cols[c] = cols.get(c, 0) + 1
    return {
        "rows": len(df),
        "exact_duplicate_rows": exact,
        "distinct_keys": int(df[key].nunique()),
        "rows_with_repeated_key": int(dup_mask.sum()),
        "surplus_rows": int(df[key].duplicated().sum()),
        "keys_whose_rows_conflict": conflict,
        "conflict_columns": dict(sorted(cols.items(), key=lambda kv: -kv[1])),
    }


def twin_columns(df: pd.DataFrame, cols=None, thresh: float = 0.95,
                 dep_tol: float = 5e-3) -> dict:
    """Columns that are each other, and columns that are a sum of others.

    `pairs` is every pair above `thresh` in absolute correlation — the same
    measurement in two units, or a near-copy. `dependent` is the harder case:
    a column reproduced by a linear combination of the others to within
    `dep_tol` of its own spread, which no pairwise correlation will show.
    Dependence is a property of a *set*, so every member of one is listed.
    `dep_tol` defaults to 0.5% because a column stored to one decimal place
    carries rounding of about that size; a genuinely free column in a real
    panel sits two orders of magnitude above it, so the margin is wide.
    A *non-linear* derivation (a power law, a ratio of three columns) is
    invisible here by construction — for those, read the data dictionary.
    """
    cols = _numeric(df, cols)
    X = df[cols].apply(pd.to_numeric, errors="coerce")
    cm = X.corr().abs()
    pairs = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            r = cm.loc[a, b]
            if np.isfinite(r) and r >= thresh:
                pairs.append((a, b, round(float(r), 6)))
    pairs.sort(key=lambda t: -t[2])

    # Standardise before the least squares: a matrix whose columns span
    # 1e-1 to 1e7 is badly conditioned, and `lstsq` will quietly truncate
    # the small ones, so an exactly dependent column comes back as free.
    Z = X.dropna()
    dependent = []
    if len(Z) > len(cols) + 10:
        keep = [o for o in cols if Z[o].std(ddof=1) > 0]
        W = (Z[keep] - Z[keep].mean()) / Z[keep].std(ddof=1)
        for c in keep:
            others = [o for o in keep if o != c]
            A = np.c_[W[others].values, np.ones(len(W))]
            beta, *_ = np.linalg.lstsq(A, W[c].values, rcond=None)
            resid = W[c].values - A @ beta
            rel = float(np.sqrt(np.mean(resid ** 2)))   # W[c] already has sd 1
            if rel < dep_tol:
                dependent.append((c, round(rel, 8)))
    return {"pairs": pairs, "dependent": dependent,
            "n_pairs": len(pairs), "n_dependent": len(dependent)}


def constant_columns(df: pd.DataFrame, cols=None,
                     rel_var: float = 1e-4) -> pd.DataFrame:
    """Columns that barely move, judged on a scale-free measure, not variance.

    `VarianceThreshold(0.01)` is a unit trap: on standardised data every
    variance is 1 so it drops nothing, and on raw data it drops whichever
    column happens to be measured in small numbers. This uses the coefficient
    of variation and the share of the most common value instead.
    """
    rows = []
    for c in _numeric(df, cols):
        s = pd.to_numeric(df[c], errors="coerce").dropna()
        if s.empty:
            continue
        mu, sd = s.mean(), s.std(ddof=1)
        cv = abs(sd / mu) if mu else np.inf
        top = s.value_counts(normalize=True).iloc[0]
        rows.append({"column": c, "distinct": int(s.nunique()),
                     "cv": round(float(cv), 6),
                     "top_value_share": round(float(top), 4),
                     "near_constant": bool(cv ** 2 < rel_var or top > 0.995)})
    out = pd.DataFrame(rows, columns=["column", "distinct", "cv",
                                      "top_value_share", "near_constant"])
    return out.sort_values("cv").reset_index(drop=True)


# ================================================= 2. the statistics =====

def stat_table(df: pd.DataFrame, cols=None) -> pd.DataFrame:
    """Centre, spread and shape for every numeric column, plus which average
    to quote.

    Mean, median, mode, sd, IQR, skew and excess kurtosis in one table — the
    reference slide, computed. `quote` applies one rule and states it: a
    column skewed past ±1 is reported as a median with an IQR, because its
    mean is being pulled by the tail and will not describe a typical row.
    """
    cols = _numeric(df, cols)
    X = df[cols].apply(pd.to_numeric, errors="coerce")
    q1, q3 = X.quantile(.25), X.quantile(.75)
    mode = X.apply(lambda s: s.mode().iloc[0] if not s.mode().empty else np.nan)
    out = pd.DataFrame({
        "n": X.notna().sum(), "mean": X.mean(), "median": X.median(),
        "mode": mode, "sd": X.std(ddof=1), "IQR": q3 - q1,
        "min": X.min(), "max": X.max(),
        "skew": X.skew(), "kurtosis": X.kurt(),
    })
    out["cv"] = (out["sd"] / out["mean"]).abs()
    out["quote"] = np.where(out["skew"].abs() > 1, "median + IQR", "mean + sd")
    return out.round(4)


def centre_advice(x, name: str = "the column") -> str:
    """One sentence: which average to quote for this column, and why."""
    s = pd.to_numeric(pd.Series(x), errors="coerce").dropna()
    sk = float(s.skew())
    if abs(sk) <= 1:
        return (f"{name}: skew {sk:+.2f}, so the mean ({s.mean():.3g}) and the "
                f"median ({s.median():.3g}) agree — quote the mean with its sd "
                f"({s.std(ddof=1):.3g}).")
    side = "right" if sk > 0 else "left"
    return (f"{name}: skew {sk:+.2f} ({side}-skewed), so the mean "
            f"({s.mean():.3g}) sits {abs(s.mean() - s.median()) / (s.std(ddof=1) or 1):.2f} sd "
            f"from the median ({s.median():.3g}) — quote the median with its "
            f"IQR ({s.quantile(.75) - s.quantile(.25):.3g}).")


def outlier_fences(x, z: float = 3.0, k: float = 1.5) -> dict:
    """The 1.5xIQR fence and the z-score rule, their counts, and where they
    disagree.

    They are different claims: the IQR fence is about the middle half of the
    data and survives a heavy tail, while the z rule is about a mean and an
    sd the outliers themselves inflated. On skewed data the IQR flags more.
    Report both counts and the rule you acted on.
    """
    s = pd.to_numeric(pd.Series(x), errors="coerce").dropna()
    q1, q3 = s.quantile(.25), s.quantile(.75)
    iqr = q3 - q1
    lo, hi = q1 - k * iqr, q3 + k * iqr
    m, sd = s.mean(), s.std(ddof=1)
    zlo, zhi = m - z * sd, m + z * sd
    a = (s < lo) | (s > hi)
    b = (s < zlo) | (s > zhi)
    return {
        "n": int(s.size), "skew": round(float(s.skew()), 3),
        "iqr_fence": (round(float(lo), 4), round(float(hi), 4)),
        "iqr_flagged": int(a.sum()),
        "z_fence": (round(float(zlo), 4), round(float(zhi), 4)),
        "z_flagged": int(b.sum()),
        "both": int((a & b).sum()),
        "iqr_only": int((a & ~b).sum()), "z_only": int((b & ~a).sum()),
    }


# ============================================ 3. what one number hides ===

def pooled_vs_within(df: pd.DataFrame, x: str, y: str, by: str) -> dict:
    """Pooled correlation against the within-group correlations, and whether
    they disagree in sign.

    This is Week 7's `rate_decomposition()` for a scatter plot: when a
    confounder shifts both variables between groups, the pooled `r` measures
    the confounder and the within-group `r` measures the relationship. Sets
    `reversal=True` when the pooled sign is opposite to every group's, which
    means the pooled number is an artefact of the grouping.
    """
    d = df[[x, y, by]].dropna()
    pooled = float(d[x].corr(d[y]))
    rows, num, den = [], 0.0, 0
    for g, sub in d.groupby(by):
        if len(sub) < 10:
            continue
        r = float(sub[x].corr(sub[y]))
        rows.append({by: g, "n": len(sub), "r": round(r, 4),
                     f"mean_{x}": round(float(sub[x].mean()), 4),
                     f"mean_{y}": round(float(sub[y].mean()), 4)})
        num += len(sub) * r
        den += len(sub)
    within = num / den if den else float("nan")
    signs = {np.sign(r["r"]) for r in rows}
    return {
        "x": x, "y": y, "by": by, "n": len(d),
        "pooled_r": round(pooled, 4),
        "within_r_weighted": round(float(within), 4),
        "groups": pd.DataFrame(rows),
        "reversal": bool(len(signs) == 1 and signs != {np.sign(pooled)}
                         and pooled != 0),
        "note": (f"pooled r = {pooled:+.3f} but the within-{by} r = "
                 f"{within:+.3f} — the pooled number is measuring {by}."),
    }


def imputation_effect(df: pd.DataFrame, col: str, on: str | None = None,
                      strategies=("mean", "median", "regression")) -> pd.DataFrame:
    """What each way of filling a column does to its mean, its spread and its
    correlation with another column.

    One row per strategy plus a `complete-case` row to compare against. The
    sd column is the one to read: mean-imputation inserts the same value many
    times, so it always shrinks the spread, and every correlation that column
    is in shrinks with it. With `on` set, `r` prices that damage directly.
    """
    s = pd.to_numeric(df[col], errors="coerce")
    miss = s.isna()
    other = pd.to_numeric(df[on], errors="coerce") if on else None
    rows = [{
        "strategy": "complete-case", "n_used": int((~miss).sum()),
        "mean": s.mean(), "sd": s.std(ddof=1),
        "r": (s[~miss].corr(other[~miss]) if on else np.nan),
    }]
    for how in strategies:
        f = s.copy()
        if how == "mean":
            f = f.fillna(s.mean())
        elif how == "median":
            f = f.fillna(s.median())
        elif how == "zero":
            f = f.fillna(0.0)
        elif how == "regression":
            if other is None:
                continue
            ok = (~miss) & other.notna()
            beta = np.polyfit(other[ok], s[ok], 1)
            f = f.where(~miss, np.polyval(beta, other))
        else:
            raise ValueError(f"unknown strategy: {how}")
        rows.append({"strategy": how, "n_used": len(f),
                     "mean": f.mean(), "sd": f.std(ddof=1),
                     "r": (f.corr(other) if on else np.nan)})
    out = pd.DataFrame(rows).set_index("strategy").round(4)
    out["sd_vs_complete"] = (out["sd"] / out.loc["complete-case", "sd"]).round(4)
    if on:
        out["r_vs_complete"] = (out["r"] / out.loc["complete-case", "r"]).round(4)
    out.attrs["col"] = col
    out.attrs["filled"] = int(miss.sum())
    return out


# ================================================== 4. reduction =========

def pca_fit(X, standardise: bool = True):
    """PCA in plain numpy: centre, optionally scale, eigendecompose, project.

    Returns `(scores, components, evr, centre, scale)`. `components[i]` is
    the loading vector of PC(i+1) and `evr` its share of total variance.
    Equivalent to `sklearn.decomposition.PCA` up to the sign of each axis,
    which is arbitrary in both.
    """
    A = np.asarray(X, float)
    centre = A.mean(axis=0)
    A = A - centre
    scale = A.std(axis=0, ddof=1) if standardise else np.ones(A.shape[1])
    scale = np.where(scale == 0, 1.0, scale)
    A = A / scale
    S = np.cov(A, rowvar=False)
    vals, vecs = np.linalg.eigh(S)
    order = np.argsort(-vals)
    vals, vecs = vals[order], vecs[:, order]
    return A @ vecs, vecs.T, vals / vals.sum(), centre, scale


def scale_sensitivity(df: pd.DataFrame, cols=None, target: float = 0.95) -> dict:
    """Run PCA with and without standardising, and print the two answers.

    PCA maximises variance and variance has units, so on unscaled data the
    column written in the largest numbers becomes PC1 almost alone. The gap
    between `raw` and `standardised` below is the cost of forgetting to
    scale; `raw_pc1_column` names the column that ate the analysis.
    """
    cols = _numeric(df, cols)
    X = df[cols].apply(pd.to_numeric, errors="coerce").dropna()
    out = {"n": len(X), "p": len(cols)}
    for tag, std in (("raw", False), ("standardised", True)):
        _, comp, evr, _, _ = pca_fit(X.values, standardise=std)
        cum = np.cumsum(evr)
        j = int(np.argmax(np.abs(comp[0])))
        out[tag] = {
            "pc1_pct": round(float(evr[0] * 100), 3),
            "pc2_pct": round(float(evr[1] * 100), 3),
            f"k_for_{int(target*100)}pct": int(np.searchsorted(cum, target) + 1),
            "pc1_top_column": cols[j],
            "pc1_top_loading": round(float(comp[0][j]), 4),
        }
    v = X.var(ddof=1)
    out["raw_pc1_column"] = out["raw"]["pc1_top_column"]
    out["largest_raw_variance"] = (str(v.idxmax()), float(v.max()))
    out["variance_ratio_max_min"] = float(v.max() / v[v > 0].min())
    out["note"] = (
        f"unscaled, PC1 is {out['raw']['pc1_pct']:.1f}% of the variance and it "
        f"is {out['raw']['pc1_top_column']}; standardised, PC1 is "
        f"{out['standardised']['pc1_pct']:.1f}% and it is "
        f"{out['standardised']['pc1_top_column']}.")
    return out


def scree(ax, evr, target: float = 0.95, elbow: bool = True, label=True):
    """Draw a scree plot with the cumulative line, the target k and the elbow.

    Both rules are drawn because they rarely agree: the target is where the
    cumulative line crosses, and the elbow is the component after which the
    *drops* stop being large — the largest second difference, which is the
    bend you would point at. Returns `(k_elbow, k_target)` so the number you
    chose can be written on the figure rather than said in the caption.
    """
    evr = np.asarray(evr, float)
    n = len(evr)
    xs = np.arange(1, n + 1)
    cum = np.cumsum(evr)
    k_t = int(np.searchsorted(cum, target) + 1)
    drops = -np.diff(evr)                       # how much each step loses
    k_e = (int(np.argmax(drops[:-1] - drops[1:])) + 1
           if elbow and n > 3 else 1)           # the bend, not the first step

    ax.bar(xs, evr * 100, color=PALETTE["series"][0], width=0.72,
           label="per component")
    ax.plot(xs, cum * 100, color=PALETTE["series"][1], marker="o", ms=3.2,
             lw=1.4, label="cumulative")
    ax.axhline(target * 100, color=PALETTE["muted"], lw=0.9, ls=":")
    ax.axvline(k_t, color=PALETTE["series"][1], lw=0.9, ls="--")
    if elbow:
        ax.axvline(k_e, color=PALETTE["highlight"], lw=0.9, ls="--")
    ax.set_xlabel("component")
    ax.set_ylabel("% of total variance")
    ax.set_ylim(0, 103)
    ax.set_xlim(0.4, n + 0.6)
    if label:
        ax.annotate(f"{target:.0%} needs k={k_t}", (k_t, target * 100),
                    xytext=(6, -14), textcoords="offset points",
                    fontsize=8, color=PALETTE["series"][1])
        if elbow:
            ax.annotate(f"elbow at k={k_e}", (k_e, evr[k_e - 1] * 100),
                        xytext=(6, 10), textcoords="offset points",
                        fontsize=8, color=PALETTE["highlight"])
    return k_e, k_t


def loading_table(components, cols, k: int = 4, top: int = 5) -> pd.DataFrame:
    """What each of the first k components is made of: its `top` columns.

    A component is a weighted sum of your columns, so this table is the only
    thing that lets you say what PC1 *is*. If you cannot name it in five
    words from this table, you cannot put it in a caption.
    """
    comp = np.asarray(components, float)
    cols = list(cols)
    rows = []
    for i in range(min(k, comp.shape[0])):
        o = np.argsort(-np.abs(comp[i]))[:top]
        rows.append({
            "component": f"PC{i + 1}",
            "top_columns": ", ".join(f"{cols[j]} {comp[i][j]:+.2f}" for j in o),
            "max_abs_loading": round(float(np.abs(comp[i]).max()), 4),
            "n_above_0.25": int((np.abs(comp[i]) > 0.25).sum()),
        })
    return pd.DataFrame(rows).set_index("component")


def variance_vs_signal(df: pd.DataFrame, cols, target: str) -> pd.DataFrame:
    """Each column's share of total standardised variance against its own
    association with the target.

    PCA ranks columns by spread; a model cares about association. Plot one
    against the other and the columns in the bottom-right are the ones PCA
    will put in PC1 and a model will ignore — which is why "variance is not
    importance" is a sentence about this table.
    """
    cols = list(cols)
    y = pd.to_numeric(df[target], errors="coerce")
    X = df[cols].apply(pd.to_numeric, errors="coerce")
    raw = X.var(ddof=1)
    rows = []
    for c in cols:
        ok = X[c].notna() & y.notna()
        r = float(np.corrcoef(X.loc[ok, c], y[ok])[0, 1]) if ok.sum() > 10 else np.nan
        rows.append({"column": c,
                     "raw_variance": float(raw[c]),
                     "raw_variance_share": float(raw[c] / raw.sum()),
                     "abs_r_with_target": abs(r)})
    out = pd.DataFrame(rows).set_index("column")
    out["rank_by_variance"] = out["raw_variance"].rank(ascending=False).astype(int)
    out["rank_by_signal"] = (out["abs_r_with_target"].rank(ascending=False)
                             .fillna(len(out)).astype(int))
    out["rank_gap"] = out["rank_by_signal"] - out["rank_by_variance"]
    return out.round(6).sort_values("rank_by_variance")


def honest_vs_leaked(X, y, k: int = 10, seeds=range(10), interactions: bool = True,
                     folds: int = 5) -> dict:
    """The same model scored twice: every step inside the pipeline, and the
    selection done on all the rows first. The gap is the leak.

    `honest` puts the scaler and the selector inside the cross-validated
    pipeline, so each fold's shortlist is chosen without seeing its own test
    rows. `leaked` scales and selects on everything once, then cross-validates
    what is left — the ordinary, tidy-looking mistake. Averaged over `seeds`
    because at the sample sizes where leakage bites, one split is noise.
    """
    if not has_sklearn():
        raise RuntimeError("honest_vs_leaked() needs scikit-learn")
    from sklearn.preprocessing import StandardScaler, PolynomialFeatures
    from sklearn.feature_selection import SelectKBest, f_classif
    from sklearn.pipeline import Pipeline
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import cross_val_score, StratifiedKFold

    X = np.asarray(X, float)
    y = np.asarray(y)
    steps = [("scale", StandardScaler())]
    if interactions:
        steps += [("expand", PolynomialFeatures(2, interaction_only=True,
                                                include_bias=False)),
                  ("rescale", StandardScaler())]
    pipe = Pipeline(steps + [("select", SelectKBest(f_classif, k=k)),
                             ("model", LogisticRegression(max_iter=5000))])

    pre = StandardScaler().fit_transform(X)
    if interactions:
        pre = StandardScaler().fit_transform(
            PolynomialFeatures(2, interaction_only=True,
                               include_bias=False).fit_transform(pre))
    leaked_X = SelectKBest(f_classif, k=k).fit_transform(pre, y)

    H, L = [], []
    for s in seeds:
        cv = StratifiedKFold(folds, shuffle=True, random_state=s)
        H.append(cross_val_score(pipe, X, y, cv=cv).mean())
        L.append(cross_val_score(LogisticRegression(max_iter=5000),
                                 leaked_X, y, cv=cv).mean())
    return {
        "n": len(y), "p_in": X.shape[1], "p_expanded": pre.shape[1], "k": k,
        "honest_mean": round(float(np.mean(H)), 4),
        "honest_sd": round(float(np.std(H)), 4),
        "leaked_mean": round(float(np.mean(L)), 4),
        "leaked_sd": round(float(np.std(L)), 4),
        "gap": round(float(np.mean(L) - np.mean(H)), 4),
        "chance": round(float(max(np.mean(y), 1 - np.mean(y))), 4),
        "note": ("the honest number is the one you may report; the gap is what "
                 "selecting on all the rows bought you, and it is worth nothing"),
    }


def distance_fidelity(X_high, E_low, sample: int = 1500, seed: int = 0) -> dict:
    """Do the distances in a 2-D embedding mean anything? Spearman r between
    the high-dimensional and the embedded pairwise distances.

    PCA is a rotation, so it keeps the big distances and usually scores high.
    t-SNE and UMAP keep *near neighbours* near and say nothing about the gap
    between two clusters, so they score lower — which is the measurement
    behind "distances in a t-SNE plot lie". Subsamples, because the number of
    pairs grows as the square of the rows.
    """
    from scipy.spatial.distance import pdist
    from scipy.stats import spearmanr
    A = np.asarray(X_high, float)
    B = np.asarray(E_low, float)
    if len(A) != len(B):
        raise ValueError("X_high and E_low must have the same number of rows")
    if len(A) > sample:
        idx = np.random.default_rng(seed).choice(len(A), sample, replace=False)
        A, B = A[idx], B[idx]
    r = spearmanr(pdist(A), pdist(B)).statistic
    return {"n_rows": len(A), "n_pairs": len(A) * (len(A) - 1) // 2,
            "spearman_r": round(float(r), 4),
            "verdict": ("distances are broadly preserved" if r > 0.85 else
                        "distances are partly preserved — do not read gaps"
                        if r > 0.6 else
                        "distances are NOT preserved — read neighbours only")}


# ===================================================== self-test =========
if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    print(__doc__.strip().splitlines()[0])
    print("-" * 70)
    rng = np.random.default_rng(0)
    n = 900

    # a frame with one of everything this toolkit is for
    g = rng.choice(["north", "south", "east"], n)
    shift = pd.Series(g).map({"north": 18.0, "south": 0.0, "east": -18.0}).values
    a = 50 + 13 * rng.standard_normal(n) + shift
    b = 190 - 1.5 * (a - 50 - shift) + 2.1 * shift + 18 * rng.standard_normal(n)
    f = rng.standard_normal(n)
    df = pd.DataFrame({
        "id": [f"R{i:04d}" for i in range(n)],
        "activity": a, "chol": b, "group": g,
        "lab_a": 10 + 2 * f + rng.standard_normal(n) * 0.6,
        "lab_b": 40 + 8 * f + rng.standard_normal(n) * 2.4,
        "lab_mmol": None, "big_units": rng.normal(6e5, 2.2e5, n),
        "always_one": 1.0,
        "coded": np.where(rng.random(n) < 0.08, -1.0, rng.normal(7, 1.2, n)),
    })
    df["lab_mmol"] = (df.lab_a / 18.0182).round(3)
    df["sum_col"] = df.lab_a + df.lab_b          # exactly dependent
    # blanks that depend on lab_a: MNAR by construction
    df["gappy"] = np.where(rng.random(n) < np.where(df.lab_a < 10, .45, .05),
                           np.nan, df.lab_a * 0.3 + rng.standard_normal(n) * 0.2)
    df = pd.concat([df, df.iloc[:12]], ignore_index=True)        # re-submissions

    au = audit_frame(df, key="id")
    assert au.loc["always_one", "constant"] and not au.loc["lab_a", "constant"]
    print(f"audit_frame()        {len(au)} columns; constant: "
          f"{list(au.index[au['constant']])}; key duplicates: "
          f"{au.attrs['key_duplicates']}")

    cs = code_scan(df)
    assert (cs.column == "coded").any()
    print(f"code_scan()          found {len(cs)} (column, code) pairs; "
          f"coded carries -1 in {int(cs.loc[cs.column == 'coded', 'rows'].iloc[0])} rows")

    mr = missingness_report(df, cols=["gappy"])
    assert mr.loc[0, "mechanism"] == "not MCAR", mr
    print(f"missingness_report() gappy: {mr.loc[0,'missing']} blanks, depends on "
          f"{mr.loc[0,'depends_most_on']} (d={mr.loc[0,'d']:+.2f}) -> "
          f"{mr.loc[0,'mechanism']}")

    dr = duplicate_report(df, "id")
    assert dr["exact_duplicate_rows"] == 12 and dr["surplus_rows"] == 12
    print(f"duplicate_report()   {dr['exact_duplicate_rows']} exact duplicate rows, "
          f"{dr['keys_whose_rows_conflict']} conflicting keys")

    tw = twin_columns(df)
    assert any(set(p[:2]) == {"lab_a", "lab_mmol"} for p in tw["pairs"]), tw
    assert any(c == "sum_col" for c, _ in tw["dependent"]), tw
    print(f"twin_columns()       {tw['n_pairs']} pair(s) above 0.95 "
          f"({tw['pairs'][0][0]}/{tw['pairs'][0][1]} r={tw['pairs'][0][2]:.4f}); "
          f"{tw['n_dependent']} exactly dependent: "
          f"{[c for c, _ in tw['dependent']]}")

    cc = constant_columns(df)
    assert bool(cc.set_index("column").loc["always_one", "near_constant"])
    print(f"constant_columns()   flags {list(cc.loc[cc.near_constant, 'column'])}")

    st = stat_table(df, ["activity", "chol", "big_units"])
    assert set(st["quote"]) <= {"mean + sd", "median + IQR"}
    print(f"stat_table()         {st.shape[0]} rows x {st.shape[1]} columns; "
          f"activity -> quote the {st.loc['activity','quote']}")
    print(f"centre_advice()      {centre_advice(df.big_units, 'big_units')}")

    of = outlier_fences(df.chol)
    assert of["both"] <= min(of["iqr_flagged"], of["z_flagged"])
    print(f"outlier_fences()     IQR flags {of['iqr_flagged']}, z flags "
          f"{of['z_flagged']}, they agree on {of['both']}")

    pw = pooled_vs_within(df, "activity", "chol", "group")
    assert pw["reversal"], pw
    print(f"pooled_vs_within()   {pw['note']}  reversal={pw['reversal']}")

    ie = imputation_effect(df, "gappy", on="lab_a")
    assert ie.loc["mean", "sd_vs_complete"] < 1.0, ie
    print(f"imputation_effect()  mean-imputing shrinks the sd to "
          f"{ie.loc['mean','sd_vs_complete']:.2f}x and r to "
          f"{ie.loc['mean','r_vs_complete']:.2f}x of complete-case")

    PC = ["activity", "chol", "lab_a", "lab_b", "big_units", "coded"]
    sc = scale_sensitivity(df, PC)
    assert sc["raw"]["pc1_top_column"] == "big_units", sc
    print(f"scale_sensitivity()  {sc['note']}")

    scores, comp, evr, _, _ = pca_fit(df[PC].values, standardise=True)
    assert abs(evr.sum() - 1) < 1e-9 and scores.shape == (len(df), len(PC))
    lt = loading_table(comp, PC, k=3)
    print(f"pca_fit()            evr {np.round(evr * 100, 1)}")
    print(f"loading_table()      PC1 = {lt.loc['PC1','top_columns']}")

    # the five-patient check, where every number closes by hand
    tiny = np.array([[24., 118.], [26., 126.], [28., 122.], [30., 130.], [32., 134.]])
    _, _, tevr, _, _ = pca_fit(tiny, standardise=True)
    assert np.allclose(tevr, [0.95, 0.05]), tevr
    print(f"pca_fit() on 5x2     evr exactly {np.round(tevr, 4)} — the hand check")

    vs = variance_vs_signal(df, PC, "chol")
    assert vs.loc["big_units", "rank_by_variance"] == 1
    print(f"variance_vs_signal() widest column is {vs.index[0]} (rank 1 of "
          f"{len(vs)} by variance, rank {int(vs.iloc[0]["rank_by_signal"])} by signal)")

    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ke, kt = scree(ax, evr, target=0.95)
    ax.set_title("Scree — self-test, synthetic numbers")
    out = vizlib.save_fig(fig, "_edalib_selfcheck.png",
                          note="edalib self-test — synthetic numbers, not the Week 8 data")
    plt.close(fig)
    print(f"scree()              elbow k={ke}, 95% k={kt}; wrote {out} at 300 dpi")

    if has_sklearn():
        from sklearn.decomposition import PCA as SkPCA
        sk = SkPCA().fit(
            (df[PC].values - df[PC].values.mean(0)) / df[PC].values.std(0, ddof=1))
        assert np.allclose(np.sort(sk.explained_variance_ratio_), np.sort(evr), atol=1e-8)
        print("pca_fit() == sklearn.decomposition.PCA to 1e-8")
        null = (rng.random(len(df)) < .5).astype(int)
        hl = honest_vs_leaked(df[PC].fillna(0).values[:200], null[:200], k=8,
                              seeds=range(4))
        print(f"honest_vs_leaked()   on a RANDOM label: honest "
              f"{hl['honest_mean']:.3f}, leaked {hl['leaked_mean']:.3f}, "
              f"gap {hl['gap']:+.3f}")
        two = SkPCA(2).fit_transform(
            (df[PC].values - df[PC].values.mean(0)) / df[PC].values.std(0, ddof=1))
        fd = distance_fidelity((df[PC].values - df[PC].values.mean(0))
                               / df[PC].values.std(0, ddof=1), two, sample=400)
        print(f"distance_fidelity()  PCA 2-D keeps r={fd['spearman_r']:+.3f} "
              f"-> {fd['verdict']}")
    else:
        print("scikit-learn not installed — honest_vs_leaked() and "
              "distance_fidelity() skipped (Parts A-D do not need it)")

    print("-" * 70 + "\nall edalib checks passed")
