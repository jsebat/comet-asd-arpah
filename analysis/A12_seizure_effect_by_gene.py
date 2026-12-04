# Exploratory (Jon 2026-11-29, "just for fun"): does the seizure difference in adaptive function vary by gene / CNV?
# Simons Searchlight v14 only (includes Simons VIP 16p11.2 / 1q21.1); G2MH and Dup15q are not in this table.
# Per genetic diagnosis: Vineland composite (Vineland-3 ABC, else Vineland-II composite; each person's latest evaluation)
# in carriers with seizures ever vs never, adjusted for age at evaluation and sex (OLS, 95% CI).
# Seizures: seizure_history_summary.seizures_ever, else core descriptive neuro_seizure (0/1).
# Shown: diagnoses with at least MIN_GRP carriers in each seizure group.  No multiple-testing correction.
import os, sys, numpy as np, pandas as pd, matplotlib
from scipy import stats
matplotlib.use("Agg")
import matplotlib.pyplot as plt
SL = r"C:/Users/Jonathan Sebat/sebatlab Dropbox/G2MH/Simons_Searchlight/Simons_Searchlight_Dataset_v14.0/all_cohorts"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures", "seizure_by_gene")
os.makedirs(OUT, exist_ok=True)
MIN_GRP = 10

core = pd.read_csv(f"{SL}/summary_data/searchlight_core_descriptive_variables.csv", low_memory=False)
print(core.genetic_status.value_counts(dropna=False).to_string())
sz = pd.read_csv(f"{SL}/summary_data/seizure_history_summary.csv", low_memory=False)[["sfari_id", "seizures_ever"]]
print(sz.seizures_ever.value_counts(dropna=False).to_string())
v3 = pd.read_csv(f"{SL}/measure_data/vineland_3_summary.csv", low_memory=False)[["sfari_id", "age_at_evaluation", "abc_standard"]].rename(columns={"abc_standard": "vabc"})
v2 = pd.read_csv(f"{SL}/measure_data/vineland_ii.csv", low_memory=False)[["sfari_id", "age_at_evaluation", "composite_standard_score"]].rename(columns={"composite_standard_score": "vabc"})
v3["ver"], v2["ver"] = 3, 2
v = pd.concat([v3, v2]); v["vabc"] = pd.to_numeric(v.vabc, errors="coerce"); v = v.dropna(subset=["vabc", "age_at_evaluation"])
v = v.sort_values(["sfari_id", "ver", "age_at_evaluation"]).groupby("sfari_id").tail(1)       # Vineland-3 preferred, latest evaluation

d = core.merge(sz, on="sfari_id", how="left").merge(v, on="sfari_id", how="inner")
s = pd.to_numeric(d.seizures_ever, errors="coerce")
s = s.where(s.isin([0, 1]), pd.to_numeric(d.neuro_seizure, errors="coerce").where(lambda x: x.isin([0, 1])))
d["szr"] = s
d = d[d.result.notna() & ~d.result.isin(["Negative", "Unknown", "Assumed Negative"]) & d.szr.notna() & d.sex.isin(["Male", "Female", "M", "F", "male", "female"])]
d["result"] = d.result.str.replace(r"\s*\(.*\)", "", regex=True).str.replace(r"\s+syndrome$", "", regex=True).str.strip()   # merge naming variants of one diagnosis
print("carriers with seizure status and Vineland:", len(d), "| diagnoses:", d.result.nunique())
print("age unit check (median age_at_evaluation):", d.age_at_evaluation.median())

def ols_szr(x, extra=None):
    """OLS of vabc on szr + age + sex (+ dummies); returns estimate, 95% CI and P for szr."""
    X = [np.ones(len(x)), x.szr.to_numpy(float), x.age_at_evaluation.to_numpy(float), x.sex.str.lower().str[0].eq("m").to_numpy(float)]
    if extra is not None: X += [c for c in pd.get_dummies(x[extra], drop_first=True).to_numpy(float).T]
    X = np.column_stack(X); X = X[:, [0, 1] + [k for k in range(2, X.shape[1]) if X[:, k].std() > 0]]
    yv = x.vabc.to_numpy(float); b, *_ = np.linalg.lstsq(X, yv, rcond=None)
    df = len(yv) - np.linalg.matrix_rank(X); s2 = ((yv - X @ b) ** 2).sum() / df
    se = np.sqrt(s2 * np.linalg.pinv(X.T @ X)[1, 1]); t = stats.t.ppf(0.975, df)
    return b[1], b[1] - t * se, b[1] + t * se, 2 * stats.t.sf(abs(b[1] / se), df)

