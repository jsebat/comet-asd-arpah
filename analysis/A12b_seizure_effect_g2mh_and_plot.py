# Exploratory (Jon 2026-11-29): seizure difference in outcome by genotype, Simons Searchlight and G2MH side by side.
# Searchlight rows come from A12_seizure_effect_by_gene.py (Vineland composite).  The local G2MH release (Project 2, Feb 2026)
# has no Vineland scores, so the G2MH outcome is full-scale IQ (smry_iq_fsiq).  The two panels are therefore on different outcomes.
# G2MH seizures: med_seizures ("ever had convulsions or seizures", 0/1); a second estimate drops carriers whose seizures were
# only with fever or illness (med_seizures_illness == 1).  OLS adjusted for age at IQ testing and sex; 95% CI; no family clustering.
import os, numpy as np, pandas as pd, matplotlib
from scipy import stats
matplotlib.use("Agg")
import matplotlib.pyplot as plt
G2 = r"C:/Users/Jonathan Sebat/sebatlab Dropbox/G2MH/DataFreeze/Feb2026/g2mh_project2_data_release_022026.csv"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures", "seizure_by_gene")
LAB = {1: "22q11.2 deletion", 2: "22q11.2 duplication", 3: "16p11.2 deletion", 4: "16p11.2 duplication"}

def ols(x, y, covs):
    X = np.column_stack([np.ones(len(x)), x] + covs); X = X[:, [0, 1] + [k for k in range(2, X.shape[1]) if X[:, k].std() > 0]]
    b, *_ = np.linalg.lstsq(X, y, rcond=None); df = len(y) - np.linalg.matrix_rank(X)
    se = np.sqrt(((y - X @ b) ** 2).sum() / df * np.linalg.pinv(X.T @ X)[1, 1]); t = stats.t.ppf(0.975, df)
    return b[1], b[1] - t * se, b[1] + t * se, 2 * stats.t.sf(abs(b[1] / se), df)

g = pd.read_csv(G2, low_memory=False)
g["geno"] = pd.to_numeric(g.group_class, errors="coerce").fillna(pd.to_numeric(g.gen_group_class, errors="coerce"))
g["szr"] = pd.to_numeric(g.med_seizures, errors="coerce"); g["feb"] = pd.to_numeric(g.med_seizures_illness, errors="coerce")
g["iq"] = pd.to_numeric(g.smry_iq_fsiq, errors="coerce"); g["age"] = pd.to_numeric(g.smry_iq_age, errors="coerce").fillna(pd.to_numeric(g.dem_age, errors="coerce"))
g["male"] = (pd.to_numeric(g.dem_sex, errors="coerce") == 1).astype(float)
g = g[g.geno.isin(LAB) & g.szr.isin([0, 1]) & g.iq.notna() & g.age.notna()]
print("G2MH carriers with seizure status and FSIQ:", len(g)); print(g.groupby("geno").szr.agg(["sum", "count"]).to_string())
rows = []
for sens, gg in (("all seizures", g), ("excluding fever-only", g[~((g.szr == 1) & (g.feb == 1))])):
    for k, x in gg.groupby("geno"):
        n1, n0 = int(x.szr.sum()), int((x.szr == 0).sum())
        if min(n1, n0) < 10: continue
        est, lo, hi, p = ols(x.szr.to_numpy(float), x.iq.to_numpy(float), [x.age.to_numpy(float), x.male.to_numpy(float)])
        rows.append(dict(set=sens, diagnosis=LAB[int(k)], n_szr=n1, n_no=n0, mean_szr=x.iq[x.szr == 1].mean(), mean_no=x.iq[x.szr == 0].mean(), diff=est, lo=lo, hi=hi, p=p))
    D = pd.get_dummies(gg.geno, drop_first=True).to_numpy(float)
    est, lo, hi, p = ols(gg.szr.to_numpy(float), gg.iq.to_numpy(float), [gg.age.to_numpy(float), gg.male.to_numpy(float)] + list(D.T))
    rows.append(dict(set=sens, diagnosis="All carriers (adjusted for genotype)", n_szr=int(gg.szr.sum()), n_no=int((gg.szr == 0).sum()),
                     mean_szr=gg.iq[gg.szr == 1].mean(), mean_no=gg.iq[gg.szr == 0].mean(), diff=est, lo=lo, hi=hi, p=p))
r2 = pd.DataFrame(rows); r2.to_csv(os.path.join(OUT, "seizure_fsiq_by_genotype_g2mh.csv"), index=False)
print(r2.round(3).to_string())

sl = pd.read_csv(os.path.join(OUT, "seizure_vineland_by_diagnosis.csv"))
main = r2[r2.set == "all seizures"].reset_index(drop=True)
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 0.24 * len(sl) + 1.3), gridspec_kw={"width_ratios": [1, 1], "wspace": 1.0})
def forest(ax, res, xlabel, title):
    n = len(res); y = np.arange(n)[::-1]
    for yi, (_, q) in zip(y, res.iterrows()):
        pooled = q.diagnosis.startswith("All"); col = "#1b2a3a" if pooled else ("#8c1c13" if q.hi < 0 else "#9aa3ab")
        ax.plot([q.lo, q.hi], [yi, yi], color=col, lw=1.5); ax.scatter([q["diff"]], [yi], s=60 if pooled else 22, marker="D" if pooled else "o", color=col, zorder=3)
    ax.axvline(0, color="#6b7785", lw=0.7); ax.set_yticks(y, [f"{q.diagnosis}  ({q.n_szr}/{q.n_szr + q.n_no})" for _, q in res.iterrows()])
    ax.set_xlabel(xlabel); ax.set_title(title, fontsize=9.5, loc="left"); ax.set_ylim(-0.7, n - 0.3)
forest(a, sl, "Vineland points, seizures vs none", "Simons Searchlight: adaptive function")
forest(b, main, "IQ points, seizures vs none", "G2MH: full-scale IQ")
b.set_ylim(-0.7 - (len(sl) - len(main)), len(main) - 0.3)
fig.suptitle("Seizures and outcome by genetic diagnosis (n with seizures / n); adjusted for age and sex", fontsize=9.5, x=0.02, ha="left")
fig.subplots_adjust(left=0.27, right=0.98, top=0.88, bottom=0.10, wspace=1.15); fig.savefig(os.path.join(OUT, "seizure_effect_by_diagnosis_searchlight_g2mh.png"), dpi=300, facecolor="white")
print("written")

# Extra check: diagnosed epilepsy (med_epilepsy) in place of any seizure
g["epi"] = pd.to_numeric(g.med_epilepsy, errors="coerce")
ge = g[g.epi.isin([0, 1])]
rows = []
for k, x in list(ge.groupby("geno")) + [("all", ge)]:
    n1, n0 = int(x.epi.sum()), int((x.epi == 0).sum())
    if min(n1, n0) < 10: continue
    cov = [x.age.to_numpy(float), x.male.to_numpy(float)] + (list(pd.get_dummies(x.geno, drop_first=True).to_numpy(float).T) if k == "all" else [])
    est, lo, hi, p = ols(x.epi.to_numpy(float), x.iq.to_numpy(float), cov)
    rows.append(dict(diagnosis=LAB.get(k, "All carriers (adjusted for genotype)"), n_epi=n1, n_no=n0, diff=est, lo=lo, hi=hi, p=p))
e = pd.DataFrame(rows); e.to_csv(os.path.join(OUT, "epilepsy_fsiq_by_genotype_g2mh.csv"), index=False)
print("diagnosed epilepsy:"); print(e.round(3).to_string())