rows = []
for g, x in d.groupby("result"):
    n1, n0 = int((x.szr == 1).sum()), int((x.szr == 0).sum())
    if min(n1, n0) < MIN_GRP: continue
    est, lo, hi, pv = ols_szr(x)
    rows.append(dict(diagnosis=g, n_szr=n1, n_no=n0, pct_szr=100 * n1 / (n1 + n0), mean_szr=x.vabc[x.szr == 1].mean(), mean_no=x.vabc[x.szr == 0].mean(),
                     diff=est, lo=lo, hi=hi, p=pv))
r = pd.DataFrame(rows).sort_values("diff").reset_index(drop=True)
est, lo, hi, pv = ols_szr(d, "result")
allrow = dict(diagnosis="All carriers (adjusted for diagnosis)", n_szr=int((d.szr == 1).sum()), n_no=int((d.szr == 0).sum()), pct_szr=100 * d.szr.mean(),
              mean_szr=d.vabc[d.szr == 1].mean(), mean_no=d.vabc[d.szr == 0].mean(), diff=est, lo=lo, hi=hi, p=pv)
# heterogeneity across diagnoses (Cochran's Q on the per-diagnosis estimates)
se = (r.hi - r.lo) / 3.92; w = 1 / se**2; mu = (w * r["diff"]).sum() / w.sum(); Q = (w * (r["diff"] - mu) ** 2).sum()
from scipy.stats import chi2
pQ = chi2.sf(Q, len(r) - 1); I2 = max(0, (Q - (len(r) - 1)) / Q) * 100
print(f"heterogeneity: Q = {Q:.1f}, df = {len(r)-1}, P = {pQ:.2g}, I2 = {I2:.0f}%")
res = pd.concat([r, pd.DataFrame([allrow])], ignore_index=True)
res.to_csv(os.path.join(OUT, "seizure_vineland_by_diagnosis.csv"), index=False)
print(res.round(3).to_string())
t = d.groupby("result").szr.agg(["sum", "count"]); t["no"] = t["count"] - t["sum"]
print("large diagnoses not shown (fewer than MIN_GRP in one group):"); print(t[(t["count"] >= 40) & (t[["sum", "no"]].min(axis=1) < MIN_GRP)].to_string())

plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
n = len(res); fig, ax = plt.subplots(figsize=(6.4, 0.24 * n + 1.3))
y = np.arange(n)[::-1]
for yi, (_, q) in zip(y, res.iterrows()):
    pooled = q.diagnosis.startswith("All"); col = "#1b2a3a" if pooled else ("#8c1c13" if q.hi < 0 else "#9aa3ab")
    ax.plot([q.lo, q.hi], [yi, yi], color=col, lw=1.5); ax.scatter([q["diff"]], [yi], s=60 if pooled else 22, marker="D" if pooled else "o", color=col, zorder=3)
ax.axvline(0, color="#6b7785", lw=0.7)
ax.set_yticks(y, [f"{q.diagnosis}  ({q.n_szr}/{q.n_szr + q.n_no})" for _, q in res.iterrows()])
ax.set_xlabel("Vineland points, seizures vs none")
fig.suptitle("Seizures and adaptive function by genetic diagnosis\n" + f"Simons Searchlight (n with seizures / n); heterogeneity P = {pQ:.2g}", fontsize=9.5, x=0.02, ha="left")
ax.set_ylim(-0.7, n - 0.3)
fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(os.path.join(OUT, "seizure_vineland_by_diagnosis.png"), dpi=300, facecolor="white")
print("written", OUT)
